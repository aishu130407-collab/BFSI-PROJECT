import React from 'react';

const Header = ({ theme, toggleTheme }) => {
  return (
    <header className="top-header">
      <div className="header-left">
        <h1>Dashboard Overview</h1>
        <p>AI-Driven Customer Intelligence for Modern Financial Institutions</p>
      </div>
      <div className="header-right">
        <div className="search-bar">
          <i className="fa-solid fa-search"></i>
          <input type="text" placeholder="Search customers, complaints..." />
        </div>
        <button className="icon-btn theme-toggle" onClick={toggleTheme} title="Toggle Theme">
          <i className={`fa-solid ${theme === 'dark' ? 'fa-sun' : 'fa-moon'}`}></i>
        </button>
        <button className="icon-btn notifications-btn">
          <i className="fa-solid fa-bell"></i>
          <span className="pulse"></span>
        </button>
        <div className="user-profile">
          <img src="https://ui-avatars.com/api/?name=Admin+User&background=0D8ABC&color=fff" alt="Profile" />
          <span>Admin</span>
        </div>
      </div>
    </header>
  );
};

export default Header;
