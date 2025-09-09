import React from 'react';
import './ConnectionStatus.css';

const ConnectionStatus = ({ 
  isConnected, 
  status = 'disconnected', 
  onReconnect, 
  error = null 
}) => {
  const getStatusIcon = () => {
    switch (status) {
      case 'connected':
        return '🟢';
      case 'connecting':
        return '🟡';
      case 'error':
        return '🔴';
      default:
        return '⚪';
    }
  };

  const getStatusText = () => {
    switch (status) {
      case 'connected':
        return 'Connected to Backend';
      case 'connecting':
        return 'Connecting...';
      case 'error':
        return 'Connection Error';
      default:
        return 'Disconnected';
    }
  };

  const getStatusClass = () => {
    return `connection-status status-${status}`;
  };

  return (
    <div className={getStatusClass()} role="status" aria-live="polite">
      <div className="status-indicator">
        <span className="status-icon">{getStatusIcon()}</span>
        <span className="status-text">{getStatusText()}</span>
      </div>

      {error && (
        <div className="error-details" role="alert">
          <span className="error-message">{error}</span>
        </div>
      )}

      {!isConnected && onReconnect && (
        <button
          onClick={onReconnect}
          className="reconnect-button"
          aria-label="Reconnect to server"
        >
          Reconnect
        </button>
      )}

      {isConnected && (
        <div className="connection-info">
          <span className="connection-time">
            Connected at {new Date().toLocaleTimeString()}
          </span>
        </div>
      )}
    </div>
  );
};

export default ConnectionStatus;
