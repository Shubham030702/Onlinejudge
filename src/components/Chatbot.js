import React, { useState, useRef, useEffect } from 'react';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import {
  faPaperPlane,
  faWandMagicSparkles,
  faPlus,
  faRobot,
  faUser,
  faCompass,
  faTrash,
} from '@fortawesome/free-solid-svg-icons';
import './Chatbot.css';

const SUGGESTED_PROMPTS = [
  'I need to prepare for Google DSA round interview',
  'Create a 2-week Dynamic Programming & Graphs study plan',
  'What are the top Binary Search & Sliding Window patterns?',
  'Give me a mock medium-hard Trees interview question',
];

const buildDemoReply = (prompt) => {
  const lower = prompt.toLowerCase();

  if (lower.includes('google')) {
    return (
      `Here is a focused **Google DSA Interview Prep** plan:\n\n` +
      `1. **High-Frequency Topics**\n` +
      `   • Graphs & BFS/DFS (shortest path, topological sort, Union-Find)\n` +
      `   • Dynamic Programming (1D/2D DP, intervals, state transitions)\n` +
      `   • Trees & Tries (LCA, serialization, prefix trees)\n` +
      `   • Binary Search on Answer, Sliding Window & Monotonic Stack\n\n` +
      `2. **4-Week Routine**\n` +
      `   • Week 1: Arrays, Hashing, Two Pointers, Binary Search\n` +
      `   • Week 2: Trees, Tries, Heaps, Backtracking\n` +
      `   • Week 3: Graphs (BFS/DFS, Dijkstra, Union-Find)\n` +
      `   • Week 4: Dynamic Programming + 45-min timed mocks`
    );
  }

  if (lower.includes('dynamic programming') || lower.includes('2-week') || lower.includes('study plan')) {
    return (
      `Here is a **2-Week Dynamic Programming & Graphs Study Plan**:\n\n` +
      `**Week 1 — Dynamic Programming**\n` +
      `• Days 1–2: 1D DP (Climbing Stairs, House Robber, Coin Change)\n` +
      `• Days 3–4: 2D Grid & String DP (Unique Paths, LCS, Edit Distance)\n` +
      `• Days 5–6: Knapsack & Subsequence DP (Partition Equal Subset, LIS)\n` +
      `• Day 7: Timed review (2 medium + 1 hard)\n\n` +
      `**Week 2 — Graphs**\n` +
      `• Days 8–9: BFS/DFS & Connected Components (Number of Islands, Clone Graph)\n` +
      `• Days 10–11: Topological Sort & Cycle Detection (Course Schedule I & II)\n` +
      `• Days 12–13: Shortest Paths & DSU (Dijkstra, Network Delay Time, Redundant Connection)\n` +
      `• Day 14: Mixed Graph + DP mock round`
    );
  }

  if (lower.includes('binary search') || lower.includes('sliding window')) {
    return (
      `Top **Binary Search & Sliding Window** patterns to master:\n\n` +
      `**Binary Search Patterns**\n` +
      `1. **Lower / Upper Bound** — First/last occurrence in sorted arrays\n` +
      `2. **Rotated Sorted Array** — Identify the sorted half before discarding\n` +
      `3. **Binary Search on Answer** — Minimize max / maximize min (Koko Eating Bananas, Split Array Largest Sum)\n\n` +
      `**Sliding Window Patterns**\n` +
      `1. **Fixed-Size Window** — Max sum / averages of size k\n` +
      `2. **Variable Window + HashMap** — Longest substring without repeating chars\n` +
      `3. **At-Most-K Trick** — Exactly K distinct = atMost(K) − atMost(K − 1)`
    );
  }

  if (lower.includes('tree') || lower.includes('mock')) {
    return (
      `**Mock Interview Question (Medium–Hard Trees):**\n\n` +
      `**Problem:** *Maximum Path Sum Between Any Two Nodes*\n` +
      `Given the \`root\` of a binary tree where each node has an integer value (possibly negative), return the maximum sum of any non-empty path.\n\n` +
      `**How to approach in an interview:**\n` +
      `1. Clarify whether a path can start and end at any node (yes, must be connected without revisiting nodes).\n` +
      `2. Use post-order DFS: at each node, compute \`max(0, leftGain)\` and \`max(0, rightGain)\`.\n` +
      `3. Update global answer with \`node.val + leftGain + rightGain\`, and return \`node.val + max(leftGain, rightGain)\` to the parent.\n` +
      `4. **Complexity:** \`O(N)\` time, \`O(H)\` recursion stack space.`
    );
  }

  return (
    `Got it! For **"${prompt}"**, here is a structured approach:\n\n` +
    `• **Clarify constraints & edge cases** (empty input, duplicates, negative values).\n` +
    `• **State a brute-force baseline** and its time/space complexity.\n` +
    `• **Optimize** using the right data structure or pattern (HashMap, Two Pointers, Heap, DP, or Graph traversal).\n` +
    `• **Dry-run** on a small test case before coding.`
  );
};


function Chatbot() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  const sendMessage = (textOverride) => {
    const text = (textOverride ?? input).trim();
    if (!text || isTyping) return;

    const userMsg = { id: Date.now(), role: 'user', content: text };
    setMessages((prev) => [...prev, userMsg]);
    if (!textOverride) setInput('');
    setIsTyping(true);

    setTimeout(() => {
      const botMsg = {
        id: Date.now() + 1,
        role: 'assistant',
        content: buildDemoReply(text),
      };
      setMessages((prev) => [...prev, botMsg]);
      setIsTyping(false);
    }, 550);
    console.log(messages)
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const startNewChat = () => {
    setMessages([]);
    setInput('');
    setIsTyping(false);
  };

  const deleteMessage = (id) => {
    setMessages((prev) => prev.filter((msg) => msg.id !== id));
  };

  return (
    <div className="chatbot-page">
      <aside className="chatbot-sidebar">
        <button className="chatbot-new-btn" onClick={startNewChat}>
          <FontAwesomeIcon icon={faPlus} />
          <span>New Chat</span>
        </button>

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
                  <pre className="chatbot-text">{msg.content}</pre>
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
              disabled={!input.trim() || isTyping}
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
