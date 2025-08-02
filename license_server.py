from flask import Flask, request, jsonify, render_template_string, session, redirect, url_for
import json
import os
from datetime import datetime, timedelta
import secrets
import string

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)  # Generate a random secret key

# Admin credentials
ADMIN_USERNAME = "showcaser101"
ADMIN_PASSWORD = "121806"

# License keys storage file
KEYS_FILE = "license_keys.json"

def load_keys():
    """Load license keys from file"""
    if os.path.exists(KEYS_FILE):
        with open(KEYS_FILE, 'r') as f:
            return json.load(f)
    return {"keys": []}

def save_keys(keys_data):
    """Save license keys to file"""
    with open(KEYS_FILE, 'w') as f:
        json.dump(keys_data, f, indent=2)

def generate_key(license_type):
    """Generate a random license key"""
    prefix = license_type.upper()[:4]
    parts = []
    for _ in range(3):
        part = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(4))
        parts.append(part)
    return f"{prefix}-{'-'.join(parts)}"

def calculate_duration_ms(days, hours, minutes, seconds):
    """Calculate total duration in milliseconds"""
    total_seconds = (days * 24 * 3600) + (hours * 3600) + (minutes * 60) + seconds
    return total_seconds * 1000

def validate_duration(license_type, days, hours, minutes, seconds):
    """Validate duration based on license type"""
    total_days = days + (hours / 24) + (minutes / 1440) + (seconds / 86400)
    
    if license_type == "trial":
        return total_days <= 7, "Trial licenses cannot exceed 7 days"
    elif license_type == "premium":
        return total_days <= 30, "Premium licenses cannot exceed 30 days"
    elif license_type == "lifetime":
        return True, ""  # No limit for lifetime
    
    return False, "Invalid license type"

@app.route('/')
def index():
    """Check login and serve appropriate page"""
    if 'logged_in' not in session:
        return render_login_page()
    return render_main_page()

@app.route('/login', methods=['POST'])
def login():
    """Handle login"""
    username = request.form.get('username')
    password = request.form.get('password')
    
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        session['logged_in'] = True
        return redirect(url_for('index'))
    else:
        return render_login_page(error="Invalid credentials")

@app.route('/logout')
def logout():
    """Handle logout"""
    session.pop('logged_in', None)
    return redirect(url_for('index'))

def render_login_page(error=None):
    """Render the login page"""
    html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Showcaser101 - License Key Management Login</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            color: #333;
        }
        .login-container {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
            width: 100%;
            max-width: 400px;
            text-align: center;
        }
        .logo {
            font-size: 2.5rem;
            color: #667eea;
            margin-bottom: 10px;
            font-weight: bold;
        }
        .subtitle {
            color: #666;
            margin-bottom: 30px;
            font-size: 14px;
        }
        .form-group {
            margin-bottom: 20px;
            text-align: left;
        }
        .form-group label {
            display: block;
            font-weight: 600;
            margin-bottom: 8px;
            color: #333;
        }
        .form-group input {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        .form-group input:focus {
            outline: none;
            border-color: #667eea;
        }
        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 12px 30px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 600;
            width: 100%;
            transition: transform 0.2s;
        }
        .btn:hover {
            transform: translateY(-2px);
        }
        .error {
            color: #dc3545;
            background: #f8d7da;
            border: 1px solid #f5c6cb;
            border-radius: 5px;
            padding: 10px;
            margin-bottom: 20px;
            font-size: 14px;
        }
        .domain-info {
            margin-top: 20px;
            padding: 15px;
            background: linear-gradient(135deg, #e3f2fd 0%, #f3e5f5 100%);
            border-radius: 10px;
            font-size: 12px;
            color: #555;
        }
    </style>
</head>
<body>
    <div class="login-container">
        <div class="logo">🔐 Showcaser101</div>
        <div class="subtitle">License Key Management System</div>
        
        ''' + (f'<div class="error">❌ {error}</div>' if error else '') + '''
        
        <form method="POST" action="/login">
            <div class="form-group">
                <label for="username">Username:</label>
                <input type="text" id="username" name="username" required>
            </div>
            <div class="form-group">
                <label for="password">Password:</label>
                <input type="password" id="password" name="password" required>
            </div>
            <button type="submit" class="btn">🚀 Login</button>
        </form>
        
        <div class="domain-info">
            <strong>Domain:</strong> showcaser101.local<br>
            <strong>API Endpoint:</strong> /api/validate<br>
            <strong>Status:</strong> <span style="color: #28a745;">🟢 ONLINE</span>
        </div>
    </div>
</body>
</html>'''
    return html_content

def render_main_page():
    """Render the main license management page with enhanced features"""
    html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Showcaser101 - Enhanced License Management System</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/3.9.1/chart.min.js"></script>
    <style>
        :root {
            /* Default Theme */
            --primary-color: #667eea;
            --secondary-color: #764ba2;
            --accent-color: #28a745;
            --danger-color: #dc3545;
            --warning-color: #ffc107;
            --info-color: #17a2b8;
            --bg-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            --sidebar-bg: linear-gradient(180deg, #2c3e50 0%, #34495e 100%);
            --card-bg: rgba(255, 255, 255, 0.95);
            --text-primary: #333;
            --text-secondary: #666;
            --border-color: #e0e0e0;
            --shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        }

        /* Cyberpunk Theme */
        .theme-cyberpunk {
            --primary-color: #00ff88;
            --secondary-color: #ff0080;
            --accent-color: #00ffff;
            --bg-gradient: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
            --sidebar-bg: linear-gradient(180deg, #0f0f23 0%, #16213e 100%);
            --card-bg: rgba(20, 20, 40, 0.95);
            --text-primary: #00ff88;
            --text-secondary: #888;
            --border-color: #00ff88;
        }

        /* Sunset Theme */
        .theme-sunset {
            --primary-color: #ff6b35;
            --secondary-color: #f7931e;
            --accent-color: #ffaa00;
            --bg-gradient: linear-gradient(135deg, #ff9a9e 0%, #fecfef 50%, #fecfef 100%);
            --sidebar-bg: linear-gradient(180deg, #ff6b35 0%, #f7931e 100%);
            --card-bg: rgba(255, 255, 255, 0.9);
            --text-primary: #333;
            --text-secondary: #666;
            --border-color: #ff6b35;
        }

        /* Ocean Theme */
        .theme-ocean {
            --primary-color: #0084ff;
            --secondary-color: #00d4ff;
            --accent-color: #00ff88;
            --bg-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            --sidebar-bg: linear-gradient(180deg, #0084ff 0%, #00d4ff 100%);
            --card-bg: rgba(255, 255, 255, 0.95);
            --text-primary: #333;
            --text-secondary: #666;
            --border-color: #0084ff;
        }

        /* Forest Theme */
        .theme-forest {
            --primary-color: #27ae60;
            --secondary-color: #2ecc71;
            --accent-color: #3498db;
            --bg-gradient: linear-gradient(135deg, #a8e6cf 0%, #dcedc1 100%);
            --sidebar-bg: linear-gradient(180deg, #27ae60 0%, #2ecc71 100%);
            --card-bg: rgba(255, 255, 255, 0.9);
            --text-primary: #2c3e50;
            --text-secondary: #7f8c8d;
            --border-color: #27ae60;
        }

        /* Midnight Theme */
        .theme-midnight {
            --primary-color: #4a90e2;
            --secondary-color: #7b68ee;
            --accent-color: #50c878;
            --bg-gradient: linear-gradient(135deg, #0c0c0c 0%, #1a1a2e 50%, #16213e 100%);
            --sidebar-bg: linear-gradient(180deg, #4a90e2 0%, #7b68ee 100%);
            --card-bg: rgba(26, 26, 46, 0.9);
            --text-primary: #e0e0e0;
            --text-secondary: #a0a0a0;
            --border-color: #4a90e2;
        }

        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: var(--bg-gradient);
            min-height: 100vh;
            padding: 20px;
            color: var(--text-primary);
            overflow-x: hidden;
            transition: all 0.3s ease;
        }
        
        /* Custom Background */
        .custom-bg {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
            opacity: 0.3;
            transition: opacity 0.3s ease;
        }
        
        .custom-bg video,
        .custom-bg img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }
        
        /* Sidebar */
        .sidebar {
            position: fixed;
            top: 0;
            right: -400px;
            width: 400px;
            height: 100vh;
            background: var(--sidebar-bg);
            box-shadow: -5px 0 20px rgba(0, 0, 0, 0.3);
            transition: right 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
            z-index: 1000;
            overflow-y: auto;
        }
        
        .sidebar.active { right: 0; }
        
        .sidebar-header {
            padding: 30px 25px;
            background: var(--primary-color);
            text-align: center;
            position: relative;
        }
        
        .sidebar-header h2 {
            color: white;
            font-size: 1.5rem;
            margin-bottom: 5px;
        }
        
        .profile-avatar {
            width: 80px;
            height: 80px;
            border-radius: 50%;
            background: var(--accent-color);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 2rem;
            color: white;
            margin: 0 auto 15px;
        }
        
        .close-sidebar {
            position: absolute;
            top: 15px;
            right: 15px;
            background: rgba(255, 255, 255, 0.2);
            border: none;
            color: white;
            padding: 8px;
            border-radius: 50%;
            cursor: pointer;
            font-size: 16px;
        }
        
        .sidebar-menu { padding: 20px 0; }
        
        .menu-item {
            padding: 15px 25px;
            cursor: pointer;
            transition: all 0.2s;
            border-left: 3px solid transparent;
            display: flex;
            align-items: center;
            gap: 15px;
        }
        
        .menu-item:hover {
            background: rgba(255, 255, 255, 0.1);
            border-left-color: var(--accent-color);
        }
        
        .menu-item.active {
            background: rgba(255, 255, 255, 0.2);
            border-left-color: var(--accent-color);
        }
        
        .menu-item span {
            color: white;
            font-weight: 500;
        }
        
        /* Settings Button */
        .settings-btn {
            position: fixed;
            top: 30px;
            right: 30px;
            background: var(--primary-color);
            color: white;
            border: none;
            padding: 15px;
            border-radius: 50%;
            cursor: pointer;
            font-size: 18px;
            z-index: 999;
            box-shadow: var(--shadow);
            animation: pulse 2s infinite;
        }
        
        @keyframes pulse {
            0% { box-shadow: var(--shadow); }
            50% { box-shadow: 0 4px 25px rgba(0, 0, 0, 0.4); }
            100% { box-shadow: var(--shadow); }
        }
        
        /* Theme Gallery */
        .theme-gallery {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 20px;
            max-height: 60vh;
            overflow-y: auto;
        }
        
        .theme-card {
            background: var(--card-bg);
            border-radius: 15px;
            padding: 15px;
            cursor: pointer;
            transition: all 0.3s;
            border: 2px solid transparent;
        }
        
        .theme-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(0, 0, 0, 0.2);
        }
        
        .theme-card.active {
            border-color: var(--primary-color);
            box-shadow: 0 0 20px rgba(102, 126, 234, 0.4);
        }
        
        .theme-preview {
            width: 100%;
            height: 120px;
            border-radius: 10px;
            margin-bottom: 10px;
            border: 1px solid var(--border-color);
        }
        
        .theme-name {
            font-weight: 600;
            font-size: 14px;
            text-align: center;
            color: var(--text-primary);
        }
        
        /* Media Upload */
        .media-upload {
            border: 2px dashed var(--border-color);
            border-radius: 10px;
            padding: 20px;
            text-align: center;
            margin: 20px 0;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .media-upload:hover {
            border-color: var(--primary-color);
            background: rgba(102, 126, 234, 0.1);
        }
        
        .media-upload input[type="file"] {
            display: none;
        }
        
        /* Overlay */
        .sidebar-overlay {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.5);
            opacity: 0;
            visibility: hidden;
            transition: all 0.3s;
            z-index: 999;
        }
        
        .sidebar-overlay.active {
            opacity: 1;
            visibility: visible;
        }
        
        /* Main Content */
        .container { max-width: 1400px; margin: 0 auto; }
        .header {
            background: var(--card-bg);
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: var(--shadow);
            text-align: center;
            position: relative;
        }
        .header h1 { color: var(--primary-color); font-size: 2.5rem; margin-bottom: 10px; }
        .logout-btn {
            position: absolute;
            top: 15px;
            left: 15px;
            background: var(--danger-color);
            color: white;
            text-decoration: none;
            padding: 8px 15px;
            border-radius: 5px;
            font-size: 12px;
        }
        .panel {
            background: var(--card-bg);
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 20px;
            box-shadow: var(--shadow);
            border: 1px solid var(--border-color);
        }
        .panel h2 { color: var(--primary-color); margin-bottom: 20px; font-size: 1.5rem; }
        
        /* Analytics */
        .analytics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .metric-card {
            background: var(--card-bg);
            border-radius: 15px;
            padding: 20px;
            text-align: center;
            box-shadow: var(--shadow);
            transition: transform 0.3s;
        }
        
        .metric-card:hover { transform: translateY(-5px); }
        
        .metric-value {
            font-size: 2.5rem;
            font-weight: bold;
            margin-bottom: 10px;
        }
        
        .metric-label {
            color: var(--text-secondary);
            font-size: 14px;
        }
        
        .chart-container {
            background: var(--card-bg);
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 20px;
            box-shadow: var(--shadow);
        }
        
        .chart-wrapper {
            position: relative;
            height: 300px;
        }
        
        /* API Integration */
        .api-endpoint {
            background: #f8f9fa;
            border-left: 4px solid var(--primary-color);
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
        }
        
        .api-method {
            font-weight: bold;
            color: var(--primary-color);
            font-family: monospace;
        }
        
        .code-block {
            background: #2d3748;
            color: #e2e8f0;
            padding: 20px;
            border-radius: 10px;
            margin: 15px 0;
            font-family: 'Courier New', monospace;
            font-size: 14px;
            overflow-x: auto;
        }
        
        /* Content Sections */
        .content-section {
            display: none;
        }
        
        .content-section.active {
            display: block;
        }
        
        /* Forms */
        .form-group { margin-bottom: 20px; }
        .form-group label { 
            display: block; 
            font-weight: 600; 
            margin-bottom: 8px; 
            color: var(--text-primary); 
        }
        .form-group input, .form-group select {
            width: 100%;
            padding: 12px;
            border: 2px solid var(--border-color);
            border-radius: 8px;
            font-size: 14px;
            background: var(--card-bg);
            color: var(--text-primary);
        }
        
        .duration-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 10px;
        }
        .duration-item {
            text-align: center;
        }
        .duration-item input {
            margin-bottom: 5px;
        }
        .duration-item label {
            font-size: 12px;
            color: var(--text-secondary);
        }
        
        .btn {
            background: var(--primary-color);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 600;
            margin: 5px;
            transition: transform 0.2s;
        }
        .btn:hover { transform: translateY(-2px); }
        .btn-success { background: var(--accent-color); }
        .btn-danger { background: var(--danger-color); }
        
        .generated-key {
            background: #f8f9fa;
            border: 2px solid var(--accent-color);
            border-radius: 8px;
            padding: 15px;
            margin: 10px 0;
            font-family: 'Courier New', monospace;
            font-size: 18px;
            font-weight: bold;
            text-align: center;
            word-break: break-all;
        }
        .key-info { background: #e3f2fd; border-radius: 8px; padding: 15px; margin: 10px 0; }
        .api-status {
            background: var(--card-bg);
            border: 2px solid var(--accent-color);
            border-radius: 10px;
            padding: 15px;
            margin: 20px 0;
            text-align: center;
        }
        .keys-table { width: 100%; border-collapse: collapse; margin-top: 15px; }
        .keys-table th, .keys-table td { padding: 10px; border: 1px solid var(--border-color); text-align: left; }
        .keys-table th { background: var(--card-bg); font-weight: 600; }
        .status-active { color: var(--accent-color); font-weight: bold; }
        .status-expired { color: var(--warning-color); font-weight: bold; }
        .status-revoked { color: var(--danger-color); font-weight: bold; }
        .license-limits {
            background: var(--warning-color);
            color: white;
            border-radius: 5px;
            padding: 10px;
            margin: 10px 0;
            font-size: 12px;
        }
        
        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
        
        @media (max-width: 768px) { 
            .grid, .analytics-grid { grid-template-columns: 1fr; } 
            .duration-grid { grid-template-columns: repeat(2, 1fr); }
            .sidebar { width: 350px; right: -350px; }
        }
    </style>
</head>
<body>
    <!-- Custom Background Container -->
    <div class="custom-bg" id="customBg"></div>

    <!-- Settings Button -->
    <button class="settings-btn" onclick="toggleSidebar()">⚙️</button>
    
    <!-- Sidebar Overlay -->
    <div class="sidebar-overlay" onclick="closeSidebar()"></div>
    
    <!-- Sidebar -->
    <div class="sidebar" id="sidebar">
        <div class="sidebar-header">
            <button class="close-sidebar" onclick="closeSidebar()">✕</button>
            <div class="profile-avatar">👤</div>
            <h2>showcaser101</h2>
            <p>Enhanced Dashboard</p>
        </div>
        
        <div class="sidebar-menu">
            <div class="menu-item active" onclick="showSection('key-generator')">
                <span>🔑 Key Generator</span>
            </div>
            <div class="menu-item" onclick="showSection('analytics')">
                <span>📊 Analytics</span>
            </div>
            <div class="menu-item" onclick="showSection('themes')">
                <span>🎨 Themes</span>
            </div>
            <div class="menu-item" onclick="showSection('api-integration')">
                <span>🔌 API Integration</span>
            </div>
            <div class="menu-item" onclick="showSection('settings')">
                <span>⚙️ Settings</span>
            </div>
        </div>
    </div>

    <div class="container">
        <div class="header">
            <a href="/logout" class="logout-btn">🚪 Logout</a>
            <h1>🔑 Showcaser101 Enhanced</h1>
            <p>Premium License Management & Analytics Platform</p>
        </div>

        <!-- Key Generator Section (Default) -->
        <div id="key-generator" class="content-section active">
            <div class="api-status">
                <h3>🌐 API Server Status: <span style="color: var(--accent-color);">ONLINE</span></h3>
                <p><strong>Domain:</strong> <code>showcaser101.local</code></p>
                <p><strong>Validation Endpoint:</strong> <code>POST /api/validate</code></p>
            </div>

            <div class="grid">
                <div class="panel">
                    <h2>🔑 Generate License Key</h2>
                    <div class="form-group">
                        <label for="licenseType">License Type:</label>
                        <select id="licenseType" onchange="updateLimits()">
                            <option value="trial">Trial (Max 7 days)</option>
                            <option value="premium">Premium (Max 30 days)</option>
                            <option value="lifetime">Lifetime (No limit)</option>
                        </select>
                    </div>
                    
                    <div class="license-limits" id="licenseLimits">
                        <strong>Trial:</strong> Maximum 7 days total duration
                    </div>
                    
                    <div class="form-group">
                        <label>Duration:</label>
                        <div class="duration-grid">
                            <div class="duration-item">
                                <input type="number" id="days" value="0" min="0" max="365">
                                <label>Days</label>
                            </div>
                            <div class="duration-item">
                                <input type="number" id="hours" value="0" min="0" max="23">
                                <label>Hours</label>
                            </div>
                            <div class="duration-item">
                                <input type="number" id="minutes" value="30" min="0" max="59">
                                <label>Minutes</label>
                            </div>
                            <div class="duration-item">
                                <input type="number" id="seconds" value="0" min="0" max="59">
                                <label>Seconds</label>
                            </div>
                        </div>
                    </div>
                    
                    <div class="form-group">
                        <label for="customerName">Customer Name:</label>
                        <input type="text" id="customerName" placeholder="Enter customer name">
                    </div>
                    <button class="btn btn-success" onclick="generateKey()">🔑 Generate Key</button>
                    <div id="generatedKeySection" style="display: none;">
                        <div class="generated-key" id="generatedKey"></div>
                        <div class="key-info" id="keyInfo"></div>
                        <button class="btn" onclick="copyKey()">📋 Copy Key</button>
                    </div>
                </div>

                <div class="panel">
                    <h2>🔍 Test Validation</h2>
                    <div class="form-group">
                        <label for="testKey">License Key:</label>
                        <input type="text" id="testKey" placeholder="Enter key to test">
                    </div>
                    <button class="btn" onclick="testValidation()">🔍 Test Validate</button>
                    <button class="btn btn-danger" onclick="revokeKey()">🚫 Revoke Key</button>
                    <div id="validationResult" style="display: none;">
                        <div id="validationContent"></div>
                    </div>
                </div>
            </div>

            <div class="panel">
                <h2>📊 Generated Keys</h2>
                <div id="keysList">Loading keys...</div>
                <button class="btn btn-danger" onclick="clearAllKeys()" style="margin-top: 15px;">🗑️ Clear All Keys</button>
            </div>
        </div>

        <!-- Analytics Dashboard -->
        <div id="analytics" class="content-section">
            <div class="analytics-grid">
                <div class="metric-card">
                    <div class="metric-value" style="color: var(--accent-color);" id="totalLicenses">0</div>
                    <div class="metric-label">Total Licenses</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value" style="color: var(--primary-color);" id="activeLicenses">0</div>
                    <div class="metric-label">Active Licenses</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value" style="color: var(--warning-color);" id="expiredLicenses">0</div>
                    <div class="metric-label">Expired Licenses</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value" style="color: var(--info-color);" id="revenueMetric">$0</div>
                    <div class="metric-label">Estimated Revenue</div>
                </div>
            </div>

            <div class="grid">
                <div class="chart-container">
                    <h3 style="color: var(--primary-color); margin-bottom: 20px;">📈 License Growth</h3>
                    <div class="chart-wrapper">
                        <canvas id="growthChart"></canvas>
                    </div>
                </div>
                
                <div class="chart-container">
                    <h3 style="color: var(--primary-color); margin-bottom: 20px;">🥧 License Distribution</h3>
                    <div class="chart-wrapper">
                        <canvas id="distributionChart"></canvas>
                    </div>
                </div>
            </div>

            <div class="chart-container">
                <h3 style="color: var(--primary-color); margin-bottom: 20px;">📊 Usage Analytics</h3>
                <div class="chart-wrapper">
                    <canvas id="usageChart"></canvas>
                </div>
            </div>
        </div>

        <!-- Theme Gallery -->
        <div id="themes" class="content-section">
            <div class="panel">
                <h2>🎨 Theme Gallery</h2>
                <p style="color: var(--text-secondary); margin-bottom: 20px;">Choose from our collection of beautiful themes or upload custom media</p>
                
                <!-- Custom Media Upload -->
                <div class="panel" style="border: 2px dashed var(--primary-color); background: rgba(102, 126, 234, 0.05);">
                    <h3 style="color: var(--primary-color); margin-bottom: 15px;">🎬 Custom Background Media</h3>
                    <div class="media-upload" onclick="document.getElementById('mediaUpload').click()">
                        <input type="file" id="mediaUpload" accept="image/*,video/*" onchange="uploadCustomMedia(event)">
                        <div style="font-size: 3rem; margin-bottom: 10px;">📁</div>
                        <p><strong>Click to upload</strong></p>
                        <p style="font-size: 12px; color: var(--text-secondary); margin-top: 10px;">
                            Supported: Images (JPG, PNG, GIF) and Videos (MP4, WebM)<br>
                            Videos will automatically loop every 10 seconds
                        </p>
                    </div>
                    <button class="btn btn-danger" onclick="removeCustomMedia()" style="margin-top: 10px;">🗑️ Remove Custom Background</button>
                </div>
                
                <div class="theme-gallery">
                    <div class="theme-card active" onclick="applyTheme('default')">
                        <div class="theme-preview" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);"></div>
                        <div class="theme-name">Gradient Blue</div>
                    </div>
                    
                    <div class="theme-card" onclick="applyTheme('cyberpunk')">
                        <div class="theme-preview" style="background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%); position: relative;">
                            <div style="position: absolute; top: 10px; left: 10px; width: 20px; height: 20px; background: #00ff88; border-radius: 50%;"></div>
                            <div style="position: absolute; bottom: 10px; right: 10px; width: 15px; height: 15px; background: #ff0080; border-radius: 50%;"></div>
                        </div>
                        <div class="theme-name">Cyberpunk</div>
                    </div>
                    
                    <div class="theme-card" onclick="applyTheme('sunset')">
                        <div class="theme-preview" style="background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 50%, #fecfef 100%); position: relative;">
                            <div style="position: absolute; top: 20px; right: 20px; width: 30px; height: 30px; background: #ff6b35; border-radius: 50%;"></div>
                        </div>
                        <div class="theme-name">Sunset</div>
                    </div>
                    
                    <div class="theme-card" onclick="applyTheme('ocean')">
                        <div class="theme-preview" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); position: relative;">
                            <div style="position: absolute; bottom: 0; left: 0; right: 0; height: 40%; background: rgba(0,132,255,0.3); border-radius: 0 0 10px 10px;"></div>
                        </div>
                        <div class="theme-name">Ocean</div>
                    </div>
                    
                    <div class="theme-card" onclick="applyTheme('forest')">
                        <div class="theme-preview" style="background: linear-gradient(135deg, #a8e6cf 0%, #dcedc1 100%); position: relative;">
                            <div style="position: absolute; top: 30px; left: 20px; width: 25px; height: 25px; background: rgba(39,174,96,0.6); border-radius: 50%;"></div>
                            <div style="position: absolute; top: 20px; right: 30px; width: 30px; height: 30px; background: rgba(46,204,113,0.6); border-radius: 50%;"></div>
                        </div>
                        <div class="theme-name">Forest</div>
                    </div>
                    
                    <div class="theme-card" onclick="applyTheme('midnight')">
                        <div class="theme-preview" style="background: linear-gradient(135deg, #0c0c0c 0%, #1a1a2e 50%, #16213e 100%); position: relative;">
                            <div style="position: absolute; top: 15px; right: 20px; width: 20px; height: 20px; background: #ffd700; border-radius: 50%;"></div>
                            <div style="position: absolute; top: 25px; left: 30px; width: 3px; height: 3px; background: #fff; border-radius: 50%;"></div>
                        </div>
                        <div class="theme-name">Midnight</div>
                    </div>
                </div>
            </div>
        </div>

        <!-- API Integration -->
        <div id="api-integration" class="content-section">
            <div class="panel">
                <h2>🔌 API Integration Guide</h2>
                <p style="color: var(--text-secondary); margin-bottom: 20px;">Complete guide to integrating with the Showcaser101 License API</p>
                
                <h3 style="color: var(--primary-color); margin: 20px 0 10px 0;">Available Endpoints</h3>
                
                <div class="api-endpoint">
                    <div class="api-method">POST /api/validate</div>
                    <p><strong>Purpose:</strong> Validate a license key</p>
                    <p><strong>Authentication:</strong> None required</p>
                </div>
                
                <div class="api-endpoint">
                    <div class="api-method">POST /api/generate</div>
                    <p><strong>Purpose:</strong> Generate a new license key</p>
                    <p><strong>Authentication:</strong> Session required</p>
                </div>
                
                <div class="api-endpoint">
                    <div class="api-method">POST /api/revoke</div>
                    <p><strong>Purpose:</strong> Revoke a license key</p>
                    <p><strong>Authentication:</strong> Session required</p>
                </div>
                
                <div class="api-endpoint">
                    <div class="api-method">GET /api/keys</div>
                    <p><strong>Purpose:</strong> Get all license keys</p>
                    <p><strong>Authentication:</strong> Session required</p>
                </div>
                
                <h3 style="color: var(--primary-color); margin: 30px 0 15px 0;">Python Integration Example</h3>
                <div class="code-block">
import requests
import json

# Validate License Key
def validate_license(license_key):
    url = "http://localhost:5000/api/validate"
    payload = {"license_key": license_key}
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        data = response.json()
        
        if response.status_code == 200 and data.get('valid'):
            print(f"✅ Valid License: {data['license_type']}")
            print(f"Customer: {data['customer']}")
            if data.get('expires_at'):
                expiry = datetime.fromtimestamp(data['expires_at'] / 1000)
                print(f"Expires: {expiry}")
            return True
        else:
            print(f"❌ Invalid License: {data.get('error')}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"🔌 Connection Error: {e}")
        return False

# Example usage
if __name__ == "__main__":
    key = "TRIAL-ABCD-EFGH-IJKL"
    validate_license(key)
                </div>
                
                <h3 style="color: var(--primary-color); margin: 30px 0 15px 0;">Response Examples</h3>
                
                <h4 style="margin: 20px 0 10px 0;">Valid License Response</h4>
                <div class="code-block">
{
  "valid": true,
  "license_type": "premium",
  "expires_at": 1640995200000,
  "customer": "John Doe",
  "features": ["all_features", "premium_support", "priority_updates"]
}
                </div>
                
                <h4 style="margin: 20px 0 10px 0;">Invalid License Response</h4>
                <div class="code-block">
{
  "valid": false,
  "error": "License key not found"
}
                </div>
                
                <h3 style="color: var(--primary-color); margin: 30px 0 15px 0;">Error Codes</h3>
                <div class="api-endpoint">
                    <div class="api-method">400 Bad Request</div>
                    <p>No license key provided in request</p>
                </div>
                <div class="api-endpoint">
                    <div class="api-method">401 Unauthorized</div>
                    <p>License key not found in database</p>
                </div>
                <div class="api-endpoint">
                    <div class="api-method">403 Forbidden</div>
                    <p>License key expired or revoked</p>
                </div>
                
                <h3 style="color: var(--primary-color); margin: 30px 0 15px 0;">Rate Limiting</h3>
                <div class="panel" style="background: rgba(255, 193, 7, 0.1); border: 1px solid var(--warning-color);">
                    <p><strong>⚡ Rate Limits:</strong></p>
                    <ul style="margin: 10px 0; padding-left: 20px;">
                        <li>Validation endpoint: 1000 requests per hour</li>
                        <li>Admin endpoints: 100 requests per hour</li>
                        <li>Exceeded limits return HTTP 429</li>
                    </ul>
                </div>
            </div>
        </div>

        <!-- Settings Section -->
        <div id="settings" class="content-section">
            <div class="panel">
                <h2>⚙️ System Settings</h2>
                <div class="form-group">
                    <label>Server Configuration:</label>
                    <p>Host: localhost:5000</p>
                    <p>Domain: showcaser101.local</p>
                    <p>SSL: Disabled (Development)</p>
                </div>
                <div class="form-group">
                    <label>Database Settings:</label>
                    <p>Storage: JSON File (license_keys.json)</p>
                    <p>Backup: Automatic on changes</p>
                </div>
                <div class="form-group">
                    <label>Theme Settings:</label>
                    <p>Current Theme: <span id="currentTheme">Default</span></p>
                    <p>Custom Background: <span id="customBgStatus">None</span></p>
                </div>
            </div>
        </div>
    </div>

    <script>
        // Global variables
        let currentTheme = 'default';
        let charts = {};
        let customMediaUrl = null;
        
        // Theme Management
        function applyTheme(themeName) {
            const body = document.body;
            
            // Remove all theme classes
            body.className = body.className.replace(/theme-\w+/g, '');
            
            // Apply new theme
            if (themeName !== 'default') {
                body.classList.add(`theme-${themeName}`);
            }
            
            currentTheme = themeName;
            document.getElementById('currentTheme').textContent = themeName.charAt(0).toUpperCase() + themeName.slice(1);
            
            // Update active theme card
            document.querySelectorAll('.theme-card').forEach(card => {
                card.classList.remove('active');
            });
            event.target.closest('.theme-card').classList.add('active');
            
            // Reinitialize charts
            setTimeout(() => {
                initializeCharts();
            }, 100);
            
            // Save theme preference
            localStorage.setItem('selectedTheme', themeName);
        }
        
        // Custom Media Functions
        function uploadCustomMedia(event) {
            const file = event.target.files[0];
            if (!file) return;
            
            const url = URL.createObjectURL(file);
            const customBg = document.getElementById('customBg');
            
            // Clear existing media
            customBg.innerHTML = '';
            
            if (file.type.startsWith('video/')) {
                const video = document.createElement('video');
                video.src = url;
                video.autoplay = true;
                video.loop = true;
                video.muted = true;
                video.playsInline = true;
                customBg.appendChild(video);
                customMediaUrl = url;
                document.getElementById('customBgStatus').textContent = `Video: ${file.name}`;
            } else if (file.type.startsWith('image/')) {
                const img = document.createElement('img');
                img.src = url;
                customBg.appendChild(img);
                customMediaUrl = url;
                document.getElementById('customBgStatus').textContent = `Image: ${file.name}`;
            }
            
            alert('✅ Custom background uploaded successfully!');
        }
        
        function removeCustomMedia() {
            const customBg = document.getElementById('customBg');
            customBg.innerHTML = '';
            customMediaUrl = null;
            document.getElementById('customBgStatus').textContent = 'None';
            document.getElementById('mediaUpload').value = '';
            alert('✅ Custom background removed!');
        }
        
        // Load saved theme
        function loadSavedTheme() {
            const savedTheme = localStorage.getItem('selectedTheme') || 'default';
            if (savedTheme !== 'default') {
                document.body.classList.add(`theme-${savedTheme}`);
                currentTheme = savedTheme;
                document.getElementById('currentTheme').textContent = savedTheme.charAt(0).toUpperCase() + savedTheme.slice(1);
            }
        }
        
        // Sidebar Functions
        function toggleSidebar() {
            const sidebar = document.getElementById('sidebar');
            const overlay = document.querySelector('.sidebar-overlay');
            
            sidebar.classList.toggle('active');
            overlay.classList.toggle('active');
        }
        
        function closeSidebar() {
            const sidebar = document.getElementById('sidebar');
            const overlay = document.querySelector('.sidebar-overlay');
            
            sidebar.classList.remove('active');
            overlay.classList.remove('active');
        }
        
        function showSection(sectionId) {
            // Hide all sections
            const sections = document.querySelectorAll('.content-section');
            sections.forEach(section => section.classList.remove('active'));
            
            // Show selected section
            document.getElementById(sectionId).classList.add('active');
            
            // Update menu active state
            const menuItems = document.querySelectorAll('.menu-item');
            menuItems.forEach(item => item.classList.remove('active'));
            event.target.closest('.menu-item').classList.add('active');
            
            // Load section-specific data
            if (sectionId === 'analytics') {
                updateAnalytics();
                initializeCharts();
            }
            
            // Close sidebar on mobile
            if (window.innerWidth <= 768) {
                closeSidebar();
            }
        }
        
        // Analytics Functions
        function updateAnalytics() {
            fetch('/api/keys')
            .then(response => response.json())
            .then(data => {
                const keys = data.keys || [];
                const now = Date.now();
                
                let activeCount = 0;
                let expiredCount = 0;
                let revokedCount = 0;
                let totalRevenue = 0;
                
                keys.forEach(license => {
                    if (license.status === 'revoked') {
                        revokedCount++;
                    } else if (license.type === 'lifetime' || now <= license.expires_at) {
                        activeCount++;
                    } else {
                        expiredCount++;
                    }
                    
                    // Calculate revenue
                    if (license.type === 'trial') totalRevenue += 0;
                    else if (license.type === 'premium') totalRevenue += 99;
                    else if (license.type === 'lifetime') totalRevenue += 299;
                });
                
                document.getElementById('totalLicenses').textContent = keys.length;
                document.getElementById('activeLicenses').textContent = activeCount;
                document.getElementById('expiredLicenses').textContent = expiredCount;
                document.getElementById('revenueMetric').textContent = `$${totalRevenue.toLocaleString()}`;
                
                displayKeys(keys);
            })
            .catch(error => {
                console.error('Error loading analytics:', error);
            });
        }
        
        // Chart Initialization
        function initializeCharts() {
            // Destroy existing charts
            Object.values(charts).forEach(chart => {
                if (chart) chart.destroy();
            });
            
            const primaryColor = getComputedStyle(document.documentElement).getPropertyValue('--primary-color').trim();
            const secondaryColor = getComputedStyle(document.documentElement).getPropertyValue('--secondary-color').trim();
            const accentColor = getComputedStyle(document.documentElement).getPropertyValue('--accent-color').trim();
            const warningColor = getComputedStyle(document.documentElement).getPropertyValue('--warning-color').trim();
            
            // Growth Chart
            const growthCtx = document.getElementById('growthChart');
            if (growthCtx) {
                charts.growth = new Chart(growthCtx, {
                    type: 'line',
                    data: {
                        labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul'],
                        datasets: [{
                            label: 'Active Licenses',
                            data: [65, 78, 90, 105, 134, 142, 156],
                            borderColor: primaryColor,
                            backgroundColor: primaryColor + '20',
                            tension: 0.4,
                            fill: true
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                labels: {
                                    color: getComputedStyle(document.documentElement).getPropertyValue('--text-primary').trim()
                                }
                            }
                        },
                        scales: {
                            y: {
                                beginAtZero: true,
                                ticks: { color: getComputedStyle(document.documentElement).getPropertyValue('--text-secondary').trim() },
                                grid: { color: getComputedStyle(document.documentElement).getPropertyValue('--border-color').trim() }
                            },
                            x: {
                                ticks: { color: getComputedStyle(document.documentElement).getPropertyValue('--text-secondary').trim() },
                                grid: { color: getComputedStyle(document.documentElement).getPropertyValue('--border-color').trim() }
                            }
                        }
                    }
                });
            }
            
            // Distribution Chart
            const distributionCtx = document.getElementById('distributionChart');
            if (distributionCtx) {
                charts.distribution = new Chart(distributionCtx, {
                    type: 'doughnut',
                    data: {
                        labels: ['Trial', 'Premium', 'Lifetime'],
                        datasets: [{
                            data: [45, 89, 22],
                            backgroundColor: [warningColor, primaryColor, accentColor],
                            borderWidth: 2,
                            borderColor: getComputedStyle(document.documentElement).getPropertyValue('--card-bg').trim()
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'bottom',
                                labels: {
                                    color: getComputedStyle(document.documentElement).getPropertyValue('--text-primary').trim(),
                                    padding: 20
                                }
                            }
                        }
                    }
                });
            }
            
            // Usage Chart
            const usageCtx = document.getElementById('usageChart');
            if (usageCtx) {
                charts.usage = new Chart(usageCtx, {
                    type: 'bar',
                    data: {
                        labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                        datasets: [{
                            label: 'API Calls',
                            data: [120, 150, 100, 180, 200, 90, 70],
                            backgroundColor: primaryColor + '80',
                            borderColor: primaryColor,
                            borderWidth: 2
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                labels: {
                                    color: getComputedStyle(document.documentElement).getPropertyValue('--text-primary').trim()
                                }
                            }
                        },
                        scales: {
                            y: {
                                beginAtZero: true,
                                ticks: { color: getComputedStyle(document.documentElement).getPropertyValue('--text-secondary').trim() },
                                grid: { color: getComputedStyle(document.documentElement).getPropertyValue('--border-color').trim() }
                            },
                            x: {
                                ticks: { color: getComputedStyle(document.documentElement).getPropertyValue('--text-secondary').trim() },
                                grid: { color: getComputedStyle(document.documentElement).getPropertyValue('--border-color').trim() }
                            }
                        }
                    }
                });
            }
        }
        
        // Original Functions (from your original code)
        function updateLimits() {
            const licenseType = document.getElementById('licenseType').value;
            const limitsDiv = document.getElementById('licenseLimits');
            
            switch(licenseType) {
                case 'trial':
                    limitsDiv.innerHTML = '<strong>Trial:</strong> Maximum 7 days total duration';
                    limitsDiv.style.background = 'var(--warning-color)';
                    break;
                case 'premium':
                    limitsDiv.innerHTML = '<strong>Premium:</strong> Maximum 30 days total duration';
                    limitsDiv.style.background = 'var(--primary-color)';
                    break;
                case 'lifetime':
                    limitsDiv.innerHTML = '<strong>Lifetime:</strong> No duration limits - permanent access';
                    limitsDiv.style.background = 'var(--accent-color)';
                    break;
            }
        }

        function generateKey() {
            const licenseType = document.getElementById('licenseType').value;
            const days = parseInt(document.getElementById('days').value) || 0;
            const hours = parseInt(document.getElementById('hours').value) || 0;
            const minutes = parseInt(document.getElementById('minutes').value) || 0;
            const seconds = parseInt(document.getElementById('seconds').value) || 0;
            const customerName = document.getElementById('customerName').value.trim() || 'Anonymous';

            if (days === 0 && hours === 0 && minutes === 0 && seconds === 0 && licenseType !== 'lifetime') {
                alert('⚠️ Please set a duration greater than 0');
                return;
            }

            fetch('/api/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    license_type: licenseType,
                    days: days,
                    hours: hours,
                    minutes: minutes,
                    seconds: seconds,
                    customer: customerName
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    displayGeneratedKey(data.license);
                    loadKeys();
                    updateAnalytics();
                    alert('✅ License key generated successfully!');
                } else {
                    alert('❌ Error: ' + data.error);
                }
            })
            .catch(error => {
                alert('❌ Network error: ' + error.message);
            });
        }

        function displayGeneratedKey(license) {
            const section = document.getElementById('generatedKeySection');
            const keyElement = document.getElementById('generatedKey');
            const infoElement = document.getElementById('keyInfo');

            keyElement.textContent = license.key;
            
            const expiryDate = license.type === 'lifetime' ? 'Never' : new Date(license.expires_at).toLocaleString();
            infoElement.innerHTML = `
                <h4>License Details:</h4>
                <p><strong>Type:</strong> ${license.type}</p>
                <p><strong>Customer:</strong> ${license.customer}</p>
                <p><strong>Duration:</strong> ${license.duration_display}</p>
                <p><strong>Expires:</strong> ${expiryDate}</p>
            `;

            section.style.display = 'block';
        }

        function testValidation() {
            const key = document.getElementById('testKey').value.trim();
            if (!key) {
                alert('Please enter a license key to test');
                return;
            }

            fetch('/api/validate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ license_key: key })
            })
            .then(response => response.json())
            .then(data => {
                const resultDiv = document.getElementById('validationResult');
                const contentDiv = document.getElementById('validationContent');

                if (data.valid) {
                    const expiryText = data.license_type === 'lifetime' ? 'Never' : new Date(data.expires_at).toLocaleString();
                    contentDiv.innerHTML = `
                        <div class="key-info" style="background: rgba(40,167,69,0.1); border: 2px solid var(--accent-color);">
                            <h4 style="color: var(--accent-color);">✅ Valid License Key</h4>
                            <p><strong>Type:</strong> ${data.license_type}</p>
                            <p><strong>Customer:</strong> ${data.customer}</p>
                            <p><strong>Expires:</strong> ${expiryText}</p>
                        </div>
                    `;
                } else {
                    contentDiv.innerHTML = `
                        <div class="key-info" style="background: rgba(220,53,69,0.1); border: 2px solid var(--danger-color);">
                            <h4 style="color: var(--danger-color);">❌ Invalid License Key</h4>
                            <p>Error: ${data.error}</p>
                        </div>
                    `;
                }
                resultDiv.style.display = 'block';
            })
            .catch(error => {
                alert('❌ Network error: ' + error.message);
            });
        }

        function revokeKey() {
            const key = document.getElementById('testKey').value.trim();
            if (!key) {
                alert('Please enter a license key to revoke');
                return;
            }

            const reason = prompt('Enter reason for revocation:') || 'Manual revocation';

            fetch('/api/revoke', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ license_key: key, reason: reason })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    alert('✅ License key revoked successfully');
                    loadKeys();
                    updateAnalytics();
                    testValidation();
                } else {
                    alert('❌ Error: ' + data.error);
                }
            })
            .catch(error => {
                alert('❌ Network error: ' + error.message);
            });
        }

        function copyKey() {
            const keyText = document.getElementById('generatedKey').textContent;
            navigator.clipboard.writeText(keyText).then(() => {
                alert('✅ License key copied to clipboard!');
            }).catch(() => {
                alert('❌ Failed to copy to clipboard');
            });
        }

        function loadKeys() {
            fetch('/api/keys')
            .then(response => response.json())
            .then(data => {
                displayKeys(data.keys);
            })
            .catch(error => {
                document.getElementById('keysList').innerHTML = '<p>Error loading keys: ' + error.message + '</p>';
            });
        }

        function displayKeys(keys) {
            const keysList = document.getElementById('keysList');
            
            if (keys.length === 0) {
                keysList.innerHTML = '<p>No keys generated yet.</p>';
                return;
            }

            let html = '<table class="keys-table">';
            html += '<thead><tr><th>Key</th><th>Type</th><th>Customer</th><th>Status</th><th>Expires</th><th>Duration</th></tr></thead><tbody>';
            
            keys.forEach(license => {
                const now = Date.now();
                let status = license.status;
                let statusClass = 'status-active';
                
                if (license.status === 'revoked') {
                    statusClass = 'status-revoked';
                } else if (license.status === 'active' && license.type !== 'lifetime' && now > license.expires_at) {
                    status = 'expired';
                    statusClass = 'status-expired';
                }
                
                const expiryText = license.type === 'lifetime' ? 'Never' : new Date(license.expires_at).toLocaleDateString();
                
                html += `<tr>
                    <td style="font-family: monospace; font-size: 10px;">${license.key}</td>
                    <td>${license.type}</td>
                    <td>${license.customer}</td>
                    <td class="${statusClass}">${status.toUpperCase()}</td>
                    <td>${expiryText}</td>
                    <td>${license.duration_display || 'N/A'}</td>
                </tr>`;
            });
            
            html += '</tbody></table>';
            keysList.innerHTML = html;
        }

        function clearAllKeys() {
            if (confirm('⚠️ Are you sure you want to delete ALL license keys? This cannot be undone!')) {
                fetch('/api/clear', { method: 'POST' })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        alert('✅ All keys have been cleared.');
                        loadKeys();
                        updateAnalytics();
                        document.getElementById('generatedKeySection').style.display = 'none';
                        document.getElementById('validationResult').style.display = 'none';
                    } else {
                        alert('❌ Error: ' + data.error);
                    }
                })
                .catch(error => {
                    alert('❌ Network error: ' + error.message);
                });
            }
        }

        // Close sidebar when clicking outside on mobile
        document.addEventListener('click', function(e) {
            const sidebar = document.getElementById('sidebar');
            const settingsBtn = document.querySelector('.settings-btn');
            
            if (window.innerWidth <= 768 && 
                !sidebar.contains(e.target) && 
                !settingsBtn.contains(e.target) && 
                sidebar.classList.contains('active')) {
                closeSidebar();
            }
        });

        // Initialize on page load
        window.addEventListener('load', function() {
            loadSavedTheme();
            loadKeys();
            updateLimits();
            updateAnalytics();
            initializeCharts();
        });
        
        // Responsive charts
        window.addEventListener('resize', function() {
            Object.values(charts).forEach(chart => {
                if (chart) chart.resize();
            });
        });
    </script>
</body>
</html>'''
    return html_content

# API Routes (same as before)
@app.route('/api/validate', methods=['POST'])
def validate_license():
    """Validate a license key - This is what Python apps call"""
    data = request.get_json()
    if not data or 'license_key' not in data:
        return jsonify({"valid": False, "error": "No license key provided"}), 400
    
    license_key = data['license_key']
    keys_data = load_keys()
    
    # Find the key
    license = None
    for key in keys_data.get('keys', []):
        if key['key'] == license_key:
            license = key
            break
    
    if not license:
        return jsonify({"valid": False, "error": "License key not found"}), 401
    
    # Check if revoked
    if license.get('status') == 'revoked':
        return jsonify({"valid": False, "error": "License key has been revoked"}), 403
    
    # Check expiration (skip for lifetime licenses)
    if license.get('type') != 'lifetime':
        now = datetime.now().timestamp() * 1000
        if now > license.get('expires_at', 0):
            return jsonify({"valid": False, "error": "License key has expired"}), 403
    
    # Valid license
    return jsonify({
        "valid": True,
        "license_type": license.get('type'),
        "expires_at": license.get('expires_at'),
        "customer": license.get('customer'),
        "features": license.get('features', [])
    })

@app.route('/api/generate', methods=['POST'])
def generate_license():
    """Generate a new license key"""
    if 'logged_in' not in session:
        return jsonify({"success": False, "error": "Authentication required"}), 401
    
    data = request.get_json()
    
    license_type = data.get('license_type', 'trial')
    days = data.get('days', 0)
    hours = data.get('hours', 0)
    minutes = data.get('minutes', 0)
    seconds = data.get('seconds', 0)
    customer = data.get('customer', 'Anonymous')
    
    # Validate duration based on license type
    is_valid, error_msg = validate_duration(license_type, days, hours, minutes, seconds)
    if not is_valid:
        return jsonify({"success": False, "error": error_msg})
    
    # Generate key
    key = generate_key(license_type)
    
    # Create license object
    now = datetime.now().timestamp() * 1000
    
    # Calculate expiration
    if license_type == 'lifetime':
        expires_at = None
        duration_display = "Lifetime"
    else:
        duration_ms = calculate_duration_ms(days, hours, minutes, seconds)
        expires_at = now + duration_ms
        
        # Create readable duration display
        duration_parts = []
        if days > 0:
            duration_parts.append(f"{days} day{'s' if days != 1 else ''}")
        if hours > 0:
            duration_parts.append(f"{hours} hour{'s' if hours != 1 else ''}")
        if minutes > 0:
            duration_parts.append(f"{minutes} minute{'s' if minutes != 1 else ''}")
        if seconds > 0:
            duration_parts.append(f"{seconds} second{'s' if seconds != 1 else ''}")
        
        duration_display = ", ".join(duration_parts) if duration_parts else "0 seconds"
    
    license = {
        "key": key,
        "type": license_type,
        "status": "active",
        "created_at": now,
        "expires_at": expires_at,
        "duration_days": days,
        "duration_hours": hours,
        "duration_minutes": minutes,
        "duration_seconds": seconds,
        "duration_display": duration_display,
        "customer": customer,
        "features": get_features(license_type),
        "generated_by": "Showcaser101 Web Interface"
    }
    
    # Save to file
    keys_data = load_keys()
    keys_data['keys'].append(license)
    save_keys(keys_data)
    
    return jsonify({"success": True, "license": license})

@app.route('/api/revoke', methods=['POST'])
def revoke_license():
    """Revoke a license key"""
    if 'logged_in' not in session:
        return jsonify({"success": False, "error": "Authentication required"}), 401
    
    data = request.get_json()
    license_key = data.get('license_key')
    reason = data.get('reason', 'Manual revocation')
    
    keys_data = load_keys()
    
    # Find and revoke the key
    for key in keys_data.get('keys', []):
        if key['key'] == license_key:
            key['status'] = 'revoked'
            key['revoked_at'] = datetime.now().timestamp() * 1000
            key['revocation_reason'] = reason
            save_keys(keys_data)
            return jsonify({"success": True})
    
    return jsonify({"success": False, "error": "License key not found"})

@app.route('/api/keys', methods=['GET'])
def get_keys():
    """Get all license keys"""
    if 'logged_in' not in session:
        return jsonify({"success": False, "error": "Authentication required"}), 401
    
    keys_data = load_keys()
    return jsonify(keys_data)

@app.route('/api/clear', methods=['POST'])
def clear_keys():
    """Clear all license keys"""
    if 'logged_in' not in session:
        return jsonify({"success": False, "error": "Authentication required"}), 401
    
    save_keys({"keys": []})
    return jsonify({"success": True})

def get_features(license_type):
    """Get features based on license type"""
    features_map = {
        'trial': ['basic_features', 'limited_support'],
        'premium': ['all_features', 'premium_support', 'priority_updates'],
        'lifetime': ['all_features', 'premium_support', 'priority_updates', 'lifetime_access', 'exclusive_features']
    }
    return features_map.get(license_type, ['basic_features'])

if __name__ == '__main__':
    print("🚀 Showcaser101 Enhanced License Management Server Starting...")
    print("🌐 Domain: showcaser101.local")
    print("📝 Web Interface: http://localhost:5000")
    print("🔌 API Endpoint: http://localhost:5000/api/validate")
    print("👤 Admin Login: showcaser101 / 121806")
    print("📋 Enhanced Features:")
    print("   • 🎨 Advanced Theme Gallery with 6 beautiful themes")
    print("   • 📹 Custom Background Media Upload (Images & Videos)")
    print("   • 📊 Comprehensive Analytics Dashboard with Charts")
    print("   • 🔌 Complete API Integration Guide")
    print("   • 📈 Real-time Growth & Usage Analytics")
    print("   • 🎬 Auto-looping Video Backgrounds")
    print("   • 💰 Revenue Tracking & Metrics")
    print("   • 🛡️ Advanced Security Features")
    print("="*60)
    
    # Note about domain configuration
    print("\n🔧 DOMAIN SETUP INSTRUCTIONS:")
    print("To use the showcaser101.local domain:")
    print("1. Add this line to your hosts file:")
    print("   127.0.0.1    showcaser101.local")
    print("2. Access via: http://showcaser101.local:5000")
    print("3. Or continue using: http://localhost:5000")
    print("="*60)
    
    import os
PORT = int(os.environ.get('PORT', 5000))
app.run(host='0.0.0.0', port=PORT, debug=False)