import React, { useState, useEffect, useCallback } from 'react';
import './App.css';
import ChatInterface from './components/ChatInterface';
import DataVisualization from './components/DataVisualization';
import ConnectionStatus from './components/ConnectionStatus';

function App() {
  // State management
  const [isConnected, setIsConnected] = useState(false);
  const [connectionStatus, setConnectionStatus] = useState('disconnected');
  const [messages, setMessages] = useState([]);
  const [currentData, setCurrentData] = useState(null);
  const [wsConnection, setWsConnection] = useState(null);
  const [error, setError] = useState(null);

  // WebSocket connection management
  const connectWebSocket = useCallback(() => {
    try {
      const ws = new WebSocket('ws://localhost:8000/ws');
      
      ws.onopen = () => {
        console.log('WebSocket connected');
        setIsConnected(true);
        setConnectionStatus('connected');
        setError(null);
        setWsConnection(ws);
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          console.log('WebSocket message received:', data);
          
          if (data.type === 'query_response') {
            // Handle new response format from analytics endpoint
            const responseData = data.response;
            
            setMessages(prev => [...prev, {
              id: Date.now(),
              type: 'response',
              content: responseData?.data?.visualization?.summary || 'Query completed successfully',
              data: responseData?.data || responseData,
              visualization: responseData?.data?.visualization,
              insights: responseData?.data?.visualization?.insights,
              timestamp: new Date().toISOString()
            }]);
            
            if (responseData?.data) {
              setCurrentData(responseData.data);
            }
          } else if (data.type === 'connection_established') {
            setMessages(prev => [...prev, {
              id: Date.now(),
              type: 'system',
              content: data.message,
              timestamp: new Date().toISOString()
            }]);
          }
        } catch (err) {
          console.error('Error parsing WebSocket message:', err);
        }
      };

      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setIsConnected(false);
        setConnectionStatus('disconnected');
        setWsConnection(null);
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        setError('WebSocket connection failed');
        setConnectionStatus('error');
      };

      return ws;
    } catch (err) {
      console.error('Failed to create WebSocket connection:', err);
      setError('Failed to establish connection');
      setConnectionStatus('error');
      return null;
    }
  }, []);

  // Initialize WebSocket connection on component mount
  useEffect(() => {
    const ws = connectWebSocket();
    
    return () => {
      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.close();
      }
    };
  }, [connectWebSocket]);

  // Test backend connectivity
  useEffect(() => {
    const testBackendConnection = async () => {
      try {
        const response = await fetch('http://localhost:8000/health');
        if (response.ok) {
          console.log('Backend health check passed');
        } else {
          console.warn('Backend health check failed');
        }
      } catch (err) {
        console.error('Backend connectivity test failed:', err);
      }
    };

    testBackendConnection();
  }, []);

  // Handle sending queries
  const handleSendQuery = useCallback(async (query) => {
    if (!query.trim()) return;

    // Add user message to chat
    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: query,
      timestamp: new Date().toISOString()
    };
    
    setMessages(prev => [...prev, userMessage]);

    try {
      // Send via WebSocket if connected
      if (wsConnection && wsConnection.readyState === WebSocket.OPEN) {
        wsConnection.send(JSON.stringify({
          type: 'query',
          query: query,
          timestamp: Date.now()
        }));
      } else {
        // Fallback to HTTP API
        const response = await fetch('http://localhost:8000/analytics/query', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ 
            query: query,
            session_id: `session_${Date.now()}`
          }),
        });

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const result = await response.json();
        console.log('API Response:', result);
        
        // Handle new response format from analytics endpoint
        const responseData = result.result || result;
        
        // Add response message to chat
        setMessages(prev => [...prev, {
          id: Date.now() + 1,
          type: 'response',
          content: responseData?.data?.visualization?.summary || 'Query completed successfully',
          data: responseData?.data || responseData,
          visualization: responseData?.data?.visualization,
          insights: responseData?.data?.visualization?.insights,
          timestamp: new Date().toISOString()
        }]);

        // Update visualization data
        if (responseData?.data) {
          setCurrentData(responseData.data);
        }
      }
    } catch (err) {
      console.error('Error sending query:', err);
      setError(`Failed to send query: ${err.message}`);
      
      // Add error message to chat
      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        type: 'error',
        content: `Error: ${err.message}`,
        timestamp: new Date().toISOString()
      }]);
    }
  }, [wsConnection]);

  // Handle reconnection
  const handleReconnect = useCallback(() => {
    if (wsConnection) {
      wsConnection.close();
    }
    
    setTimeout(() => {
      connectWebSocket();
    }, 1000);
  }, [wsConnection, connectWebSocket]);

  // Clear messages
  const handleClearMessages = useCallback(() => {
    setMessages([]);
    setCurrentData(null);
    setError(null);
  }, []);

  return (
    <div className="App" role="main">
      <header className="App-header">
        <h1>RewardOps Analytics POC</h1>
        <p>AI-Powered Admin Analytics Dashboard</p>
        
        <ConnectionStatus
          isConnected={isConnected}
          status={connectionStatus}
          onReconnect={handleReconnect}
          error={error}
        />
      </header>

      <main className="App-main">
        <div className="dashboard-container">
          {/* Chat Interface */}
          <section className="chat-section" aria-label="Chat Interface">
            <ChatInterface
              messages={messages}
              onSendQuery={handleSendQuery}
              isConnected={isConnected}
              onClearMessages={handleClearMessages}
            />
          </section>

          {/* Data Visualization */}
          <section className="visualization-section" aria-label="Data Visualization">
            <DataVisualization
              data={currentData}
              isLoading={false}
            />
          </section>
        </div>
      </main>

      {/* Error Display */}
      {error && (
        <div className="error-banner" role="alert" aria-live="polite">
          <span>⚠️ {error}</span>
          <button onClick={() => setError(null)} aria-label="Dismiss error">
            ✕
          </button>
        </div>
      )}
    </div>
  );
}

export default App;
