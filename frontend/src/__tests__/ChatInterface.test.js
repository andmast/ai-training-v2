/**
 * Chat Interface Component Tests
 * Focused testing for the main chat interaction component
 */

import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom';

describe('ChatInterface Component', () => {
  const defaultProps = {
    onSendQuery: jest.fn(),
    isLoading: false,
    connectionStatus: 'connected'
  };

  beforeEach(() => {
    jest.clearAllMocks();
  });

  describe('Basic Rendering', () => {
    test('renders all essential elements', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} />);
      
      expect(screen.getByTestId('chat-interface')).toBeInTheDocument();
      expect(screen.getByTestId('chat-input')).toBeInTheDocument();
      expect(screen.getByTestId('send-button')).toBeInTheDocument();
      expect(screen.getByTestId('connection-status')).toBeInTheDocument();
    });

    test('displays correct placeholder text', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} />);
      
      const input = screen.getByTestId('chat-input');
      expect(input).toHaveAttribute('placeholder', 'Ask me about your data...');
    });

    test('shows connection status indicator', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} />);
      
      const status = screen.getByTestId('connection-status');
      expect(status).toHaveClass('connected');
      expect(status).toHaveAttribute('title', 'Connected to analytics service');
    });
  });

  describe('Input Validation', () => {
    test('prevents submission of empty queries', async () => {
      const mockOnSendQuery = jest.fn();
      const ChatInterface = require('../components/ChatInterface').default;
      
      render(<ChatInterface {...defaultProps} onSendQuery={mockOnSendQuery} />);
      
      const sendButton = screen.getByTestId('send-button');
      await userEvent.click(sendButton);
      
      expect(mockOnSendQuery).not.toHaveBeenCalled();
    });

    test('prevents submission of whitespace-only queries', async () => {
      const mockOnSendQuery = jest.fn();
      const ChatInterface = require('../components/ChatInterface').default;
      
      render(<ChatInterface {...defaultProps} onSendQuery={mockOnSendQuery} />);
      
      const input = screen.getByTestId('chat-input');
      await userEvent.type(input, '   ');
      
      const sendButton = screen.getByTestId('send-button');
      await userEvent.click(sendButton);
      
      expect(mockOnSendQuery).not.toHaveBeenCalled();
    });

    test('trims whitespace from queries', async () => {
      const mockOnSendQuery = jest.fn();
      const ChatInterface = require('../components/ChatInterface').default;
      
      render(<ChatInterface {...defaultProps} onSendQuery={mockOnSendQuery} />);
      
      const input = screen.getByTestId('chat-input');
      await userEvent.type(input, '  Show me top merchants  ');
      
      const sendButton = screen.getByTestId('send-button');
      await userEvent.click(sendButton);
      
      expect(mockOnSendQuery).toHaveBeenCalledWith('Show me top merchants');
    });

    test('enforces maximum query length', async () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} maxLength={100} />);
      
      const input = screen.getByTestId('chat-input');
      const longQuery = 'a'.repeat(150);
      
      await userEvent.type(input, longQuery);
      
      expect(input.value).toHaveLength(100);
    });
  });

  describe('User Interactions', () => {
    test('enables send button when valid text is entered', async () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} />);
      
      const input = screen.getByTestId('chat-input');
      const sendButton = screen.getByTestId('send-button');
      
      expect(sendButton).toBeDisabled();
      
      await userEvent.type(input, 'Show me top merchants');
      
      expect(sendButton).not.toBeDisabled();
    });

    test('handles Enter key submission', async () => {
      const mockOnSendQuery = jest.fn();
      const ChatInterface = require('../components/ChatInterface').default;
      
      render(<ChatInterface {...defaultProps} onSendQuery={mockOnSendQuery} />);
      
      const input = screen.getByTestId('chat-input');
      await userEvent.type(input, 'Show me top merchants{enter}');
      
      expect(mockOnSendQuery).toHaveBeenCalledWith('Show me top merchants');
    });

    test('prevents Enter submission when Shift+Enter is pressed', async () => {
      const mockOnSendQuery = jest.fn();
      const ChatInterface = require('../components/ChatInterface').default;
      
      render(<ChatInterface {...defaultProps} onSendQuery={mockOnSendQuery} />);
      
      const input = screen.getByTestId('chat-input');
      await userEvent.type(input, 'Show me top merchants');
      await userEvent.keyboard('{Shift>}{Enter}{/Shift}');
      
      expect(mockOnSendQuery).not.toHaveBeenCalled();
      expect(input.value).toContain('\n'); // Should insert newline
    });

    test('clears input after successful submission', async () => {
      const mockOnSendQuery = jest.fn();
      const ChatInterface = require('../components/ChatInterface').default;
      
      render(<ChatInterface {...defaultProps} onSendQuery={mockOnSendQuery} />);
      
      const input = screen.getByTestId('chat-input');
      await userEvent.type(input, 'Show me top merchants');
      
      const sendButton = screen.getByTestId('send-button');
      await userEvent.click(sendButton);
      
      expect(input.value).toBe('');
    });
  });

  describe('Loading States', () => {
    test('disables input during loading', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} isLoading={true} />);
      
      const input = screen.getByTestId('chat-input');
      const sendButton = screen.getByTestId('send-button');
      
      expect(input).toBeDisabled();
      expect(sendButton).toBeDisabled();
    });

    test('shows loading indicator', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} isLoading={true} />);
      
      expect(screen.getByTestId('loading-indicator')).toBeInTheDocument();
      expect(screen.getByText(/processing/i)).toBeInTheDocument();
    });

    test('changes send button text during loading', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} isLoading={true} />);
      
      const sendButton = screen.getByTestId('send-button');
      expect(sendButton).toHaveTextContent('Processing...');
    });

    test('maintains input value during loading', async () => {
      const ChatInterface = require('../components/ChatInterface').default;
      const { rerender } = render(<ChatInterface {...defaultProps} />);
      
      const input = screen.getByTestId('chat-input');
      await userEvent.type(input, 'Show me top merchants');
      
      rerender(<ChatInterface {...defaultProps} isLoading={true} />);
      
      expect(input.value).toBe('Show me top merchants');
    });
  });

  describe('Connection Status', () => {
    test('shows disconnected state', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} connectionStatus="disconnected" />);
      
      const status = screen.getByTestId('connection-status');
      expect(status).toHaveClass('disconnected');
      expect(status).toHaveAttribute('title', 'Disconnected from analytics service');
    });

    test('shows connecting state', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} connectionStatus="connecting" />);
      
      const status = screen.getByTestId('connection-status');
      expect(status).toHaveClass('connecting');
      expect(status).toHaveAttribute('title', 'Connecting to analytics service');
    });

    test('disables input when disconnected', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} connectionStatus="disconnected" />);
      
      const input = screen.getByTestId('chat-input');
      const sendButton = screen.getByTestId('send-button');
      
      expect(input).toBeDisabled();
      expect(sendButton).toBeDisabled();
    });

    test('shows reconnect button when disconnected', () => {
      const mockOnReconnect = jest.fn();
      const ChatInterface = require('../components/ChatInterface').default;
      
      render(
        <ChatInterface 
          {...defaultProps} 
          connectionStatus="disconnected"
          onReconnect={mockOnReconnect}
        />
      );
      
      const reconnectButton = screen.getByTestId('reconnect-button');
      expect(reconnectButton).toBeInTheDocument();
    });
  });

  describe('Suggested Queries', () => {
    const suggestedQueries = [
      'Show me top 5 merchants by redemption value',
      'What is the total redemption amount this month?',
      'Display merchant performance over time'
    ];

    test('renders suggested queries when input is empty', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} suggestedQueries={suggestedQueries} />);
      
      expect(screen.getByTestId('suggested-queries')).toBeInTheDocument();
      expect(screen.getByText('Show me top 5 merchants by redemption value')).toBeInTheDocument();
    });

    test('hides suggested queries when user types', async () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} suggestedQueries={suggestedQueries} />);
      
      const input = screen.getByTestId('chat-input');
      await userEvent.type(input, 'custom query');
      
      expect(screen.queryByTestId('suggested-queries')).not.toBeInTheDocument();
    });

    test('fills input when suggested query is clicked', async () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} suggestedQueries={suggestedQueries} />);
      
      const suggestionButton = screen.getByText('Show me top 5 merchants by redemption value');
      await userEvent.click(suggestionButton);
      
      const input = screen.getByTestId('chat-input');
      expect(input.value).toBe('Show me top 5 merchants by redemption value');
    });
  });

  describe('Keyboard Shortcuts', () => {
    test('supports Ctrl+Enter for forced submission', async () => {
      const mockOnSendQuery = jest.fn();
      const ChatInterface = require('../components/ChatInterface').default;
      
      render(<ChatInterface {...defaultProps} onSendQuery={mockOnSendQuery} />);
      
      const input = screen.getByTestId('chat-input');
      await userEvent.type(input, 'Show me top merchants');
      await userEvent.keyboard('{Control>}{Enter}{/Control}');
      
      expect(mockOnSendQuery).toHaveBeenCalledWith('Show me top merchants');
    });

    test('supports Escape to clear input', async () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} />);
      
      const input = screen.getByTestId('chat-input');
      await userEvent.type(input, 'Some text');
      await userEvent.keyboard('{Escape}');
      
      expect(input.value).toBe('');
    });

    test('supports Tab navigation between elements', async () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} />);
      
      await userEvent.tab();
      expect(screen.getByTestId('chat-input')).toHaveFocus();
      
      await userEvent.tab();
      expect(screen.getByTestId('send-button')).toHaveFocus();
    });
  });

  describe('Accessibility', () => {
    test('has proper ARIA labels', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} />);
      
      const input = screen.getByTestId('chat-input');
      const sendButton = screen.getByTestId('send-button');
      
      expect(input).toHaveAttribute('aria-label', 'Enter your analytics query');
      expect(sendButton).toHaveAttribute('aria-label', 'Send query');
    });

    test('announces loading state to screen readers', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} isLoading={true} />);
      
      const loadingRegion = screen.getByRole('status');
      expect(loadingRegion).toHaveAttribute('aria-live', 'polite');
      expect(loadingRegion).toHaveTextContent(/processing your query/i);
    });

    test('has proper form structure', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} />);
      
      const form = screen.getByTestId('chat-form');
      expect(form).toHaveAttribute('role', 'form');
      expect(form).toHaveAttribute('aria-label', 'Analytics query form');
    });

    test('provides error announcements', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} errorMessage="Connection failed" />);
      
      const errorRegion = screen.getByRole('alert');
      expect(errorRegion).toHaveTextContent('Connection failed');
    });
  });

  describe('Error Handling', () => {
    test('displays error messages', () => {
      const ChatInterface = require('../components/ChatInterface').default;
      render(<ChatInterface {...defaultProps} errorMessage="Network error occurred" />);
      
      expect(screen.getByTestId('error-message')).toBeInTheDocument();
      expect(screen.getByText('Network error occurred')).toBeInTheDocument();
    });

    test('clears error message when new query is started', async () => {
      const ChatInterface = require('../components/ChatInterface').default;
      const { rerender } = render(
        <ChatInterface {...defaultProps} errorMessage="Network error occurred" />
      );
      
      expect(screen.getByTestId('error-message')).toBeInTheDocument();
      
      rerender(<ChatInterface {...defaultProps} errorMessage="" />);
      
      expect(screen.queryByTestId('error-message')).not.toBeInTheDocument();
    });

    test('shows retry option for failed queries', () => {
      const mockOnRetry = jest.fn();
      const ChatInterface = require('../components/ChatInterface').default;
      
      render(
        <ChatInterface 
          {...defaultProps} 
          errorMessage="Query failed"
          lastQuery="Show me merchants"
          onRetry={mockOnRetry}
        />
      );
      
      const retryButton = screen.getByTestId('retry-button');
      expect(retryButton).toBeInTheDocument();
      expect(retryButton).toHaveTextContent(/retry/i);
    });
  });
});
