import React, { useState, useRef, useEffect } from 'react';
import './ChatInterface.css';

const ChatInterface = ({ 
  messages = [], 
  onSendQuery, 
  isConnected = false, 
  onClearMessages 
}) => {
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const inputRef = useRef(null);
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages]);

  // Focus input on mount
  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.focus();
    }
  }, []);

  // Handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!inputValue.trim() || isLoading || !isConnected) {
      return;
    }

    setIsLoading(true);
    
    try {
      await onSendQuery(inputValue.trim());
      setInputValue('');
    } catch (error) {
      console.error('Failed to send query:', error);
    } finally {
      setIsLoading(false);
    }
  };

  // Handle keyboard shortcuts
  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    } else if (e.key === 'Escape') {
      setInputValue('');
    }
  };

  // Handle input change
  const handleInputChange = (e) => {
    setInputValue(e.target.value);
  };

  // Render individual message
  const renderMessage = (message) => {
    const { id, type, content, timestamp, insights, visualization } = message;
    
    return (
      <div
        key={id}
        className={`message message-${type}`}
        role="listitem"
        aria-label={`${type} message`}
      >
        <div className="message-content">
          <span className="message-text">{content}</span>
          
          {/* Show insights if available */}
          {insights && insights.length > 0 && (
            <div className="message-insights">
              <h4>Key Insights:</h4>
              <ul>
                {insights.map((insight, index) => (
                  <li key={index}>{insight}</li>
                ))}
              </ul>
            </div>
          )}
          
          {/* Show processing info if available */}
          {visualization && (
            <div className="message-meta">
              <small>
                {visualization.table?.count && `${visualization.table.count} records found`}
                {visualization.table?.executionTime && ` • ${(visualization.table.executionTime * 1000).toFixed(2)}ms`}
              </small>
            </div>
          )}
          
          <span className="message-timestamp">
            {new Date(timestamp).toLocaleTimeString()}
          </span>
        </div>
      </div>
    );
  };

  return (
    <div className="chat-interface" role="region" aria-label="Chat Interface">
      <div className="chat-header">
        <h2>AI Analytics Chat</h2>
        <div className="chat-controls">
          <button
            onClick={onClearMessages}
            className="clear-button"
            aria-label="Clear all messages"
            disabled={messages.length === 0}
          >
            Clear
          </button>
          <div className={`connection-indicator ${isConnected ? 'connected' : 'disconnected'}`}>
            {isConnected ? '🟢 Connected' : '🔴 Disconnected'}
          </div>
        </div>
      </div>

      <div 
        className="messages-container"
        role="log"
        aria-live="polite"
        aria-label="Chat messages"
      >
        {messages.length === 0 ? (
          <div className="welcome-message">
            <h3>Welcome to RewardOps Analytics!</h3>
            <p>Ask me anything about your data:</p>
            <ul>
              <li>"Show me user growth this month"</li>
              <li>"What's our revenue trend?"</li>
              <li>"Display engagement metrics"</li>
            </ul>
          </div>
        ) : (
          <div className="messages-list" role="list">
            {messages.map(renderMessage)}
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form 
        className="chat-input-form" 
        onSubmit={handleSubmit}
        aria-label="Send message form"
      >
        <div className="input-container">
          <textarea
            ref={inputRef}
            value={inputValue}
            onChange={handleInputChange}
            onKeyDown={handleKeyDown}
            placeholder={
              isConnected 
                ? "Ask about your analytics data..." 
                : "Connecting to server..."
            }
            disabled={!isConnected || isLoading}
            className="message-input"
            rows="1"
            aria-label="Type your message"
            aria-describedby="input-help"
          />
          
          <button
            type="submit"
            disabled={!inputValue.trim() || isLoading || !isConnected}
            className="send-button"
            aria-label="Send message"
          >
            {isLoading ? (
              <span className="loading-spinner">⏳</span>
            ) : (
              <span>📤</span>
            )}
          </button>
        </div>
        
        <div id="input-help" className="input-help">
          {isConnected ? (
            <span>Press Enter to send, Shift+Enter for new line</span>
          ) : (
            <span>Waiting for connection...</span>
          )}
        </div>
      </form>
    </div>
  );
};

export default ChatInterface;
