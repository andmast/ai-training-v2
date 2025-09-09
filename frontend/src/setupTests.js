import '@testing-library/jest-dom';

// Mock WebSocket globally for all tests
global.WebSocket = jest.fn(() => ({
  send: jest.fn(),
  close: jest.fn(),
  readyState: WebSocket.OPEN,
  addEventListener: jest.fn(),
  removeEventListener: jest.fn(),
  dispatchEvent: jest.fn(),
}));

// Mock Chart.js
jest.mock('chart.js', () => ({
  Chart: {
    register: jest.fn(),
  },
  CategoryScale: jest.fn(),
  LinearScale: jest.fn(),
  BarElement: jest.fn(),
  LineElement: jest.fn(),
  PointElement: jest.fn(),
  Title: jest.fn(),
  Tooltip: jest.fn(),
  Legend: jest.fn(),
}));

// Mock react-chartjs-2
jest.mock('react-chartjs-2', () => ({
  Bar: ({ data, options, ...props }) => (
    <div data-testid="chart-canvas" data-chart-type="bar" {...props}>
      Mock Bar Chart
    </div>
  ),
  Line: ({ data, options, ...props }) => (
    <div data-testid="chart-canvas" data-chart-type="line" {...props}>
      Mock Line Chart
    </div>
  ),
  Pie: ({ data, options, ...props }) => (
    <div data-testid="chart-canvas" data-chart-type="pie" {...props}>
      Mock Pie Chart
    </div>
  ),
}));

// Mock ResizeObserver
global.ResizeObserver = jest.fn().mockImplementation(() => ({
  observe: jest.fn(),
  unobserve: jest.fn(),
  disconnect: jest.fn(),
}));

// Mock window.matchMedia
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: jest.fn().mockImplementation(query => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: jest.fn(), // deprecated
    removeListener: jest.fn(), // deprecated
    addEventListener: jest.fn(),
    removeEventListener: jest.fn(),
    dispatchEvent: jest.fn(),
  })),
});

// Mock console.error to suppress React warnings in tests
const originalError = console.error;
beforeAll(() => {
  console.error = (...args) => {
    if (
      typeof args[0] === 'string' &&
      args[0].includes('Warning: ReactDOM.render is deprecated')
    ) {
      return;
    }
    originalError.call(console, ...args);
  };
});

afterAll(() => {
  console.error = originalError;
});

// Global test utilities
global.createMockWebSocketMessage = (type, data) => ({
  data: JSON.stringify({ type, ...data })
});

global.waitForWebSocketMessage = (mockWs, messageCount = 1) => {
  return new Promise(resolve => {
    let count = 0;
    const originalSend = mockWs.send;
    mockWs.send = (...args) => {
      originalSend.apply(mockWs, args);
      count++;
      if (count >= messageCount) {
        resolve();
      }
    };
  });
};
