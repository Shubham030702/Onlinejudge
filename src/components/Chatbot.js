import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import {
  faPaperPlane,
  faWandMagicSparkles,
  faPlus,
  faRobot,
  faUser,
  faCompass,
  faTrash,
  faComments,
  faChevronRight,
} from '@fortawesome/free-solid-svg-icons';
import API_URL from '../config';
import './Chatbot.css';

const SUGGESTED_PROMPTS = [
  'I need to prepare for Google DSA round interview',
  'Create a 2-week Dynamic Programming & Graphs study plan',
  'What are the top Binary Search & Sliding Window patterns?',
  'Give me a mock medium-hard Trees interview question',
];


function Chatbot() {
  const navigate = useNavigate();
  const [conversations, setConversations] = useState([]);
  const [activeConversationId, setActiveConversationId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState(null);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  useEffect(() => {
    const fetchConversations = async () => {
      try {
        const res = await fetch(`${API_URL}/interview-prep/get_conversations`, {
          method: 'GET',
          credentials: 'include',
        });
        if (!res.ok) return;
        const data = await res.json();
        setConversations(data.conversations || []);
      } catch (err) {
        console.error('Failed to load conversations:', err);
      }
    };
    fetchConversations();
  }, []);

  const createConversation = async (title = 'New Chat', resetMessages = true) => {
    setError(null);
    try {
      const res = await fetch(`${API_URL}/interview-prep/conversation`, {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title }),
      });
      if (!res.ok) {
        throw new Error(`Failed to create conversation (${res.status})`);
      }
      const data = await res.json();
      const newConv = { _id: data.conversation_id, title };
      setConversations((prev) => [newConv, ...prev]);
      setActiveConversationId(data.conversation_id);
      if (resetMessages) {
        setMessages([]);
        setInput('');
      }
      return data.conversation_id;
    } catch (err) {
      console.error('Failed to create conversation:', err);
      setError('Could not create a new conversation. Please try again.');
      return null;
    }
  };

  const selectConversation = async (convId) => {
    setActiveConversationId(convId);
    setError(null);
    try {
      const res = await fetch(`${API_URL}/interview-prep/${convId}/get_conversation`, {
        method: 'GET',
        credentials: 'include',
      });
      if (!res.ok) {
        throw new Error(`Failed to load conversation (${res.status})`);
      }
      const data = await res.json();
      const loaded = (data.messages || []).map((m, idx) => ({
        id: m.id || m._id || `${convId}-${idx}`,
        role: m.role,
        content: m.message ?? m.content ?? '',
        problems: m.problems || [],
      }));
      setMessages(loaded);
    } catch (err) {
      console.error('Failed to load messages:', err);
      setError('Could not load conversation messages.');
    }
  };

  const fetchProblemsByIds = async (problemIds = []) => {
    if (!Array.isArray(problemIds) || problemIds.length === 0) return [];
    const results = await Promise.all(
      problemIds.map(async (pid) => {
        try {
          const res = await fetch(`${API_URL}/api/problem/${pid}`, {
            method: 'GET',
            credentials: 'include',
          });
          if (!res.ok) return null;
          return await res.json();
        } catch {
          return null;
        }
      })
    );
    return results.filter(Boolean);
  };

  const sendMessage = async (textOverride) => {
    const text = (textOverride ?? input).trim();
    if (!text || isTyping || isSending) return;

    const userMsg = {
      id: Date.now(),
      role: 'user',
      content: text,
    };
    setMessages((prev) => [...prev, userMsg]);
    if (!textOverride) setInput('');
    setIsSending(true);
    setIsTyping(true);
    setError(null);
    try {
      let convId = activeConversationId;
      if (!convId) {
        const autoTitle = text.length > 40 ? `${text.slice(0, 40)}...` : text;
        convId = await createConversation(autoTitle, false);
        if (!convId) return;
      }

      const res = await fetch(`${API_URL}/interview-prep/saveMessage`, {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          conversation_id: convId,
          content: text,
          role: 'user',
        }),
      });
      if (!res.ok) {
        throw new Error(`Failed to send message (${res.status})`);
      }
      const data = await res.json();

      if (data?.assistant_message?.content) {
        const problems =
          data.assistant_message.problems && data.assistant_message.problems.length > 0
            ? data.assistant_message.problems
            : await fetchProblemsByIds(data.assistant_message.problem_ids);

        const assistantMsg = {
          id: data.assistant_message.id || Date.now() + 1,
          role: data.assistant_message.role || 'assistant',
          content: data.assistant_message.content,
          problems,
        };
        setMessages((prev) => [...prev, assistantMsg]);
      }

      setConversations((prev) => {
        const idx = prev.findIndex((c) => c._id === convId);
        if (idx <= 0) return prev;
        const updated = { ...prev[idx], updated_at: new Date().toISOString() };
        return [updated, ...prev.slice(0, idx), ...prev.slice(idx + 1)];
      });
    } catch (err) {
      console.error('Failed to save message:', err);
      setError('Failed to send message. Please try again.');
    } finally {
      setIsTyping(false);
      setIsSending(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const startNewChat = () => {
    setActiveConversationId(null);
    setMessages([]);
    setInput('');
    setIsTyping(false);
    setError(null);
  };

  const deleteMessage = (id) => {
    setMessages((prev) => prev.filter((msg) => msg.id !== id));
  };

  return (
    <div className="chatbot-page">
      <aside className="chatbot-sidebar">
        <button className="chatbot-new-btn" onClick={() => createConversation('New Chat')}>
          <FontAwesomeIcon icon={faPlus} />
          <span>Create New Conversation</span>
        </button>

        {conversations.length > 0 && (
          <div className="chatbot-sidebar-section">
            <div className="chatbot-sidebar-header">
              <div className="chatbot-sidebar-label">
                <FontAwesomeIcon icon={faComments} />
                <span>Conversations</span>
              </div>
              <button
                type="button"
                className="chatbot-inline-new-btn"
                onClick={startNewChat}
                title="Start a new chat"
              >
                <FontAwesomeIcon icon={faPlus} />
                <span>New Chat</span>
              </button>
            </div>
            <div className="chatbot-conv-list">
              {conversations.map((conv) => (
                <button
                  key={conv._id}
                  className={`chatbot-conv-item ${activeConversationId === conv._id ? 'active' : ''}`}
                  onClick={() => selectConversation(conv._id)}
                >
                  {conv.title || 'New Chat'}
                </button>
              ))}
            </div>
          </div>
        )}

        <div className="chatbot-sidebar-section">
          <div className="chatbot-sidebar-label">
            <FontAwesomeIcon icon={faCompass} />
            <span>Quick Prompts</span>
          </div>
          <div className="chatbot-prompt-list">
            {SUGGESTED_PROMPTS.map((prompt, idx) => (
              <button
                key={idx}
                className="chatbot-prompt-item"
                onClick={() => sendMessage(prompt)}
              >
                {prompt}
              </button>
            ))}
          </div>
        </div>
      </aside>

      <main className="chatbot-main">
        <header className="chatbot-header">
          <div className="chatbot-header-badge">
            <FontAwesomeIcon icon={faWandMagicSparkles} />
            <span>AceCode AI Assistant</span>
          </div>
          <div className="chatbot-header-actions">
            <span className="chatbot-header-sub">DSA & Interview Prep</span>
            <button
              type="button"
              className="chatbot-clear-btn"
              onClick={startNewChat}
              disabled={messages.length === 0}
              title="Clear chat"
            >
              <FontAwesomeIcon icon={faTrash} />
              <span>Clear Chat</span>
            </button>
          </div>
        </header>

        <div className="chatbot-messages">
          {messages.length === 0 ? (
            <div className="chatbot-empty">
              <div className="chatbot-empty-icon">
                <FontAwesomeIcon icon={faWandMagicSparkles} />
              </div>
              <h1>What are we preparing for today?</h1>
              <p>
                Ask for company-specific DSA roadmaps, topic breakdowns, or mock interview practice.
              </p>
              <div className="chatbot-chips">
                {SUGGESTED_PROMPTS.map((prompt, idx) => (
                  <button
                    key={idx}
                    className="chatbot-chip"
                    onClick={() => sendMessage(prompt)}
                  >
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((msg) => (
              <div key={msg.id} className={`chatbot-row ${msg.role}`}>
                <div className="chatbot-avatar">
                  <FontAwesomeIcon icon={msg.role === 'user' ? faUser : faRobot} />
                </div>
                <div className="chatbot-bubble">
                  {msg.role === 'assistant' && msg.problems && msg.problems.length > 0 && (
                    <div className="chatbot-problems">
                      <div className="chatbot-problems-label">Recommended Problems</div>
                      <div className="chatbot-problems-grid">
                        {msg.problems.map((prob) => {
                          const diffClass = (prob.difficulty || 'medium').toLowerCase();
                          return (
                            <button
                              key={prob._id}
                              type="button"
                              className="chatbot-problem-card"
                              onClick={() =>
                                navigate(`/problems/${prob._id}`, {
                                  state: { problemData: prob },
                                })
                              }
                            >
                              <div className="chatbot-problem-top">
                                <span className="chatbot-problem-name">{prob.problemName}</span>
                                <span className={`chatbot-problem-diff ${diffClass}`}>
                                  {prob.difficulty}
                                </span>
                              </div>
                              {prob.topics && prob.topics.length > 0 && (
                                <div className="chatbot-problem-topics">
                                  {prob.topics.slice(0, 3).map((t, i) => (
                                    <span key={i} className="chatbot-problem-topic">
                                      {t}
                                    </span>
                                  ))}
                                </div>
                              )}
                              <FontAwesomeIcon icon={faChevronRight} className="chatbot-problem-arrow" />
                            </button>
                          );
                        })}
                      </div>
                    </div>
                  )}
                  {msg.role === 'assistant' ? (
                    <div className="chatbot-markdown">
                      <ReactMarkdown>{msg.content}</ReactMarkdown>
                    </div>
                  ) : (
                    <pre className="chatbot-text">{msg.content}</pre>
                  )}
                </div>
                <button
                  type="button"
                  className="chatbot-msg-delete"
                  onClick={() => deleteMessage(msg.id)}
                  title="Delete message"
                  aria-label="Delete message"
                >
                  <FontAwesomeIcon icon={faTrash} />
                </button>
              </div>
            ))
          )}

          {isTyping && (
            <div className="chatbot-row assistant">
              <div className="chatbot-avatar">
                <FontAwesomeIcon icon={faRobot} />
              </div>
              <div className="chatbot-bubble typing">
                <span className="dot" />
                <span className="dot" />
                <span className="dot" />
              </div>
            </div>
          )}
          {error && (
            <div className="chatbot-error" role="alert">
              {error}
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <div className="chatbot-input-wrap">
          <div className="chatbot-input-box">
            <textarea
              rows={1}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder='Ask anything, e.g. "I need to prepare for Google DSA round interview"...'
            />
            <button
              className="chatbot-send-btn"
              onClick={() => sendMessage()}
              disabled={!input.trim() || isTyping || isSending}
              title="Send prompt"
            >
              <FontAwesomeIcon icon={faPaperPlane} />
            </button>
          </div>
        </div>
      </main>
    </div>
  );
}

export default Chatbot;
