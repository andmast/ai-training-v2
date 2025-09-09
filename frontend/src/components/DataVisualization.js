import React, { useEffect, useRef } from 'react';
import Chart from 'chart.js/auto';
import './DataVisualization.css';

const DataVisualization = ({ data, isLoading = false }) => {
  const chartRef = useRef(null);
  const chartInstanceRef = useRef(null);

  // Chart configuration
  const getChartConfig = (data) => {
    if (!data) return null;

    // Handle new analytics response format
    const visualization = data.visualization;
    const chartData = visualization?.chart;
    const tableData = visualization?.table?.data || data.result?.data;

    if (!chartData && !tableData) return null;

    // Use chart configuration from backend if available
    if (chartData) {
      const config = {
        type: chartData.type || 'bar',
        data: {
          labels: chartData.labels || [],
          datasets: [{
            label: chartData.title || 'Analytics Data',
            data: chartData.data || [],
            backgroundColor: [
              'rgba(54, 162, 235, 0.6)',
              'rgba(255, 99, 132, 0.6)',
              'rgba(255, 206, 86, 0.6)',
              'rgba(75, 192, 192, 0.6)',
              'rgba(153, 102, 255, 0.6)',
              'rgba(255, 159, 64, 0.6)',
              'rgba(201, 203, 207, 0.6)',
              'rgba(83, 102, 255, 0.6)',
              'rgba(255, 193, 7, 0.6)',
              'rgba(40, 167, 69, 0.6)'
            ],
            borderColor: [
              'rgba(54, 162, 235, 1)',
              'rgba(255, 99, 132, 1)',
              'rgba(255, 206, 86, 1)',
              'rgba(75, 192, 192, 1)',
              'rgba(153, 102, 255, 1)',
              'rgba(255, 159, 64, 1)',
              'rgba(201, 203, 207, 1)',
              'rgba(83, 102, 255, 1)',
              'rgba(255, 193, 7, 1)',
              'rgba(40, 167, 69, 1)'
            ],
            borderWidth: 2
          }]
        },
        options: chartData.options || {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            title: {
              display: true,
              text: chartData.title || 'Analytics Dashboard',
              font: {
                size: 16
              }
            },
            legend: {
              display: true,
              position: 'top'
            }
          },
          scales: {
            y: {
              beginAtZero: true,
              grid: {
                color: 'rgba(0, 0, 0, 0.1)'
              }
            },
            x: {
              grid: {
                color: 'rgba(0, 0, 0, 0.1)'
              }
            }
          },
          animation: {
            duration: 1000,
            easing: 'easeInOutQuart'
          }
        }
      };

      // Apply currency formatting if specified
      if (chartData.currency) {
        config.options.scales.y.ticks = {
          callback: function(value) {
            return '$' + value.toLocaleString();
          }
        };
      }

      return config;
    }

    // Legacy fallback for old data format
    if (tableData && Array.isArray(tableData)) {
      const labels = tableData.map(item => 
        item.company_name || item.month || item.label || item.name || item.date || `Item ${tableData.indexOf(item) + 1}`
      );
      const values = tableData.map(item => 
        item.total_redemption || item.users || item.revenue || item.value || item.count || 0
      );

      return {
        type: 'bar',
        data: {
          labels: labels,
          datasets: [{
            label: 'Analytics Data',
            data: values,
            backgroundColor: 'rgba(54, 162, 235, 0.6)',
            borderColor: 'rgba(54, 162, 235, 1)',
            borderWidth: 2
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            title: {
              display: true,
              text: 'Analytics Dashboard',
              font: { size: 16 }
            }
          },
          scales: {
            y: { beginAtZero: true }
          }
        }
      };
    }

    return null;
  };

  // Update chart when data changes
  useEffect(() => {
    if (!chartRef.current || !data) return;

    // Destroy existing chart
    if (chartInstanceRef.current) {
      chartInstanceRef.current.destroy();
      chartInstanceRef.current = null;
    }

    // Create new chart
    const config = getChartConfig(data);
    if (config) {
      try {
        chartInstanceRef.current = new Chart(chartRef.current, config);
      } catch (error) {
        console.error('Error creating chart:', error);
      }
    }

    // Cleanup function
    return () => {
      if (chartInstanceRef.current) {
        chartInstanceRef.current.destroy();
        chartInstanceRef.current = null;
      }
    };
  }, [data]);

  // Render summary statistics
  const renderSummary = () => {
    if (!data) return null;

    const visualization = data.visualization;
    const tableData = visualization?.table?.data || data.result?.data;
    
    if (!tableData || !Array.isArray(tableData) || tableData.length === 0) return null;

    // Extract values for calculation
    const values = tableData.map(item => 
      item.total_redemption || item.users || item.revenue || item.value || item.count || 0
    );

    const total = values.reduce((sum, value) => sum + (value || 0), 0);
    const average = total / values.length;
    const max = Math.max(...values);

    const formatValue = (value) => {
      const isMonetary = visualization?.chart?.currency || 
                        tableData.some(item => item.total_redemption !== undefined);
      if (isMonetary) {
        return '$' + value.toLocaleString();
      }
      return value.toLocaleString();
    };

    return (
      <div className="summary-stats">
        <div className="stat-card">
          <span className="stat-label">Total</span>
          <span className="stat-value">{formatValue(total)}</span>
        </div>
        <div className="stat-card">
          <span className="stat-label">Average</span>
          <span className="stat-value">{formatValue(Math.round(average))}</span>
        </div>
        <div className="stat-card">
          <span className="stat-label">Peak</span>
          <span className="stat-value">{formatValue(max)}</span>
        </div>
      </div>
    );
  };

  // Render insights section
  const renderInsights = () => {
    const insights = data?.visualization?.insights;
    const summary = data?.visualization?.summary;
    
    if (!insights && !summary) return null;

    return (
      <div className="insights-section">
        <h3>AI Insights</h3>
        {summary && (
          <div className="summary-text">
            <p>{summary}</p>
          </div>
        )}
        {insights && insights.length > 0 && (
          <div className="insights-list">
            <ul>
              {insights.map((insight, index) => (
                <li key={index}>{insight}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    );
  };

  // Render data table
  const renderDataTable = () => {
    const visualization = data?.visualization;
    const tableData = visualization?.table?.data || data?.result?.data;
    
    if (!tableData || !Array.isArray(tableData) || tableData.length === 0) return null;

    const columns = Object.keys(tableData[0]);

    return (
      <div className="data-table-container">
        <h3>Raw Data</h3>
        <div className="table-wrapper">
          <table className="data-table" role="table">
            <thead>
              <tr role="row">
                {columns.map(column => (
                  <th key={column} role="columnheader">
                    {column.charAt(0).toUpperCase() + column.slice(1).replace(/_/g, ' ')}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {tableData.map((item, index) => (
                <tr key={index} role="row">
                  {columns.map(column => (
                    <td key={column} role="cell">
                      {typeof item[column] === 'number' ? 
                        (column.includes('redemption') || column.includes('amount') ? 
                          '$' + item[column].toLocaleString() : 
                          item[column].toLocaleString()
                        ) : 
                        item[column]
                      }
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        
        {/* Show SQL query if available */}
        {visualization?.table?.sql && (
          <div className="sql-query">
            <h4>Generated SQL Query</h4>
            <pre><code>{visualization.table.sql}</code></pre>
            <div className="query-stats">
              <span>Records: {visualization.table.count || tableData.length}</span>
              <span>Execution Time: {(visualization.table.executionTime * 1000).toFixed(2)}ms</span>
            </div>
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="data-visualization" role="region" aria-label="Data Visualization">
      <div className="visualization-header">
        <h2>Data Insights</h2>
        {isLoading && (
          <div className="loading-indicator" aria-label="Loading data">
            <span className="spinner">⏳</span>
            <span>Loading...</span>
          </div>
        )}
      </div>

      {data ? (
        <div className="visualization-content">
          {/* AI Insights */}
          {renderInsights()}

          {/* Summary Statistics */}
          {renderSummary()}

          {/* Chart Container */}
          <div className="chart-container">
            <canvas
              ref={chartRef}
              role="img"
              aria-label="Analytics chart visualization"
            />
          </div>

          {/* Data Table */}
          {renderDataTable()}
        </div>
      ) : (
        <div className="no-data-message">
          <div className="placeholder-chart">
            <span>📊</span>
            <h3>No Data Yet</h3>
            <p>Send a query to generate visualizations</p>
            <div className="example-queries">
              <p>Try asking:</p>
              <ul>
                <li>"Show me the top 5 merchants by redemption value"</li>
                <li>"What are the total redemptions by month?"</li>
                <li>"Display user analytics"</li>
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DataVisualization;
