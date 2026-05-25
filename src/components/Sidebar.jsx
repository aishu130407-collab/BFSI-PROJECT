import React from 'react';

const Sidebar = () => {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="logo">
          <i className="fa-solid fa-brain"></i>
          <span>CIP Platform</span>
        </div>
      </div>
      <nav className="sidebar-nav">
        <ul>
          <li className="active"><a href="#"><i className="fa-solid fa-border-all"></i> Dashboard</a></li>
          <li><a href="#"><i className="fa-solid fa-users-viewfinder"></i> Customer Insights</a></li>
          <li><a href="#"><i className="fa-solid fa-comment-dots"></i> Complaints</a></li>
          <li><a href="#"><i className="fa-solid fa-chart-network"></i> AI Analytics</a></li>
          <li><a href="#"><i className="fa-solid fa-shield-halved"></i> Fraud Monitoring</a></li>
          <li><a href="#"><i className="fa-solid fa-chart-pie"></i> Reports</a></li>
          <li><a href="#"><i className="fa-solid fa-bell"></i> Notifications <span className="badge">3</span></a></li>
          <li><a href="#"><i className="fa-solid fa-people-group"></i> Team Performance</a></li>
        </ul>
        <ul className="sidebar-bottom">
          <li><a href="#"><i className="fa-solid fa-gear"></i> Settings</a></li>
          <li><a href="#"><i className="fa-solid fa-arrow-right-from-bracket"></i> Logout</a></li>
        </ul>
      </nav>
    </aside>
  );
};

export default Sidebar;
