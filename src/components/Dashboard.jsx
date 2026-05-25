import React, { useEffect, useState, useRef } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
  Filler
} from 'chart.js';
import { Line, Doughnut } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
  Filler
);

// Counter Hook
const useCounter = (target, speed = 200) => {
  const [count, setCount] = useState(0);

  useEffect(() => {
    let current = 0;
    const inc = target / speed;
    
    const updateCount = () => {
      if (current < target) {
        current = Math.ceil(current + inc);
        setCount(current > target ? target : current);
        requestAnimationFrame(updateCount);
      } else {
        setCount(target);
      }
    };
    
    requestAnimationFrame(updateCount);
  }, [target, speed]);

  return count;
};

const AnimatedCounter = ({ target }) => {
  const count = useCounter(target);
  return <>{count.toLocaleString()}</>;
};

const Dashboard = ({ theme }) => {
  const trendChartRef = useRef(null);

  // Common chart options
  const commonOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false }
    },
    scales: {
      y: {
        grid: {
          color: theme === 'dark' ? 'rgba(255, 255, 255, 0.05)' : 'rgba(0, 0, 0, 0.05)',
          drawBorder: false
        },
        ticks: { color: theme === 'dark' ? '#94a3b8' : '#64748b' }
      },
      x: {
        grid: { display: false, drawBorder: false },
        ticks: { color: theme === 'dark' ? '#94a3b8' : '#64748b' }
      }
    }
  };

  const trendData = {
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug (AI Pred)'],
    datasets: [
      {
        label: 'Actual Complaints',
        data: [120, 190, 150, 220, 180, 250, 210, null],
        borderColor: '#38bdf8',
        backgroundColor: (context) => {
          const ctx = context.chart.ctx;
          const gradient = ctx.createLinearGradient(0, 0, 0, 400);
          gradient.addColorStop(0, 'rgba(56, 189, 248, 0.4)');
          gradient.addColorStop(1, 'rgba(56, 189, 248, 0.0)');
          return gradient;
        },
        borderWidth: 3,
        tension: 0.4,
        fill: true,
        pointBackgroundColor: theme === 'dark' ? '#050a15' : '#ffffff',
        pointBorderColor: '#38bdf8',
        pointBorderWidth: 2,
        pointRadius: 4,
        pointHoverRadius: 6
      },
      {
        label: 'AI Prediction (Escalation Risk)',
        data: [null, null, null, null, null, null, 210, 310],
        borderColor: '#ef4444',
        backgroundColor: (context) => {
          const ctx = context.chart.ctx;
          const gradient = ctx.createLinearGradient(0, 0, 0, 400);
          gradient.addColorStop(0, 'rgba(239, 68, 68, 0.4)');
          gradient.addColorStop(1, 'rgba(239, 68, 68, 0.0)');
          return gradient;
        },
        borderWidth: 3,
        borderDash: [5, 5],
        tension: 0.4,
        fill: true,
        pointBackgroundColor: theme === 'dark' ? '#050a15' : '#ffffff',
        pointBorderColor: '#ef4444',
        pointRadius: 4
      }
    ]
  };

  const sentimentData = {
    labels: ['Positive', 'Neutral', 'Angry/High Risk'],
    datasets: [{
      data: [45, 30, 25],
      backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
      borderWidth: 0,
      hoverOffset: 4
    }]
  };

  const churnData = {
    datasets: [{
      data: [12, 88],
      backgroundColor: ['#f59e0b', theme === 'dark' ? 'rgba(255, 255, 255, 0.05)' : 'rgba(0, 0, 0, 0.05)'],
      borderWidth: 0,
      circumference: 180,
      rotation: 270,
      cutout: '80%'
    }]
  };

  return (
    <div className="dashboard-content">
      {/* KPI Widgets Grid */}
      <section className="kpi-grid">
        <div className="kpi-card glass">
          <div className="kpi-header">
            <span className="kpi-title">Total Customers</span>
            <div className="kpi-icon primary-icon"><i className="fa-solid fa-users"></i></div>
          </div>
          <div className="kpi-body">
            <h2 className="counter"><AnimatedCounter target={124500} /></h2>
            <div className="kpi-trend positive">
              <i className="fa-solid fa-arrow-trend-up"></i>
              <span>+12.5%</span> <span className="trend-text">this month</span>
            </div>
          </div>
        </div>
        <div className="kpi-card glass">
          <div className="kpi-header">
            <span className="kpi-title">Active Complaints</span>
            <div className="kpi-icon warning-icon"><i className="fa-solid fa-circle-exclamation"></i></div>
          </div>
          <div className="kpi-body">
            <h2 className="counter"><AnimatedCounter target={342} /></h2>
            <div className="kpi-trend negative">
              <i className="fa-solid fa-arrow-trend-down"></i>
              <span>-4.2%</span> <span className="trend-text">this week</span>
            </div>
          </div>
        </div>
        <div className="kpi-card glass">
          <div className="kpi-header">
            <span className="kpi-title">Avg. Risk Score</span>
            <div className="kpi-icon critical-icon"><i className="fa-solid fa-bolt"></i></div>
          </div>
          <div className="kpi-body">
            <h2 className="counter"><AnimatedCounter target={18} /></h2><span className="unit">%</span>
            <div className="kpi-trend positive">
              <i className="fa-solid fa-arrow-trend-down"></i>
              <span>-2.1%</span> <span className="trend-text">this month</span>
            </div>
          </div>
        </div>
        <div className="kpi-card glass">
          <div className="kpi-header">
            <span className="kpi-title">AI Fraud Alerts</span>
            <div className="kpi-icon secondary-icon"><i className="fa-solid fa-user-secret"></i></div>
          </div>
          <div className="kpi-body">
            <h2 className="counter"><AnimatedCounter target={24} /></h2>
            <div className="kpi-trend negative">
              <i className="fa-solid fa-arrow-trend-up"></i>
              <span>+3 new</span> <span className="trend-text">today</span>
            </div>
          </div>
        </div>
      </section>

      {/* Charts Section */}
      <section className="charts-section">
        <div className="chart-container glass">
          <div className="chart-header">
            <h3>Complaint Trends & Escalation Predictor</h3>
            <div className="chart-actions">
              <select><option>This Week</option><option>This Month</option><option>This Year</option></select>
            </div>
          </div>
          <div className="chart-body" style={{ display: 'flex', flexDirection: 'column' }}>
            <div className="chart-wrapper" style={{ position: 'relative', height: '280px', width: '100%' }}>
              <Line 
                ref={trendChartRef}
                data={trendData} 
                options={{
                  ...commonOptions,
                  plugins: {
                    legend: {
                      display: true,
                      position: 'top',
                      labels: { color: theme === 'dark' ? '#94a3b8' : '#64748b', usePointStyle: true, boxWidth: 8 }
                    },
                    tooltip: {
                      backgroundColor: theme === 'dark' ? 'rgba(10, 19, 41, 0.9)' : 'rgba(255, 255, 255, 0.9)',
                      titleColor: theme === 'dark' ? '#fff' : '#0f172a',
                      bodyColor: theme === 'dark' ? '#fff' : '#0f172a',
                      borderColor: 'rgba(255,255,255,0.1)',
                      borderWidth: 1,
                      padding: 12,
                      displayColors: true
                    }
                  }
                }} 
              />
            </div>
          </div>
        </div>
        <div className="chart-container glass">
          <div className="chart-header">
            <h3>Customer Sentiment Engine</h3>
            <button className="icon-btn"><i className="fa-solid fa-ellipsis-vertical"></i></button>
          </div>
          <div className="chart-body" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'space-between' }}>
            <div className="chart-wrapper" style={{ position: 'relative', height: '220px', width: '100%' }}>
              <Doughnut 
                data={sentimentData} 
                options={{
                  responsive: true,
                  maintainAspectRatio: false,
                  cutout: '75%',
                  plugins: {
                    legend: { display: false },
                    tooltip: {
                      backgroundColor: theme === 'dark' ? 'rgba(10, 19, 41, 0.9)' : 'rgba(255, 255, 255, 0.9)',
                      titleColor: theme === 'dark' ? '#fff' : '#0f172a',
                      bodyColor: theme === 'dark' ? '#fff' : '#0f172a',
                      padding: 12
                    }
                  }
                }} 
              />
            </div>
            <div className="sentiment-legend" style={{ marginTop: '20px' }}>
              <div className="legend-item"><span className="dot pos"></span> Positive 😊</div>
              <div className="legend-item"><span className="dot neu"></span> Neutral 😐</div>
              <div className="legend-item"><span className="dot neg"></span> Angry 😡</div>
            </div>
          </div>
        </div>
      </section>

      {/* Bottom Section */}
      <section className="bottom-section">
        <div className="alerts-container glass">
          <div className="section-header">
            <h3>Real-Time Notification Center</h3>
            <span className="live-indicator"><i className="fa-solid fa-circle"></i> Live</span>
          </div>
          <div className="alerts-list">
            <div className="alert-item critical">
              <div className="alert-icon"><i className="fa-solid fa-triangle-exclamation"></i></div>
              <div className="alert-content">
                <h4>High-risk complaint detected</h4>
                <p>Fraud possibility flagged from Chennai branch transactions.</p>
                <span className="alert-time">Just now</span>
              </div>
              <button className="action-btn">Review</button>
            </div>
            <div className="alert-item warning">
              <div className="alert-icon"><i className="fa-solid fa-clock"></i></div>
              <div className="alert-content">
                <h4>SLA Breach Warning</h4>
                <p>Ticket #4928 approaching 48h limit without resolution.</p>
                <span className="alert-time">12 mins ago</span>
              </div>
              <button className="action-btn">Escalate</button>
            </div>
            <div className="alert-item info">
              <div className="alert-icon"><i className="fa-solid fa-robot"></i></div>
              <div className="alert-content">
                <h4>AI Resolution Suggestion</h4>
                <p>Automated refund recommended for Ticket #4910 based on policy.</p>
                <span className="alert-time">45 mins ago</span>
              </div>
              <button className="action-btn">Approve</button>
            </div>
          </div>
        </div>

        <div className="intelligence-container glass">
          <div className="section-header">
            <h3>Customer Score & Churn Risk</h3>
          </div>
          <div className="intelligence-content">
            <div className="churn-meter" style={{ position: 'relative', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
              <div style={{ position: 'relative', height: '180px', width: '100%' }}>
                <Doughnut 
                  data={churnData} 
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { tooltip: { enabled: false }, legend: { display: false } }
                  }} 
                />
              </div>
              <div className="meter-text" style={{ position: 'absolute', top: '60%' }}>
                <h4>12%</h4>
                <p>Overall Risk</p>
              </div>
            </div>
            <div className="ai-recommendations">
              <h4>Smart Recommendations</h4>
              <ul>
                <li><i className="fa-solid fa-check-circle"></i> Prioritize handling of angry sentiments from premium users.</li>
                <li><i className="fa-solid fa-check-circle"></i> Assign 3 more agents to the fraud verification department.</li>
                <li><i className="fa-solid fa-check-circle"></i> Review recent transaction declines in Southern region.</li>
              </ul>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Dashboard;
