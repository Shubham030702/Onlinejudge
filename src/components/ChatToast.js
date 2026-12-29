import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faWandMagicSparkles, faArrowRight, faXmark } from '@fortawesome/free-solid-svg-icons';
import './ChatToast.css';

function ChatToast() {
  const navigate = useNavigate();
  const [dismissed, setDismissed] = useState(false);

  if (dismissed) return null;

  return (
    <div
      className="chat-toast"
      role="button"
      tabIndex={0}
      onClick={() => navigate('/chat')}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') navigate('/chat');
      }}
    >
      <div className="chat-toast-icon">
        <FontAwesomeIcon icon={faWandMagicSparkles} />
      </div>
      <div className="chat-toast-body">
        <span className="chat-toast-title">AceCode AI Coach</span>
        <span className="chat-toast-sub">Plan your DSA & interview prep</span>
      </div>
      <FontAwesomeIcon icon={faArrowRight} className="chat-toast-arrow" />
      <button
        type="button"
        className="chat-toast-close"
        aria-label="Dismiss AI assistant toast"
        onClick={(e) => {
          e.stopPropagation();
          setDismissed(true);
        }}
      >
        <FontAwesomeIcon icon={faXmark} />
      </button>
    </div>
  );
}

export default ChatToast;
