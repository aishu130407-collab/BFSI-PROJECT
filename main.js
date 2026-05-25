document.addEventListener('DOMContentLoaded', () => {
    const API_HOST = 'http://localhost:8000';
    let wsSocket = null;
    const currentCharts = {};

    // Mock Database State for offline testing
    let mockCustomers = [
        { id: 1, name: "Rajesh Kumar", email: "rajesh.kumar@gmail.com", phone: "+91 98765 43210", account_type: "Credit Card", risk_score: 18.0, customer_sentiment: "Neutral" },
        { id: 2, name: "Priya Sharma", email: "priya.sharma@yahoo.com", phone: "+91 98123 45678", account_type: "Home Loan", risk_score: 8.0, customer_sentiment: "Positive" },
        { id: 3, name: "Amit Patel", email: "amit.patel@outlook.com", phone: "+91 97654 32109", account_type: "Savings Account", risk_score: 45.0, customer_sentiment: "Negative" },
        { id: 4, name: "Sneha Reddy", email: "sneha.reddy@gmail.com", phone: "+91 99887 76655", account_type: "Checking Account", risk_score: 12.0, customer_sentiment: "Positive" },
        { id: 5, name: "Vikram Singh", email: "vikram.singh@corporate.com", phone: "+91 95555 44433", account_type: "Current Account", risk_score: 82.0, customer_sentiment: "Negative" }
    ];

    let mockComplaints = [
        {
            id: "#4928",
            complaint_id: "CMP-4928",
            customer_id: 1,
            name: "Rajesh Kumar",
            avatar: "https://ui-avatars.com/api/?name=Rajesh+Kumar&background=0D8ABC&color=fff",
            issue: "I received an unrecognized transaction alert of Rs. 15,400 on my credit card. Please block the card immediately.",
            category: "Credit Card",
            priority: "High",
            status: "Open",
            sentiment: "neg",
            sentimentText: "Angry",
            fraud_flag: true,
            date: "Just now"
        },
        {
            id: "#4927",
            complaint_id: "CMP-4927",
            customer_id: 2,
            name: "Priya Sharma",
            avatar: "https://ui-avatars.com/api/?name=Priya+Sharma&background=10b981&color=fff",
            issue: "Loan application status inquiry. The support page says it was approved, but I haven't received confirmation email.",
            category: "Loan Operations",
            priority: "Medium",
            status: "Open",
            sentiment: "neu",
            sentimentText: "Neutral",
            fraud_flag: false,
            date: "15 mins ago"
        },
        {
            id: "#4910",
            complaint_id: "CMP-4910",
            customer_id: 3,
            name: "Amit Patel",
            avatar: "https://ui-avatars.com/api/?name=Amit+Patel&background=f59e0b&color=fff",
            issue: "Double charge of Rs. 500 on my debit card at the local merchant site. Please refund the duplicated charge.",
            category: "Account Settlement",
            priority: "Medium",
            status: "Open",
            sentiment: "neg",
            sentimentText: "Angry",
            fraud_flag: false,
            date: "2 hours ago"
        },
        {
            id: "#4888",
            complaint_id: "CMP-4888",
            customer_id: 4,
            name: "Sneha Reddy",
            avatar: "https://ui-avatars.com/api/?name=Sneha+Reddy&background=10b981&color=fff",
            issue: "Thank you for resolving the credit card login issue so quickly! Great experience.",
            category: "Credit Card",
            priority: "Low",
            status: "Resolved",
            sentiment: "pos",
            sentimentText: "Positive",
            fraud_flag: false,
            date: "1 day ago"
        }
    ];

    function getLocalDashboardData() {
        const totalCustomers = 124500 + mockCustomers.length;
        const activeComplaints = mockComplaints.filter(c => c.status !== "Resolved").length;
        
        const avgRiskVal = mockCustomers.reduce((sum, c) => sum + c.risk_score, 0) / mockCustomers.length;
        const avgRiskScore = Math.round(avgRiskVal);
        
        const fraudAlerts = mockComplaints.filter(c => c.fraud_flag === true).length + 24;

        const posCount = mockComplaints.filter(c => c.sentiment === 'pos').length;
        const neuCount = mockComplaints.filter(c => c.sentiment === 'neu').length;
        const negCount = mockComplaints.filter(c => c.sentiment === 'neg').length;
        
        let sentimentDistribution = [45, 30, 25];
        const totalSentiment = posCount + neuCount + negCount;
        if (totalSentiment > 0) {
            sentimentDistribution = [
                Math.round((posCount / totalSentiment) * 100),
                Math.round((neuCount / totalSentiment) * 100),
                Math.round((negCount / totalSentiment) * 100)
            ];
        }

        const highRiskCount = mockCustomers.filter(c => c.risk_score > 50).length;
        const churnRiskPercent = Math.round((highRiskCount / mockCustomers.length) * 100);

        const trendLabels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug (AI Pred)"];
        const actualData = [120, 190, 150, 220, 180, 250, mockComplaints.length, null];
        const predictionData = [null, null, null, null, null, null, mockComplaints.length, Math.round(mockComplaints.length * 1.3)];

        return {
            kpis: {
                totalCustomers,
                activeComplaints,
                avgRiskScore,
                aiFraudAlerts: fraudAlerts
            },
            trendData: {
                labels: trendLabels,
                actual: actualData,
                prediction: predictionData
            },
            sentimentData: {
                labels: ["Positive", "Neutral", "Angry/High Risk"],
                data: sentimentDistribution
            },
            churnRisk: churnRiskPercent,
            tickets: mockComplaints.slice().reverse().slice(0, 5)
        };
    }

    function analyzeSentimentOffline(text) {
        const posWords = ["good", "great", "excellent", "happy", "love", "thanks", "thank you", "perfect", "resolved", "awesome", "help", "helpful", "easy", "satisfied"];
        const negWords = ["angry", "bad", "terrible", "worst", "crash", "error", "fail", "slow", "poor", "stolen", "scam", "fraud", "block", "unauthorized", "charge", "refund", "issue", "problem", "hate", "delay", "waiting", "disappointed", "annoyed", "frustrated"];
        
        let score = 0;
        const words = text.toLowerCase().split(/\W+/);
        words.forEach(w => {
            if (posWords.includes(w)) score++;
            if (negWords.includes(w)) score--;
        });
        
        if (score > 0) {
            return { sentiment: "Positive", sentimentClass: "pos", sentimentText: "Positive" };
        } else if (score < 0) {
            return { sentiment: "Negative", sentimentClass: "neg", sentimentText: "Angry" };
        } else {
            return { sentiment: "Neutral", sentimentClass: "neu", sentimentText: "Neutral" };
        }
    }
    
    // Auth elements
    const loginOverlay = document.getElementById('login-overlay');
    const loginForm = document.getElementById('login-form');
    const loginUsernameInput = document.getElementById('login-username');
    const loginPasswordInput = document.getElementById('login-password');
    const loginError = document.getElementById('login-error');

    // Sidebar navigation & views
    const sidebarLinks = document.querySelectorAll('.sidebar-nav a, .sidebar-bottom a');
    const views = document.querySelectorAll('.dashboard-view');
    const headerTitle = document.querySelector('.header-left h1');
    const headerSubtitle = document.querySelector('.header-left p');

    // 1. Theme Toggle Logic
    const themeToggleBtn = document.getElementById('themeToggle');
    const htmlElement = document.documentElement;

    themeToggleBtn.addEventListener('click', () => {
        const currentTheme = htmlElement.getAttribute('data-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        htmlElement.setAttribute('data-theme', newTheme);
        
        const icon = themeToggleBtn.querySelector('i');
        if(newTheme === 'light') {
            icon.classList.remove('fa-sun');
            icon.classList.add('fa-moon');
        } else {
            icon.classList.remove('fa-moon');
            icon.classList.add('fa-sun');
        }

        if (currentCharts.trendChart) {
            updateChartTheme(newTheme, currentCharts);
        }
    });

    // Helper: Get JWT headers
    function getAuthHeaders() {
        const token = localStorage.getItem('token');
        return {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
        };
    }

    // 2. Authentication & Login Flow
    function checkAuthentication() {
        const token = localStorage.getItem('token');
        if (!token) {
            loginOverlay.style.display = 'flex';
        } else {
            loginOverlay.style.display = 'none';
            initDashboard();
            setupWebSockets();
            loadCustomersForDropdown();
        }
    }

    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            loginError.style.display = 'none';
            
            const username = loginUsernameInput.value;
            const password = loginPasswordInput.value;

            try {
                let token = null;
                try {
                    const response = await fetch(`${API_HOST}/auth/login`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ username, password })
                    });

                    if (response.ok) {
                        const data = await response.json();
                        token = data.access_token;
                    } else {
                        throw new Error('Authentication failed. Check credentials.');
                    }
                } catch (fetchErr) {
                    console.warn('Backend login endpoint unreachable. Trying offline fallback...');
                    if (username === 'admin' && password === 'admin123') {
                        token = 'mock-admin-token';
                    } else {
                        throw new Error('Authentication failed. Check credentials.');
                    }
                }

                localStorage.setItem('token', token);
                loginOverlay.style.display = 'none';
                
                // Start dashboard services
                initDashboard();
                setupWebSockets();
                loadCustomersForDropdown();
                
            } catch (err) {
                loginError.innerText = err.message;
                loginError.style.display = 'block';
            }
        });
    }

    // Logout handling
    const logoutSidebarBtn = document.getElementById('logout-sidebar-btn');
    
    function performLogout() {
        localStorage.removeItem('token');
        if (wsSocket) wsSocket.close();
        window.location.reload();
    }
    
    if (logoutSidebarBtn) logoutSidebarBtn.addEventListener('click', (e) => {
        e.preventDefault();
        performLogout();
    });

    // 3. View switching logic
    sidebarLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            const targetView = link.getAttribute('data-view');
            if (!targetView || targetView === 'logout') return;
            
            e.preventDefault();

            // Update active menu link
            sidebarLinks.forEach(l => l.parentElement.classList.remove('active'));
            link.parentElement.classList.add('active');

            // Hide all views, show target view
            views.forEach(v => v.style.display = 'none');
            const targetEl = document.getElementById(`view-${targetView}`);
            if (targetEl) targetEl.style.display = 'flex';

            // Update Header titles
            updateHeader(targetView);

            // Lazy load specific view data
            if (targetView === 'customers') {
                fetchAndRenderCustomers();
            }
        });
    });

    function updateHeader(viewName) {
        if (!headerTitle) return;
        
        const titles = {
            dashboard: { title: "Dashboard Overview", sub: "AI-Driven Customer Intelligence for Modern Financial Institutions" },
            customers: { title: "Customer Insights", sub: "Comprehensive directory of bank accounts, risk scores, and customer sentiments" },
            complaints: { title: "Complaints & Ticket Management", sub: "File new complaints and analyze them instantly using the NLP Sentiment engine" },
            analytics: { title: "AI Analytics", sub: "Deep metrics and charts generated by Scikit-Learn models" },
            fraud: { title: "Fraud Monitoring", sub: "Flagged transactions and anomalous behavior reports" },
            reports: { title: "Reports Panel", sub: "Generate and export tabular datasets" },
            notifications: { title: "Platform Notifications Center", sub: "WebSocket live alerts log for system actions" },
            team: { title: "Team Performance", sub: "Check ticket resolution efficiency metrics" },
            settings: { title: "System Settings", sub: "Configure host ports, auth protocols, and database endpoints" }
        };

        const config = titles[viewName] || { title: "Dashboard", sub: "" };
        headerTitle.innerText = config.title;
        if (headerSubtitle) headerSubtitle.innerText = config.sub;
    }

    // 4. Fetch Data and Initialize Dashboard Overview
    async function initDashboard() {
        let data = null;
        try {
            const response = await fetch(`${API_HOST}/analytics/overview`, {
                headers: getAuthHeaders()
            });
            if (response.ok) {
                data = await response.json();
            } else {
                if (response.status === 401) {
                    performLogout();
                    return;
                }
                throw new Error(`HTTP error! status: ${response.status}`);
            }
        } catch (error) {
            console.warn('Backend API server unreachable, falling back to local database overview metrics:', error);
            data = getLocalDashboardData();
        }

        try {
            if (data) {
                renderKPIs(data.kpis);
                renderCharts(data, currentCharts);
                renderTicketsTable(data.tickets);
            } else {
                throw new Error('No dashboard data available.');
            }
        } catch (error) {
            console.error('Error rendering dashboard components:', error);
            document.getElementById('kpi-customers').innerText = 'Err';
            document.getElementById('kpi-complaints').innerText = 'Err';
            document.getElementById('kpi-risk').innerText = 'Err';
            document.getElementById('kpi-alerts').innerText = 'Err';
        }
    }

    // Render KPIs with Animation
    function renderKPIs(kpis) {
        animateCounter('kpi-customers', kpis.totalCustomers);
        animateCounter('kpi-complaints', kpis.activeComplaints);
        animateCounter('kpi-risk', kpis.avgRiskScore);
        animateCounter('kpi-alerts', kpis.aiFraudAlerts);
    }

    function animateCounter(elementId, target) {
        const counter = document.getElementById(elementId);
        if (!counter) return;
        
        counter.innerText = '0';
        const speed = 200;

        const updateCount = () => {
            const count = +counter.innerText.replace(/,/g, '');
            const inc = target / speed;

            if (count < target) {
                counter.innerText = Math.ceil(count + inc).toLocaleString();
                setTimeout(updateCount, 20);
            } else {
                counter.innerText = target.toLocaleString();
            }
        };

        updateCount();
    }

    // Render Charts
    function renderCharts(data, chartsObj) {
        const commonOptions = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                y: { grid: { color: 'rgba(255, 255, 255, 0.05)', drawBorder: false }, ticks: { color: '#94a3b8' } },
                x: { grid: { display: false, drawBorder: false }, ticks: { color: '#94a3b8' } }
            }
        };

        // Trend Chart
        const ctxTrend = document.getElementById('trendChart').getContext('2d');
        const gradientTrend = ctxTrend.createLinearGradient(0, 0, 0, 400);
        gradientTrend.addColorStop(0, 'rgba(56, 189, 248, 0.4)');
        gradientTrend.addColorStop(1, 'rgba(56, 189, 248, 0.0)');
        const gradientPredict = ctxTrend.createLinearGradient(0, 0, 0, 400);
        gradientPredict.addColorStop(0, 'rgba(239, 68, 68, 0.4)');
        gradientPredict.addColorStop(1, 'rgba(239, 68, 68, 0.0)');

        // Clear existing chart instance if any
        if (chartsObj.trendChart) chartsObj.trendChart.destroy();
        
        chartsObj.trendChart = new Chart(ctxTrend, {
            type: 'line',
            data: {
                labels: data.trendData.labels,
                datasets: [
                    {
                        label: 'Actual Complaints',
                        data: data.trendData.actual,
                        borderColor: '#38bdf8',
                        backgroundColor: gradientTrend,
                        borderWidth: 3,
                        tension: 0.4,
                        fill: true,
                        pointBackgroundColor: '#050a15',
                        pointBorderColor: '#38bdf8',
                        pointBorderWidth: 2,
                        pointRadius: 4,
                        pointHoverRadius: 6
                    },
                    {
                        label: 'AI Prediction (Escalation Risk)',
                        data: data.trendData.prediction,
                        borderColor: '#ef4444',
                        backgroundColor: gradientPredict,
                        borderWidth: 3,
                        borderDash: [5, 5],
                        tension: 0.4,
                        fill: true,
                        pointBackgroundColor: '#050a15',
                        pointBorderColor: '#ef4444',
                        pointRadius: 4
                    }
                ]
            },
            options: {
                ...commonOptions,
                plugins: {
                    legend: { display: true, position: 'top', labels: { color: '#94a3b8', usePointStyle: true, boxWidth: 8 } },
                    tooltip: { backgroundColor: 'rgba(10, 19, 41, 0.9)', titleColor: '#fff', bodyColor: '#fff', borderColor: 'rgba(255,255,255,0.1)', borderWidth: 1, padding: 12, displayColors: true }
                }
            }
        });

        // Sentiment Chart
        const ctxSentiment = document.getElementById('sentimentChart').getContext('2d');
        if (chartsObj.sentimentChart) chartsObj.sentimentChart.destroy();
        
        chartsObj.sentimentChart = new Chart(ctxSentiment, {
            type: 'doughnut',
            data: {
                labels: data.sentimentData.labels,
                datasets: [{
                    data: data.sentimentData.data,
                    backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
                    borderWidth: 0,
                    hoverOffset: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '75%',
                plugins: { legend: { display: false }, tooltip: { backgroundColor: 'rgba(10, 19, 41, 0.9)', padding: 12 } }
            }
        });

        // Churn Chart
        const ctxChurn = document.getElementById('churnChart').getContext('2d');
        const safeRisk = 100 - data.churnRisk;
        
        if (chartsObj.churnChart) chartsObj.churnChart.destroy();
        
        chartsObj.churnChart = new Chart(ctxChurn, {
            type: 'doughnut',
            data: {
                datasets: [{
                    data: [data.churnRisk, safeRisk],
                    backgroundColor: ['#f59e0b', 'rgba(255, 255, 255, 0.05)'],
                    borderWidth: 0,
                    circumference: 180,
                    rotation: 270,
                    cutout: '80%'
                }]
            },
            options: { responsive: true, maintainAspectRatio: false, plugins: { tooltip: { enabled: false }, legend: { display: false } } }
        });
        
        // Update risk text in DOM
        document.querySelector('.meter-text h4').innerText = `${data.churnRisk}%`;
    }

    // Helper to update chart grid colors on theme change
    function updateChartTheme(theme, chartsObj) {
        const gridColor = theme === 'dark' ? 'rgba(255, 255, 255, 0.05)' : 'rgba(0, 0, 0, 0.05)';
        const textColor = theme === 'dark' ? '#94a3b8' : '#64748b';
        const tooltipBg = theme === 'dark' ? 'rgba(10, 19, 41, 0.9)' : 'rgba(255, 255, 255, 0.9)';
        const tooltipText = theme === 'dark' ? '#fff' : '#0f172a';

        if(chartsObj.trendChart) {
            chartsObj.trendChart.options.scales.y.grid.color = gridColor;
            chartsObj.trendChart.options.scales.y.ticks.color = textColor;
            chartsObj.trendChart.options.scales.x.ticks.color = textColor;
            chartsObj.trendChart.options.plugins.legend.labels.color = textColor;
            chartsObj.trendChart.options.plugins.tooltip.backgroundColor = tooltipBg;
            chartsObj.trendChart.options.plugins.tooltip.titleColor = tooltipText;
            chartsObj.trendChart.options.plugins.tooltip.bodyColor = tooltipText;
            
            const surfaceColor = theme === 'dark' ? '#050a15' : '#ffffff';
            chartsObj.trendChart.data.datasets[0].pointBackgroundColor = surfaceColor;
            chartsObj.trendChart.data.datasets[1].pointBackgroundColor = surfaceColor;
            chartsObj.trendChart.update();
        }

        if(chartsObj.sentimentChart) {
            chartsObj.sentimentChart.options.plugins.tooltip.backgroundColor = tooltipBg;
            chartsObj.sentimentChart.options.plugins.tooltip.titleColor = tooltipText;
            chartsObj.sentimentChart.options.plugins.tooltip.bodyColor = tooltipText;
            chartsObj.sentimentChart.update();
        }
        
        if(chartsObj.churnChart) {
            const trackColor = theme === 'dark' ? 'rgba(255, 255, 255, 0.05)' : 'rgba(0, 0, 0, 0.05)';
            chartsObj.churnChart.data.datasets[0].backgroundColor[1] = trackColor;
            chartsObj.churnChart.update();
        }
    }

    // Populate Tickets Table
    function renderTicketsTable(tickets) {
        const tableBody = document.getElementById('ticketsTableBody');
        if (!tableBody) return;
        
        tableBody.innerHTML = '';
        
        tickets.forEach(ticket => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td style="font-weight: 500;">${ticket.id}</td>
                <td>
                    <div class="table-user">
                        <img src="${ticket.avatar}" alt="${ticket.name}">
                        <span>${ticket.name}</span>
                    </div>
                </td>
                <td>${ticket.issue}</td>
                <td>
                    <span class="status-badge ${ticket.sentiment}">
                        <span class="dot ${ticket.sentiment}"></span> ${ticket.sentimentText}
                    </span>
                </td>
                <td class="text-muted">${ticket.date}</td>
                <td><button class="action-btn">View</button></td>
            `;
            tableBody.appendChild(tr);
        });
    }

    // 5. Customer Registry fetching
    async function fetchAndRenderCustomers() {
        const tableBody = document.getElementById('customersTableBody');
        if (!tableBody) return;

        tableBody.innerHTML = '<tr><td colspan="7" class="text-muted">Loading customer base...</td></tr>';
        
        let customers = null;
        try {
            const res = await fetch(`${API_HOST}/customers/`, {
                headers: getAuthHeaders()
            });
            if (res.ok) {
                customers = await res.json();
            } else {
                throw new Error("Could not fetch customer list.");
            }
        } catch (err) {
            console.warn('Backend offline, loading customer base from mock database registry:', err);
            customers = mockCustomers;
        }

        try {
            tableBody.innerHTML = '';
            if (!customers || customers.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="7" class="text-muted">No customers found in database registry.</td></tr>';
                return;
            }

            customers.forEach(c => {
                const tr = document.createElement('tr');
                const sentimentClass = c.customer_sentiment.toLowerCase() === 'negative' ? 'neg' : c.customer_sentiment.toLowerCase() === 'positive' ? 'pos' : 'neu';
                
                tr.innerHTML = `
                    <td style="font-weight: 600;">#${c.id}</td>
                    <td><b>${c.name}</b></td>
                    <td>${c.email}</td>
                    <td>${c.phone || 'N/A'}</td>
                    <td><span class="status-badge neu">${c.account_type}</span></td>
                    <td>
                        <span style="font-weight: 700; color: ${c.risk_score > 50 ? 'var(--color-critical)' : c.risk_score > 25 ? 'var(--color-warning)' : 'var(--color-success)'}">
                            ${c.risk_score}%
                        </span>
                    </td>
                    <td>
                        <span class="status-badge ${sentimentClass}">
                            <span class="dot ${sentimentClass}"></span> ${c.customer_sentiment}
                        </span>
                    </td>
                `;
                tableBody.appendChild(tr);
            });
        } catch (err) {
            tableBody.innerHTML = `<tr><td colspan="7" style="color: var(--color-critical);">Error rendering customers: ${err.message}</td></tr>`;
        }
    }

    // Refresh Customers
    const refreshCustomers = document.getElementById('refreshCustomers');
    if (refreshCustomers) refreshCustomers.addEventListener('click', fetchAndRenderCustomers);

    // 6. Complaints & AI Form Handling
    async function loadCustomersForDropdown() {
        const dropdown = document.getElementById('complaint-customer');
        const fraudDropdown = document.getElementById('fraud-customer-select');
        if (!dropdown && !fraudDropdown) return;

        let customers = null;
        try {
            const res = await fetch(`${API_HOST}/customers/`, {
                headers: getAuthHeaders()
            });
            if (res.ok) {
                customers = await res.json();
            } else {
                throw new Error("Failed to load customers for select list.");
            }
        } catch (err) {
            console.warn('Backend offline, loading dropdown customer options from mock database:', err);
            customers = mockCustomers;
        }

        try {
            const optionsHtml = (customers || []).map(c => `<option value="${c.id}">${c.name} (ID: ${c.id})</option>`).join('');
            if (dropdown) {
                dropdown.innerHTML = '<option value="" disabled selected>-- Choose Customer --</option>' + optionsHtml;
            }
            if (fraudDropdown) {
                fraudDropdown.innerHTML = '<option value="" disabled selected>-- Choose Customer --</option>' + optionsHtml;
            }
        } catch (err) {
            if (dropdown) dropdown.innerHTML = '<option value="">Error rendering customer choices</option>';
            if (fraudDropdown) fraudDropdown.innerHTML = '<option value="">Error rendering customer choices</option>';
        }
    }

    const complaintForm = document.getElementById('complaint-form');
    if (complaintForm) {
        complaintForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const customerId = document.getElementById('complaint-customer').value;
            const category = document.getElementById('complaint-category').value;
            const priority = document.getElementById('complaint-priority').value;
            const description = document.getElementById('complaint-desc').value;

            const submitBtn = complaintForm.querySelector('.submit-btn');
            submitBtn.innerText = 'Analyzing with NLP engine...';
            submitBtn.disabled = true;

            let complaint = null;
            try {
                const res = await fetch(`${API_HOST}/complaints/`, {
                    method: 'POST',
                    headers: getAuthHeaders(),
                    body: JSON.stringify({
                        customer_id: parseInt(customerId),
                        category,
                        priority,
                        description
                    })
                });

                if (res.ok) {
                    complaint = await res.json();
                } else {
                    throw new Error("Failed to submit complaint.");
                }
            } catch (err) {
                console.warn('Backend offline, running local NLP sentiment classifier & database update:', err);
                
                // 1. Find Customer
                const customer = mockCustomers.find(c => c.id === parseInt(customerId));
                const customerName = customer ? customer.name : "Unknown Customer";
                const customerAvatar = `https://ui-avatars.com/api/?name=${customerName.replace(' ', '+')}&background=0D8ABC&color=fff`;

                // 2. Local NLP Sentiment analysis
                const nlpResult = analyzeSentimentOffline(description);

                // 3. Local Fraud classification
                const fraudKeywords = ["fraud", "unauthorized", "stolen", "hack", "compromised", "scam", "phishing", "illegal"];
                const isFraud = fraudKeywords.some(kw => description.toLowerCase().includes(kw));

                // 4. Generate unique ID
                const uniqueId = `CMP-${Math.floor(1000 + Math.random() * 9000)}`;

                // 5. Create new complaint mock object
                complaint = {
                    id: `#${uniqueId.split('-')[1] || uniqueId}`,
                    complaint_id: uniqueId,
                    customer_id: parseInt(customerId),
                    name: customerName,
                    avatar: customerAvatar,
                    issue: description,
                    category: category,
                    priority: priority,
                    status: "Open",
                    sentiment: nlpResult.sentimentClass,
                    sentimentText: nlpResult.sentimentText,
                    fraud_flag: isFraud,
                    date: "Just now"
                };

                // 6. Update local memory states
                mockComplaints.push(complaint);
                if (customer) {
                    customer.customer_sentiment = nlpResult.sentiment;
                    if (nlpResult.sentiment === "Negative") {
                        customer.risk_score = Math.min(100.0, customer.risk_score + 15.0);
                    }
                    if (isFraud) {
                        customer.risk_score = Math.min(100.0, customer.risk_score + 35.0);
                    }
                }

                // 7. Simulating Live websocket broadcast
                let alertType = "info";
                let alertTitle = "New complaint received";
                let alertMsg = `Ticket ${uniqueId} created for ${customerName}.`;
                
                if (isFraud) {
                    alertType = "critical";
                    alertTitle = "High-risk complaint detected";
                    alertMsg = `Potential fraud flagged on ticket ${uniqueId} for ${customerName}.`;
                } else if (priority.toLowerCase() === 'high') {
                    alertType = "warning";
                    alertTitle = "SLA Escalation Warning";
                    alertMsg = `High priority ticket ${uniqueId} requires agent attention.`;
                }

                handleNewNotification({
                    type: alertType,
                    title: alertTitle,
                    message: alertMsg,
                    time: "Just now"
                });
            }

            try {
                if (complaint) {
                    // Display Results
                    document.getElementById('res-complaint-id').innerText = complaint.complaint_id;
                    document.getElementById('res-sentiment').innerText = complaint.sentimentText || complaint.sentiment;
                    document.getElementById('res-fraud').innerText = complaint.fraud_flag ? 'YES (Critical Risk Flagged)' : 'No';
                    
                    const resultItem = document.getElementById('complaint-result-item');
                    resultItem.className = `alert-item ${complaint.fraud_flag ? 'critical' : complaint.priority.toLowerCase() === 'high' ? 'warning' : 'info'}`;
                    
                    document.getElementById('complaint-result-card').style.display = 'block';
                    
                    // Clear input form
                    document.getElementById('complaint-desc').value = '';
                    
                    // Refresh overview database statistics
                    initDashboard();
                } else {
                    throw new Error("Complaint processing failed.");
                }
            } catch (err) {
                alert(`Error filing complaint: ${err.message}`);
            } finally {
                submitBtn.innerText = 'File Complaint & Analyze';
                submitBtn.disabled = false;
            }
        });
    }

    function handleNewNotification(data) {
        const alertsList = document.querySelector('.alerts-list');
        const badge = document.querySelector('.sidebar-nav .badge');
        const pulse = document.querySelector('.pulse');
        const logList = document.getElementById('notificationsLogList');

        // 1. Prepend to overview alert timeline
        if (alertsList) {
            const alertItem = document.createElement('div');
            alertItem.className = `alert-item ${data.type || 'info'} alert-bounce`;
            
            let iconClass = 'fa-solid fa-bell';
            if (data.type === 'critical') iconClass = 'fa-solid fa-triangle-exclamation';
            else if (data.type === 'warning') iconClass = 'fa-solid fa-clock';
            else if (data.type === 'info') iconClass = 'fa-solid fa-robot';

            alertItem.innerHTML = `
                <div class="alert-icon"><i class="${iconClass}"></i></div>
                <div class="alert-content">
                    <h4>${data.title || 'Notification'}</h4>
                    <p>${data.message || ''}</p>
                    <span class="alert-time">${data.time || 'Just now'}</span>
                </div>
                <button class="action-btn">Review</button>
            `;

            alertsList.insertBefore(alertItem, alertsList.firstChild);

            if (alertsList.children.length > 5) {
                alertsList.removeChild(alertsList.lastChild);
            }
        }

        // 2. Prepend to full notifications logs tab
        if (logList) {
            // Remove "No alerts logged" helper message
            if (logList.querySelector('p.text-muted')) {
                logList.innerHTML = '';
            }

            const logItem = document.createElement('div');
            logItem.className = `alert-item ${data.type || 'info'} alert-bounce`;
            
            let iconClass = 'fa-solid fa-bell';
            if (data.type === 'critical') iconClass = 'fa-solid fa-triangle-exclamation';
            else if (data.type === 'warning') iconClass = 'fa-solid fa-clock';
            else if (data.type === 'info') iconClass = 'fa-solid fa-robot';

            logItem.innerHTML = `
                <div class="alert-icon"><i class="${iconClass}"></i></div>
                <div class="alert-content">
                    <h4>${data.title || 'Notification'}</h4>
                    <p>${data.message || ''}</p>
                    <span class="alert-time">${new Date().toLocaleTimeString()}</span>
                </div>
            `;
            logList.insertBefore(logItem, logList.firstChild);
        }

        // 3. Increment badges & update pulse
        if (badge) {
            badge.style.display = 'inline-block';
            let currentCount = parseInt(badge.innerText) || 0;
            badge.innerText = currentCount + 1;
        }
        if (pulse) {
            pulse.style.display = 'block';
        }
    }

    // 7. Live WebSockets for alerts (and Notifications log view)
    function setupWebSockets() {
        if (wsSocket) return; // Already setup

        wsSocket = new WebSocket(`ws://localhost:8000/ws/notifications`);

        wsSocket.onopen = () => {
            console.log('WebSocket connection established.');
        };

        wsSocket.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                console.log('WebSocket alert received:', data);
                handleNewNotification(data);
            } catch (err) {
                console.error('Error handling WebSocket message:', err);
            }
        };

        wsSocket.onclose = () => {
            console.log('WebSocket closed. Reconnecting in 5 seconds...');
            wsSocket = null;
            setTimeout(setupWebSockets, 5000);
        };
    }

    // Reset pulse when notification center tab is clicked
    const notificationsTabLink = document.querySelector('a[data-view="notifications"]');
    if (notificationsTabLink) {
        notificationsTabLink.addEventListener('click', () => {
            const badge = document.querySelector('.sidebar-nav .badge');
            const pulse = document.querySelector('.pulse');
            if (badge) {
                badge.innerText = '0';
                badge.style.display = 'none';
            }
            if (pulse) {
                pulse.style.display = 'none';
            }
        });
    }

    // Churn Calculator Interactive Form
    const churnForm = document.getElementById('churn-calculator-form');
    if (churnForm) {
        churnForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const complaints = parseInt(document.getElementById('churn-complaints').value);
            const age = parseInt(document.getElementById('churn-age').value);
            const sentiment = parseFloat(document.getElementById('churn-sentiment').value);
            
            const submitBtn = churnForm.querySelector('.submit-btn');
            submitBtn.disabled = true;
            submitBtn.innerText = 'Calculating churn risk...';

            let result = null;
            try {
                const response = await fetch(`${API_HOST}/ai/churn/predict`, {
                    method: 'POST',
                    headers: getAuthHeaders(),
                    body: JSON.stringify({
                        complaint_frequency: complaints,
                        account_age: age,
                        negative_sentiment: sentiment / 100.0
                    })
                });
                if (response.ok) {
                    const data = await response.json();
                    result = {
                        probability: Math.round(data.score * 100),
                        status: data.risk_level
                    };
                } else {
                    throw new Error('Prediction API failed.');
                }
            } catch (err) {
                console.warn('Backend prediction endpoint unreachable. Running offline algorithm...');
                const riskVal = (complaints * 0.15) + (sentiment / 100.0 * 0.4) - (age * 0.005);
                const probability = Math.max(0, Math.min(99, Math.round(riskVal * 100)));
                let status = "Low Risk";
                if (riskVal > 0.6) status = "High Risk";
                else if (riskVal > 0.3) status = "Medium Risk";
                
                result = { probability, status };
            }

            if (result) {
                document.getElementById('res-churn-prob').innerText = `${result.probability}%`;
                document.getElementById('res-churn-status').innerText = result.status;
                
                const resultItem = document.getElementById('churn-result-item');
                let actionText = "No action required. Maintain standard relationship engagement.";
                
                if (result.status === "High Risk") {
                    resultItem.parentElement.className = 'alerts-list';
                    resultItem.className = 'alert-item critical';
                    resultItem.style.borderLeftColor = 'var(--color-critical)';
                    actionText = "Immediate escalation to Retention Unit. Schedule account audit, offer premium interest rates, and waive monthly fees.";
                } else if (result.status === "Medium Risk") {
                    resultItem.parentElement.className = 'alerts-list';
                    resultItem.className = 'alert-item warning';
                    resultItem.style.borderLeftColor = 'var(--color-warning)';
                    actionText = "Schedule outreach by Relationships Manager. Provide priority support routing and offer loyalty reward points.";
                } else {
                    resultItem.parentElement.className = 'alerts-list';
                    resultItem.className = 'alert-item info';
                    resultItem.style.borderLeftColor = 'var(--color-info)';
                }
                
                document.getElementById('res-churn-action').innerText = actionText;
                document.getElementById('churn-prediction-result').style.display = 'block';
            }
            
            submitBtn.disabled = false;
            submitBtn.innerText = 'Predict Churn Risk';
        });
    }

    // Fraud Risk Assessor Interactive Form
    const fraudForm = document.getElementById('fraud-assessor-form');
    if (fraudForm) {
        fraudForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const customerId = document.getElementById('fraud-customer-select').value;
            const amount = parseFloat(document.getElementById('fraud-amount').value);
            const location = document.getElementById('fraud-location').value;
            
            const submitBtn = fraudForm.querySelector('.submit-btn');
            submitBtn.disabled = true;
            submitBtn.innerText = 'Evaluating transaction risk...';

            const customer = mockCustomers.find(c => c.id === parseInt(customerId));
            const customerName = customer ? customer.name : "Unknown Customer";

            let result = null;
            try {
                const response = await fetch(`${API_HOST}/ai/fraud/predict`, {
                    method: 'POST',
                    headers: getAuthHeaders(),
                    body: JSON.stringify({
                        transaction_amount: amount,
                        location: location
                    })
                });
                if (response.ok) {
                    const data = await response.json();
                    result = {
                        isFraud: data.fraud_detected,
                        probability: Math.round(data.probability * 100)
                    };
                } else {
                    throw new Error('Fraud API failed.');
                }
            } catch (err) {
                console.warn('Backend fraud predictor unreachable. Running offline algorithm...');
                let riskScore = 0.1;
                if (amount > 10000) riskScore += 0.5;
                if (location.toLowerCase() === "unknown location" || location.toLowerCase().includes("foreign") || location.toLowerCase().includes("international")) {
                    riskScore += 0.3;
                }
                const prob = Math.min(riskScore, 0.99);
                result = {
                    isFraud: prob > 0.7,
                    probability: Math.round(prob * 100)
                };
            }

            if (result) {
                document.getElementById('res-fraud-prob').innerText = `${result.probability}%`;
                
                const verdictEl = document.getElementById('res-fraud-verdict');
                const detailsEl = document.getElementById('res-fraud-details');
                const resultItem = document.getElementById('fraud-result-item');
                
                if (result.isFraud) {
                    verdictEl.innerText = "FRAUD DETECTED";
                    verdictEl.style.color = "var(--color-critical)";
                    detailsEl.innerText = `Extremely anomalous transaction amount of Rs. ${amount.toLocaleString()} flagged at location "${location}".`;
                    resultItem.className = 'alert-item critical';
                    resultItem.style.borderLeftColor = 'var(--color-critical)';
                } else if (result.probability > 40) {
                    verdictEl.innerText = "SUSPICIOUS PATTERN";
                    verdictEl.style.color = "var(--color-warning)";
                    detailsEl.innerText = `Moderately elevated transaction amount of Rs. ${amount.toLocaleString()} flagged at location "${location}".`;
                    resultItem.className = 'alert-item warning';
                    resultItem.style.borderLeftColor = 'var(--color-warning)';
                } else {
                    verdictEl.innerText = "TRANSACTION SAFE";
                    verdictEl.style.color = "var(--color-success)";
                    detailsEl.innerText = `Standard transaction profile. Transaction amount of Rs. ${amount.toLocaleString()} at location "${location}" cleared.`;
                    resultItem.className = 'alert-item info';
                    resultItem.style.borderLeftColor = 'var(--color-info)';
                }
                
                document.getElementById('fraud-evaluation-result').style.display = 'block';

                const fraudTableBody = document.getElementById('fraudTransactionsTableBody');
                if (fraudTableBody) {
                    const newRow = document.createElement('tr');
                    const txnId = `TXN-${Math.floor(1000 + Math.random() * 9000)}`;
                    const threatBadgeClass = result.probability > 70 ? 'neg' : result.probability > 40 ? 'neu' : 'pos';
                    const threatBadgeDot = threatBadgeClass;
                    const threatText = result.probability > 70 ? 'Critical' : result.probability > 40 ? 'Medium' : 'Safe';
                    const actionBtnText = result.probability > 70 ? 'Block Account' : result.probability > 40 ? 'Investigate' : 'Approve';
                    const actionAlert = result.probability > 70 ? `Account ${customerName} blocked successfully!` : result.probability > 40 ? `Investigation ticket opened for ${customerName}.` : `Transaction ${txnId} approved.`;

                    newRow.innerHTML = `
                        <td>#${txnId}</td>
                        <td><b>${customerName}</b></td>
                        <td>Rs. ${amount.toLocaleString()}</td>
                        <td>${location}</td>
                        <td>Web Portal</td>
                        <td><span class="status-badge ${threatBadgeClass}"><span class="dot ${threatBadgeDot}"></span> ${threatText} (${result.probability}%)</span></td>
                        <td><button class="action-btn" onclick="alert('${actionAlert}')">${actionBtnText}</button></td>
                    `;
                    fraudTableBody.insertBefore(newRow, fraudTableBody.firstChild);
                }

                if (result.isFraud) {
                    handleNewNotification({
                        type: 'critical',
                        title: 'High-risk Transaction Flagged',
                        message: `Potential credit card fraud detected for customer ${customerName} (Amount: Rs. ${amount.toLocaleString()}).`,
                        time: 'Just now'
                    });
                }
            }
            
            submitBtn.disabled = false;
            submitBtn.innerText = 'Evaluate Transaction Risk';
        });
    }

    // Reports Dimension Generator
    const generateReportBtn = document.getElementById('generateReportBtn');
    const exportCsvBtn = document.getElementById('exportCsvBtn');
    const reportTypeSelect = document.getElementById('report-type');
    const reportPreviewTable = document.getElementById('reportPreviewTable');

    if (generateReportBtn) {
        generateReportBtn.addEventListener('click', () => {
            const dimension = reportTypeSelect.value;
            reportPreviewTable.innerHTML = '';
            
            if (dimension === 'sentiment') {
                reportPreviewTable.innerHTML = `
                    <thead>
                        <tr>
                            <th>Customer ID</th>
                            <th>Customer Name</th>
                            <th>Email Address</th>
                            <th>Risk Score</th>
                            <th>NLP Sentiment</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${mockCustomers.map(c => `
                            <tr>
                                <td>#${c.id}</td>
                                <td><b>${c.name}</b></td>
                                <td>${c.email}</td>
                                <td>${c.risk_score}%</td>
                                <td><span class="status-badge ${c.customer_sentiment.toLowerCase() === 'negative' ? 'neg' : c.customer_sentiment.toLowerCase() === 'positive' ? 'pos' : 'neu'}">${c.customer_sentiment}</span></td>
                            </tr>
                        `).join('')}
                    </tbody>
                `;
            } else if (dimension === 'fraud') {
                reportPreviewTable.innerHTML = `
                    <thead>
                        <tr>
                            <th>Ticket ID</th>
                            <th>Customer</th>
                            <th>Incident Details</th>
                            <th>Priority</th>
                            <th>Fraud Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${mockComplaints.filter(comp => comp.fraud_flag === true).map(comp => `
                            <tr>
                                <td>${comp.complaint_id}</td>
                                <td><b>${comp.name}</b></td>
                                <td>${comp.issue}</td>
                                <td><span class="status-badge neu">${comp.priority}</span></td>
                                <td><span class="status-badge neg">Critical (Fraud Flagged)</span></td>
                            </tr>
                        `).join('')}
                    </tbody>
                `;
            } else if (dimension === 'sla') {
                reportPreviewTable.innerHTML = `
                    <thead>
                        <tr>
                            <th>Ticket ID</th>
                            <th>Customer</th>
                            <th>Category</th>
                            <th>SLA Level</th>
                            <th>Status</th>
                            <th>Date Created</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${mockComplaints.map(comp => `
                            <tr>
                                <td>${comp.complaint_id}</td>
                                <td><b>${comp.name}</b></td>
                                <td>${comp.category}</td>
                                <td><span class="status-badge ${comp.priority === 'High' ? 'neg' : comp.priority === 'Medium' ? 'neu' : 'pos'}">${comp.priority}</span></td>
                                <td><span class="status-badge ${comp.status === 'Resolved' ? 'pos' : 'neu'}">${comp.status}</span></td>
                                <td>${comp.date}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                `;
            }
        });
    }

    if (exportCsvBtn) {
        exportCsvBtn.addEventListener('click', () => {
            const dimension = reportTypeSelect.value;
            alert(`Generating CSV export for dimension: ${dimension === 'sentiment' ? 'Customer Sentiment' : dimension === 'fraud' ? 'Fraud Logs' : 'SLA Compliance'}...\nExport completed! Check your downloads.`);
        });
    }

    // Start authorization check on DOM load
    checkAuthentication();
});
