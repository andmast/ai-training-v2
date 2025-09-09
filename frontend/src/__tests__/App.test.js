/**
 * React Frontend Test Suite - Initial Failing Tests
 * Test-Driven Development for RewardOps Admin Analytics Frontend
 * 
 * This test suite establishes the contract for our React frontend including:
 * - Component rendering and basic functionality
 * - WebSocket connectivity and real-time updates
 * - Chat interface interaction
 * - Data visualization rendering
 * - User input handling and validation
 * - State management and error handling
 */

import React from 'react';
import { render, screen, fireEvent, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { act } from 'react-dom/test-utils';
import '@testing-library/jest-dom';

// Mock WebSocket for testing
const mockWebSocket = {
  send: jest.fn(),
  close: jest.fn(),
  readyState: WebSocket.OPEN,
  addEventListener: jest.fn(),
  removeEventListener: jest.fn(),
};

global.WebSocket = jest.fn(() => mockWebSocket);

describe('App Component Integration', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('renders main app component', () => {
    // This will fail until we create the App component
    const App = require('../App').default;
    render(<App />);
    
    expect(screen.getByTestId('admin-analytics-app')).toBeInTheDocument();
  });

  test('renders header with correct title', () => {
    const App = require('../App').default;
    render(<App />);
    
    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('RewardOps Analytics');
  });

  test('renders main chat interface', () => {
    const App = require('../App').default;
    render(<App />);
    
    expect(screen.getByTestId('chat-interface')).toBeInTheDocument();
  });

  test('renders results display area', () => {
    const App = require('../App').default;
    render(<App />);
    
    expect(screen.getByTestId('results-display')).toBeInTheDocument();
  });
});

describe('Chat Interface Component', () => {
  test('renders chat input field', () => {
    const ChatInterface = require('../components/ChatInterface').default;
    render(<ChatInterface />);
    
    const input = screen.getByTestId('chat-input');
    expect(input).toBeInTheDocument();
    expect(input).toHaveAttribute('placeholder', 'Ask me about your data...');
  });

  test('renders send button', () => {
    const ChatInterface = require('../components/ChatInterface').default;
    render(<ChatInterface />);
    
    const sendButton = screen.getByTestId('send-button');
    expect(sendButton).toBeInTheDocument();
    expect(sendButton).toHaveTextContent('Send');
  });

  test('send button is disabled when input is empty', () => {
    const ChatInterface = require('../components/ChatInterface').default;
    render(<ChatInterface />);
    
    const sendButton = screen.getByTestId('send-button');
    expect(sendButton).toBeDisabled();
  });

  test('send button is enabled when input has text', async () => {
    const ChatInterface = require('../components/ChatInterface').default;
    render(<ChatInterface />);
    
    const input = screen.getByTestId('chat-input');
    const sendButton = screen.getByTestId('send-button');
    
    await userEvent.type(input, 'Show me top merchants');
    
    expect(sendButton).not.toBeDisabled();
  });

  test('submits query on send button click', async () => {
    const mockOnSendQuery = jest.fn();
    const ChatInterface = require('../components/ChatInterface').default;
    
    render(<ChatInterface onSendQuery={mockOnSendQuery} />);
    
    const input = screen.getByTestId('chat-input');
    const sendButton = screen.getByTestId('send-button');
    
    await userEvent.type(input, 'Show me top merchants');
    await userEvent.click(sendButton);
    
    expect(mockOnSendQuery).toHaveBeenCalledWith('Show me top merchants');
  });

  test('submits query on Enter key press', async () => {
    const mockOnSendQuery = jest.fn();
    const ChatInterface = require('../components/ChatInterface').default;
    
    render(<ChatInterface onSendQuery={mockOnSendQuery} />);
    
    const input = screen.getByTestId('chat-input');
    
    await userEvent.type(input, 'Show me top merchants{enter}');
    
    expect(mockOnSendQuery).toHaveBeenCalledWith('Show me top merchants');
  });

  test('clears input after sending query', async () => {
    const mockOnSendQuery = jest.fn();
    const ChatInterface = require('../components/ChatInterface').default;
    
    render(<ChatInterface onSendQuery={mockOnSendQuery} />);
    
    const input = screen.getByTestId('chat-input');
    const sendButton = screen.getByTestId('send-button');
    
    await userEvent.type(input, 'Show me top merchants');
    await userEvent.click(sendButton);
    
    expect(input).toHaveValue('');
  });

  test('shows loading state when query is processing', () => {
    const ChatInterface = require('../components/ChatInterface').default;
    render(<ChatInterface isLoading={true} />);
    
    expect(screen.getByTestId('loading-indicator')).toBeInTheDocument();
    expect(screen.getByTestId('send-button')).toBeDisabled();
  });
});

describe('Message History Component', () => {
  const sampleMessages = [
    {
      id: '1',
      type: 'user',
      content: 'Show me top 5 merchants',
      timestamp: new Date('2025-09-05T10:00:00Z')
    },
    {
      id: '2',
      type: 'assistant',
      content: 'Here are the top 5 merchants by redemption value:',
      timestamp: new Date('2025-09-05T10:00:05Z'),
      data: { merchants: [{ name: 'Apple', value: 1000 }] }
    }
  ];

  test('renders message history container', () => {
    const MessageHistory = require('../components/MessageHistory').default;
    render(<MessageHistory messages={[]} />);
    
    expect(screen.getByTestId('message-history')).toBeInTheDocument();
  });

  test('renders user messages correctly', () => {
    const MessageHistory = require('../components/MessageHistory').default;
    render(<MessageHistory messages={sampleMessages} />);
    
    const userMessage = screen.getByTestId('message-1');
    expect(userMessage).toHaveClass('user-message');
    expect(within(userMessage).getByText('Show me top 5 merchants')).toBeInTheDocument();
  });

  test('renders assistant messages correctly', () => {
    const MessageHistory = require('../components/MessageHistory').default;
    render(<MessageHistory messages={sampleMessages} />);
    
    const assistantMessage = screen.getByTestId('message-2');
    expect(assistantMessage).toHaveClass('assistant-message');
    expect(within(assistantMessage).getByText(/Here are the top 5 merchants/)).toBeInTheDocument();
  });

  test('displays timestamps for messages', () => {
    const MessageHistory = require('../components/MessageHistory').default;
    render(<MessageHistory messages={sampleMessages} />);
    
    expect(screen.getByText('10:00 AM')).toBeInTheDocument();
    expect(screen.getByText('10:00 AM')).toBeInTheDocument();
  });

  test('auto-scrolls to bottom when new message arrives', async () => {
    const MessageHistory = require('../components/MessageHistory').default;
    const { rerender } = render(<MessageHistory messages={[sampleMessages[0]]} />);
    
    const scrollContainer = screen.getByTestId('message-history');
    const scrollSpy = jest.spyOn(scrollContainer, 'scrollTo');
    
    rerender(<MessageHistory messages={sampleMessages} />);
    
    await waitFor(() => {
      expect(scrollSpy).toHaveBeenCalledWith({
        top: scrollContainer.scrollHeight,
        behavior: 'smooth'
      });
    });
  });
});

describe('Chart Renderer Component', () => {
  const sampleChartConfig = {
    type: 'bar',
    data: {
      labels: ['Apple', 'Google', 'Microsoft'],
      datasets: [{
        label: 'Redemption Value',
        data: [1000, 800, 600],
        backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56']
      }]
    },
    options: {
      responsive: true,
      plugins: {
        title: {
          display: true,
          text: 'Top Merchants by Redemption Value'
        }
      }
    }
  };

  test('renders chart container', () => {
    const ChartRenderer = require('../components/ChartRenderer').default;
    render(<ChartRenderer config={sampleChartConfig} />);
    
    expect(screen.getByTestId('chart-container')).toBeInTheDocument();
  });

  test('renders chart canvas element', () => {
    const ChartRenderer = require('../components/ChartRenderer').default;
    render(<ChartRenderer config={sampleChartConfig} />);
    
    expect(screen.getByTestId('chart-canvas')).toBeInTheDocument();
  });

  test('displays chart title when provided', () => {
    const ChartRenderer = require('../components/ChartRenderer').default;
    render(<ChartRenderer config={sampleChartConfig} />);
    
    expect(screen.getByText('Top Merchants by Redemption Value')).toBeInTheDocument();
  });

  test('handles bar chart type', () => {
    const ChartRenderer = require('../components/ChartRenderer').default;
    render(<ChartRenderer config={sampleChartConfig} />);
    
    const container = screen.getByTestId('chart-container');
    expect(container).toHaveAttribute('data-chart-type', 'bar');
  });

  test('handles line chart type', () => {
    const lineChartConfig = { ...sampleChartConfig, type: 'line' };
    const ChartRenderer = require('../components/ChartRenderer').default;
    render(<ChartRenderer config={lineChartConfig} />);
    
    const container = screen.getByTestId('chart-container');
    expect(container).toHaveAttribute('data-chart-type', 'line');
  });

  test('shows error message for invalid chart config', () => {
    const invalidConfig = { type: 'invalid' };
    const ChartRenderer = require('../components/ChartRenderer').default;
    render(<ChartRenderer config={invalidConfig} />);
    
    expect(screen.getByText(/Unable to render chart/)).toBeInTheDocument();
  });

  test('shows loading state while chart is rendering', () => {
    const ChartRenderer = require('../components/ChartRenderer').default;
    render(<ChartRenderer config={null} isLoading={true} />);
    
    expect(screen.getByTestId('chart-loading')).toBeInTheDocument();
  });
});

describe('Data Table Component', () => {
  const sampleTableData = {
    columns: [
      { key: 'name', label: 'Merchant Name', sortable: true },
      { key: 'redemptions', label: 'Redemptions', sortable: true },
      { key: 'value', label: 'Total Value', sortable: true }
    ],
    rows: [
      { name: 'Apple', redemptions: 150, value: '$1,500.00' },
      { name: 'Google', redemptions: 120, value: '$1,200.00' },
      { name: 'Microsoft', redemptions: 100, value: '$1,000.00' }
    ]
  };

  test('renders data table container', () => {
    const DataTable = require('../components/DataTable').default;
    render(<DataTable data={sampleTableData} />);
    
    expect(screen.getByTestId('data-table')).toBeInTheDocument();
  });

  test('renders table headers correctly', () => {
    const DataTable = require('../components/DataTable').default;
    render(<DataTable data={sampleTableData} />);
    
    expect(screen.getByText('Merchant Name')).toBeInTheDocument();
    expect(screen.getByText('Redemptions')).toBeInTheDocument();
    expect(screen.getByText('Total Value')).toBeInTheDocument();
  });

  test('renders table data correctly', () => {
    const DataTable = require('../components/DataTable').default;
    render(<DataTable data={sampleTableData} />);
    
    expect(screen.getByText('Apple')).toBeInTheDocument();
    expect(screen.getByText('150')).toBeInTheDocument();
    expect(screen.getByText('$1,500.00')).toBeInTheDocument();
  });

  test('implements column sorting', async () => {
    const DataTable = require('../components/DataTable').default;
    render(<DataTable data={sampleTableData} />);
    
    const nameHeader = screen.getByText('Merchant Name');
    await userEvent.click(nameHeader);
    
    // Should sort alphabetically
    const rows = screen.getAllByTestId(/table-row-/);
    expect(within(rows[0]).getByText('Apple')).toBeInTheDocument();
  });

  test('handles empty data state', () => {
    const emptyData = { columns: [], rows: [] };
    const DataTable = require('../components/DataTable').default;
    render(<DataTable data={emptyData} />);
    
    expect(screen.getByText(/No data available/)).toBeInTheDocument();
  });

  test('implements pagination for large datasets', () => {
    const largeData = {
      ...sampleTableData,
      rows: Array.from({ length: 50 }, (_, i) => ({
        name: `Merchant ${i}`,
        redemptions: i * 10,
        value: `$${i * 100}.00`
      }))
    };
    
    const DataTable = require('../components/DataTable').default;
    render(<DataTable data={largeData} pageSize={10} />);
    
    expect(screen.getByTestId('pagination-controls')).toBeInTheDocument();
    expect(screen.getByText('Page 1 of 5')).toBeInTheDocument();
  });
});

describe('WebSocket Integration', () => {
  test('establishes WebSocket connection on mount', () => {
    const App = require('../App').default;
    render(<App />);
    
    expect(WebSocket).toHaveBeenCalledWith('ws://localhost:8000/ws/analytics');
  });

  test('handles incoming WebSocket messages', async () => {
    const App = require('../App').default;
    render(<App />);
    
    const mockMessage = {
      type: 'SUCCESS',
      data: {
        query: 'Show me top merchants',
        result: { merchants: [{ name: 'Apple', value: 1000 }] }
      }
    };
    
    // Simulate WebSocket message
    act(() => {
      const messageHandler = mockWebSocket.addEventListener.mock.calls
        .find(call => call[0] === 'message')[1];
      messageHandler({ data: JSON.stringify(mockMessage) });
    });
    
    await waitFor(() => {
      expect(screen.getByText(/Apple/)).toBeInTheDocument();
    });
  });

  test('handles WebSocket connection errors', async () => {
    const App = require('../App').default;
    render(<App />);
    
    // Simulate connection error
    act(() => {
      const errorHandler = mockWebSocket.addEventListener.mock.calls
        .find(call => call[0] === 'error')[1];
      errorHandler(new Error('Connection failed'));
    });
    
    await waitFor(() => {
      expect(screen.getByText(/Connection error/)).toBeInTheDocument();
    });
  });

  test('attempts reconnection on connection loss', async () => {
    const App = require('../App').default;
    render(<App />);
    
    // Simulate connection close
    act(() => {
      const closeHandler = mockWebSocket.addEventListener.mock.calls
        .find(call => call[0] === 'close')[1];
      closeHandler({ code: 1006 }); // Abnormal closure
    });
    
    await waitFor(() => {
      expect(screen.getByText(/Reconnecting/)).toBeInTheDocument();
    });
    
    // Should attempt to reconnect
    await waitFor(() => {
      expect(WebSocket).toHaveBeenCalledTimes(2);
    }, { timeout: 3000 });
  });

  test('sends query through WebSocket', async () => {
    const App = require('../App').default;
    render(<App />);
    
    const input = screen.getByTestId('chat-input');
    const sendButton = screen.getByTestId('send-button');
    
    await userEvent.type(input, 'Show me top merchants');
    await userEvent.click(sendButton);
    
    expect(mockWebSocket.send).toHaveBeenCalledWith(
      JSON.stringify({
        type: 'analytics_query',
        query: 'Show me top merchants',
        session_id: expect.any(String)
      })
    );
  });
});

describe('Error Handling', () => {
  test('displays error messages from backend', async () => {
    const App = require('../App').default;
    render(<App />);
    
    const errorMessage = {
      type: 'ERROR',
      message: 'Database connection failed',
      details: 'Unable to connect to database server'
    };
    
    // Simulate error message from WebSocket
    act(() => {
      const messageHandler = mockWebSocket.addEventListener.mock.calls
        .find(call => call[0] === 'message')[1];
      messageHandler({ data: JSON.stringify(errorMessage) });
    });
    
    await waitFor(() => {
      expect(screen.getByText(/Database connection failed/)).toBeInTheDocument();
    });
  });

  test('handles malformed WebSocket messages gracefully', async () => {
    const App = require('../App').default;
    render(<App />);
    
    // Simulate malformed message
    act(() => {
      const messageHandler = mockWebSocket.addEventListener.mock.calls
        .find(call => call[0] === 'message')[1];
      messageHandler({ data: 'invalid json' });
    });
    
    // Should not crash the application
    expect(screen.getByTestId('admin-analytics-app')).toBeInTheDocument();
  });

  test('shows appropriate message for network errors', async () => {
    const App = require('../App').default;
    render(<App />);
    
    // Simulate network error
    act(() => {
      const errorHandler = mockWebSocket.addEventListener.mock.calls
        .find(call => call[0] === 'error')[1];
      errorHandler(new Error('Network error'));
    });
    
    await waitFor(() => {
      expect(screen.getByText(/Network connection issue/)).toBeInTheDocument();
    });
  });
});

describe('Accessibility', () => {
  test('chat input has proper aria labels', () => {
    const ChatInterface = require('../components/ChatInterface').default;
    render(<ChatInterface />);
    
    const input = screen.getByTestId('chat-input');
    expect(input).toHaveAttribute('aria-label', 'Enter your analytics query');
  });

  test('send button has proper aria labels', () => {
    const ChatInterface = require('../components/ChatInterface').default;
    render(<ChatInterface />);
    
    const sendButton = screen.getByTestId('send-button');
    expect(sendButton).toHaveAttribute('aria-label', 'Send query');
  });

  test('data tables have proper table structure', () => {
    const sampleData = {
      columns: [{ key: 'name', label: 'Name' }],
      rows: [{ name: 'Test' }]
    };
    
    const DataTable = require('../components/DataTable').default;
    render(<DataTable data={sampleData} />);
    
    expect(screen.getByRole('table')).toBeInTheDocument();
    expect(screen.getByRole('columnheader')).toBeInTheDocument();
    expect(screen.getByRole('cell')).toBeInTheDocument();
  });

  test('charts have alt text for screen readers', () => {
    const chartConfig = {
      type: 'bar',
      data: { labels: ['A'], datasets: [{ data: [1] }] }
    };
    
    const ChartRenderer = require('../components/ChartRenderer').default;
    render(<ChartRenderer config={chartConfig} />);
    
    const canvas = screen.getByTestId('chart-canvas');
    expect(canvas).toHaveAttribute('aria-label');
  });

  test('loading states are announced to screen readers', () => {
    const ChatInterface = require('../components/ChatInterface').default;
    render(<ChatInterface isLoading={true} />);
    
    expect(screen.getByRole('status')).toHaveTextContent(/processing/i);
  });
});

describe('Performance', () => {
  test('components render within acceptable time', async () => {
    const startTime = performance.now();
    
    const App = require('../App').default;
    render(<App />);
    
    const renderTime = performance.now() - startTime;
    expect(renderTime).toBeLessThan(100); // Should render in under 100ms
  });

  test('large datasets render efficiently', () => {
    const largeData = {
      columns: [{ key: 'id', label: 'ID' }, { key: 'value', label: 'Value' }],
      rows: Array.from({ length: 1000 }, (_, i) => ({ id: i, value: i * 10 }))
    };
    
    const startTime = performance.now();
    
    const DataTable = require('../components/DataTable').default;
    render(<DataTable data={largeData} pageSize={50} />);
    
    const renderTime = performance.now() - startTime;
    expect(renderTime).toBeLessThan(500); // Should handle large data efficiently
  });

  test('WebSocket messages are processed efficiently', async () => {
    const App = require('../App').default;
    render(<App />);
    
    const startTime = performance.now();
    
    // Send multiple messages rapidly
    for (let i = 0; i < 10; i++) {
      act(() => {
        const messageHandler = mockWebSocket.addEventListener.mock.calls
          .find(call => call[0] === 'message')[1];
        messageHandler({
          data: JSON.stringify({
            type: 'SUCCESS',
            data: { query: `Query ${i}`, result: { value: i } }
          })
        });
      });
    }
    
    const processingTime = performance.now() - startTime;
    expect(processingTime).toBeLessThan(200); // Should process messages quickly
  });
});

// Test utilities and setup
export const createMockWebSocket = () => mockWebSocket;
export const createSampleData = () => ({
  merchants: [
    { name: 'Apple', redemptions: 150, value: 1500 },
    { name: 'Google', redemptions: 120, value: 1200 }
  ]
});
