import sqlite3
from flask import Flask, request, redirect, session, render_template_string, jsonify
from datetime import date, datetime, timedelta
import os
import calendar

app = Flask(__name__, static_url_path='/static', static_folder='static')
app.secret_key = 'elite-vehicle-solution-secret-2025'
DB = 'elite_vehicle_solution.db'

# ========== LOGIN PAGE ==========
LOGIN_PAGE = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ELITE VEHICLE SOLUTION - Secure Login</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css">
    <style>
        :root { --primary-yellow: #FFB800; --secondary-black: #000000; --bg-light: #F8F8F8; --text-gray: #6c757d; }
        body { background: linear-gradient(rgba(0, 0, 0, 0.75), rgba(0, 0, 0, 0.75)), url('https://images.unsplash.com/photo-1503376780353-7e6692767b70?q=80&w=2070&auto=format&fit=crop'); background-size: cover; background-position: center; height: 100vh; display: flex; align-items: center; justify-content: center; font-family: 'Inter', system-ui, sans-serif; margin: 0; overflow: hidden; }
        .login-card { background: white; border-radius: 24px; padding: 40px; width: 100%; max-width: 450px; box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5); position: relative; z-index: 1; }
        .logo-container { text-align: center; margin-bottom: 25px; }
        .logo-img { max-width: 180px; height: auto; display: inline-block; }
        .login-header h2 { color: var(--secondary-black); font-weight: 800; letter-spacing: -0.5px; margin-bottom: 8px; text-align: center; }
        .login-header p { color: var(--text-gray); text-align: center; margin-bottom: 30px; font-size: 0.95rem; }
        .form-label { font-size: 0.85rem; font-weight: 600; color: var(--secondary-black); margin-left: 4px; }
        .input-group-text { background-color: transparent; border-right: none; color: var(--text-gray); padding-left: 15px; }
        .form-control { border-left: none; padding: 12px 15px; font-size: 1rem; border-radius: 0 10px 10px 0; border: 1px solid #e2e8f0; transition: all 0.2s ease; }
        .form-control:focus { border-color: var(--primary-yellow); box-shadow: 0 0 0 4px rgba(255, 184, 0, 0.15); background-color: #ffffff; outline: none; }
        .input-group:focus-within { border-radius: 10px; }
        .input-group:focus-within .input-group-text { border-color: var(--primary-yellow); }
        .input-group:focus-within .form-control { border-color: var(--primary-yellow); }
        .btn-login { background: var(--primary-yellow); border: none; color: var(--secondary-black); padding: 14px; border-radius: 12px; font-weight: 800; width: 100%; margin-top: 10px; transition: all 0.3s ease; display: flex; align-items: center; justify-content: center; gap: 10px; font-size: 1rem; }
        .btn-login:hover { background: #e6a600; transform: translateY(-2px); box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.15); color: var(--secondary-black); }
        .company-footer { margin-top: 35px; padding-top: 25px; border-top: 1px solid #f1f5f9; text-align: center; }
        .dev-tag { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px; color: var(--text-gray); margin-bottom: 5px; }
        .dev-name { color: var(--secondary-black); font-weight: 700; text-decoration: none; font-size: 0.9rem; }
        .contact-pill { display: inline-block; background: #f1f5f9; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; color: var(--primary-yellow); margin-top: 8px; font-weight: 600; }
        .alert { border-radius: 12px; font-size: 0.9rem; border: none; }
    </style>
</head>
<body>
    <div class="login-card">
        <div class="logo-container">
            <img src="{{ url_for('static', filename='logo.png') }}" alt="ELITE VEHICLE SOLUTION" style="max-height: 50px;">
        </div>
        <div class="login-header">
            <h2>ELITE VEHICLE SOLUTION</h2>
            <p>Vehicle Management System v2.0</p>
        </div>
        {% if error %}
        <div class="alert alert-danger alert-dismissible fade show" role="alert">
            <i class="bi bi-exclamation-triangle-fill me-2"></i> {{ error }}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        </div>
        {% endif %}
        <form method="POST">
            <div class="mb-3">
                <label class="form-label">Username</label>
                <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-person"></i></span>
                    <input type="text" name="username" class="form-control" placeholder="Enter username" required autofocus>
                </div>
            </div>
            <div class="mb-4">
                <label class="form-label">Password</label>
                <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-key"></i></span>
                    <input type="password" name="password" class="form-control" placeholder="••••••••" required>
                </div>
            </div>
            <button type="submit" class="btn-login">
                Sign In to Dashboard <i class="bi bi-arrow-right"></i>
            </button>
        </form>
        <div class="company-footer">
            <div class="dev-tag">System Developed By</div>
            <div class="dev-name">Origins Solution</div>
            <div class="mt-2 text-muted" style="font-size: 0.7rem;">
                &copy; 2025 Origins Solution. All Rights Reserved.
            </div>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
'''

# ========== BASE TEMPLATE ==========
BASE_TEMPLATE = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ELITE VEHICLE SOLUTION - {{ title }}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root { --primary-yellow: #FFB800; --secondary-black: #0f172a; --bg-light: #f8fafc; --light-yellow: #fffbf0; }
        body { background-color: var(--bg-light); font-family: 'Inter', system-ui, sans-serif; margin: 0; padding: 0; color: #334155; display: flex; flex-direction: column; min-height: 100vh; }
        .navbar { background: var(--secondary-black) !important; padding: 0.8rem 0; z-index: 1030; box-shadow: 0 4px 20px rgba(0,0,0,0.15); border-bottom: 4px solid var(--primary-yellow); }
        .navbar-brand img { max-height: 48px; width: auto; object-fit: contain; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.2)); }
        .nav-link { color: #cbd5e1 !important; font-weight: 500; padding: 10px 16px !important; transition: all 0.3s ease; border-radius: 8px; margin: 0 2px; }
        .nav-link:hover, .nav-link.active { color: var(--primary-yellow) !important; background: rgba(255, 184, 0, 0.1); }
        .dropdown-menu { border: none; border-radius: 16px; box-shadow: 0 10px 40px rgba(0,0,0,0.15); padding: 12px 0; margin-top: 10px; }
        .dropdown-item { padding: 10px 24px; font-weight: 500; transition: all 0.2s; color: #475569; }
        .dropdown-item:hover { background-color: var(--light-yellow); color: var(--secondary-black); transform: translateX(4px); }
        .dropdown-item i { margin-right: 12px; width: 16px; text-align: center; }
        .main-content { flex: 1; padding: 40px 0; background-color: var(--bg-light); }
        footer { background: white; border-top: 1px solid #e2e8f0; padding: 24px 0; font-size: 0.85rem; color: #64748b; margin-top: auto; }
        .card { border: none; border-radius: 16px; box-shadow: 0 4px 24px rgba(0,0,0,0.04); margin-bottom: 24px; background: white; overflow: hidden; }
        .btn-primary { background: var(--primary-yellow) !important; border: none !important; color: var(--secondary-black) !important; font-weight: 600 !important; border-radius: 10px; padding: 10px 20px; transition: all 0.3s ease; }
        .btn-primary:hover { background: #e6a600 !important; transform: translateY(-2px); box-shadow: 0 8px 15px rgba(255, 184, 0, 0.25); }
        .btn-outline-primary { border-color: var(--primary-yellow) !important; color: var(--secondary-black) !important; font-weight: 600; }
        .btn-outline-primary:hover { background: var(--primary-yellow) !important; color: var(--secondary-black) !important; }
        .text-primary, .bi-primary { color: var(--primary-yellow) !important; }
        .badge-primary, .bg-primary-subtle { background-color: var(--light-yellow) !important; color: var(--secondary-black) !important; }
        h1, h2, h3, h4, h5, h6, .fw-bold { color: var(--secondary-black); font-weight: 700; letter-spacing: -0.02em; }
        .form-control, .form-select { border-radius: 10px; padding: 12px 16px; border-color: #e2e8f0; }
        .form-control:focus, .form-select:focus { border-color: var(--primary-yellow); box-shadow: 0 0 0 4px rgba(255, 184, 0, 0.15); }
        .nav-tabs .nav-link.active { color: var(--secondary-black); border-bottom: 3px solid var(--primary-yellow); font-weight: 600; }
        .table { --bs-table-bg: transparent; }
        .table th { font-weight: 600; color: #64748b; text-transform: uppercase; font-size: 0.75rem; letter-spacing: 0.05em; border-bottom: 2px solid #e2e8f0; padding: 16px; }
        .table td { vertical-align: middle; padding: 16px; color: #334155; }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark sticky-top">
        <div class="container-xl px-4">
            <a class="navbar-brand" href="/dashboard">
                <img src="{{url_for('static',filename='logo.png')}}" alt="ELITE VEHICLE SOLUTION">
            </a>
            <button class="navbar-toggler border-0 shadow-none" type="button" data-bs-toggle="collapse" data-bs-target="#mainNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="mainNav">
                <ul class="navbar-nav me-auto mb-2 mb-lg-0 ms-lg-4">
                    <li class="nav-item">
                        <a class="nav-link {{ 'active' if request.path == '/dashboard' else '' }}" href="/dashboard"><i class="bi bi-speedometer2 me-1"></i> Dashboard</a>
                    </li>
                    
                    <li class="nav-item dropdown">
                        <a class="nav-link dropdown-toggle" href="#" data-bs-toggle="dropdown"><i class="bi bi-grid me-1"></i> Core Setup</a>
                        <ul class="dropdown-menu">
                            <li><a class="dropdown-item" href="/investors"><i class="bi bi-people text-primary"></i> Investors & Owners</a></li>
                            <li><a class="dropdown-item" href="/companies"><i class="bi bi-building text-primary"></i> Corporate Clients</a></li>
                            <li><a class="dropdown-item" href="/vehicles"><i class="bi bi-truck text-primary"></i> Vehicle Fleet</a></li>
                            <li><a class="dropdown-item" href="/agents"><i class="bi bi-person-badge text-primary"></i> Agents</a></li>
                        </ul>
                    </li>

                    <li class="nav-item dropdown">
                        <a class="nav-link dropdown-toggle" href="#" data-bs-toggle="dropdown"><i class="bi bi-briefcase me-1"></i> Operations</a>
                        <ul class="dropdown-menu">
                            <li><a class="dropdown-item" href="/short-term-rentals"><i class="bi bi-calendar-week text-primary"></i> Short-Term Rentals</a></li>
                            <li><a class="dropdown-item" href="/maintenance"><i class="bi bi-wrench-adjustable text-primary"></i> Maintenance Logs</a></li>
                            <li><a class="dropdown-item" href="/monthly-status"><i class="bi bi-calendar-check text-primary"></i> Monthly Status</a></li>
                            <li><a class="dropdown-item" href="/deductions"><i class="bi bi-scissors text-primary"></i> Deductions</a></li>
                        </ul>
                    </li>

                    <li class="nav-item dropdown">
                        <a class="nav-link dropdown-toggle" href="#" data-bs-toggle="dropdown"><i class="bi bi-graph-up-arrow me-1"></i> Financials</a>
                        <ul class="dropdown-menu">
                            <li><a class="dropdown-item" href="/contracts"><i class="bi bi-file-text text-primary"></i> Contracts & Invoices</a></li>
                            <li><a class="dropdown-item" href="/investor-payments"><i class="bi bi-cash-coin text-primary"></i> Investor Payments</a></li>
                            <li><hr class="dropdown-divider"></li>
                            <li><a class="dropdown-item" href="/reports/profit-loss"><i class="bi bi-pie-chart text-primary"></i> Profit & Loss</a></li>
                            <li><a class="dropdown-item" href="/reports/vehicle-ledger"><i class="bi bi-journal-bookmark text-primary"></i> Vehicle Ledger</a></li>
                            <li><a class="dropdown-item" href="/reports/vendor-summary"><i class="bi bi-building text-primary"></i> Vendor Summary</a></li>
                            <li><a class="dropdown-item" href="/reports/investor-summary"><i class="bi bi-person-badge text-primary"></i> Investor Summary</a></li>
                            <li><a class="dropdown-item" href="/reports/monthly-profit-summary"><i class="bi bi-calculator text-primary"></i> Monthly Profit</a></li>
                        </ul>
                    </li>
                </ul>
                <div class="d-flex align-items-center mt-3 mt-lg-0">
                    <span class="me-4 text-light fw-medium d-none d-lg-block"><i class="bi bi-person-circle me-1 text-primary"></i> {{ session.user }}</span>
                    <a href="/logout" class="btn btn-primary btn-sm px-4 shadow-sm w-100 w-lg-auto"><i class="bi bi-box-arrow-right me-1"></i> Logout</a>
                </div>
            </div>
        </div>
    </nav>
    <div class="d-flex flex-column flex-grow-1">
        <div class="main-content container-xl">{{ content|safe }}</div>
    </div>
    <footer>
        <div class="container-xl px-4">
            <div class="d-flex flex-column flex-md-row justify-content-between align-items-center">
                <div class="mb-2 mb-md-0"><span class="fw-medium">&copy; 2026 <strong>ELITE VEHICLE SOLUTION</strong>. All Rights Reserved.</span></div>
                <div><span class="small">System Developed By <strong class="text-primary">Origins Solution</strong></span></div>
            </div>
        </div>
    </footer>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>'''

# ========== CONTRACTS PAGE (unchanged) ==========
CONTRACTS_PAGE = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ELITE VEHICLE SOLUTION - Contracts</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root { --primary-yellow: #FFB800; --secondary-black: #0f172a; --bg-light: #f8fafc; --light-yellow: #fffbf0; }
        body { background-color: var(--bg-light); font-family: 'Inter', system-ui, sans-serif; margin: 0; padding: 0; color: #334155; display: flex; flex-direction: column; min-height: 100vh; }
        .navbar { background: var(--secondary-black) !important; padding: 0.8rem 0; z-index: 1030; box-shadow: 0 4px 20px rgba(0,0,0,0.15); border-bottom: 4px solid var(--primary-yellow); }
        .navbar-brand img { max-height: 48px; width: auto; object-fit: contain; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.2)); }
        .nav-link { color: #cbd5e1 !important; font-weight: 500; padding: 10px 16px !important; transition: all 0.3s ease; border-radius: 8px; margin: 0 2px; }
        .nav-link:hover, .nav-link.active { color: var(--primary-yellow) !important; background: rgba(255, 184, 0, 0.1); }
        .dropdown-menu { border: none; border-radius: 16px; box-shadow: 0 10px 40px rgba(0,0,0,0.15); padding: 12px 0; margin-top: 10px; }
        .dropdown-item { padding: 10px 24px; font-weight: 500; transition: all 0.2s; color: #475569; }
        .dropdown-item:hover { background-color: var(--light-yellow); color: var(--secondary-black); transform: translateX(4px); }
        .dropdown-item i { margin-right: 12px; width: 16px; text-align: center; }
        .main-content { flex: 1; padding: 40px 0; background-color: var(--bg-light); }
        footer { background: white; border-top: 1px solid #e2e8f0; padding: 24px 0; font-size: 0.85rem; color: #64748b; margin-top: auto; }
        .card { border: none; border-radius: 16px; box-shadow: 0 4px 24px rgba(0,0,0,0.04); margin-bottom: 24px; background: white; overflow: hidden; }
        .card-header { background: transparent; border-bottom: 1px solid #f1f5f9; padding: 20px 24px; }
        .btn-primary { background: var(--primary-yellow) !important; border: none !important; color: var(--secondary-black) !important; font-weight: 600 !important; border-radius: 10px; padding: 10px 20px; transition: all 0.3s ease; }
        .btn-primary:hover { background: #e6a600 !important; transform: translateY(-2px); box-shadow: 0 8px 15px rgba(255, 184, 0, 0.25); }
        .text-primary, .bi-primary { color: var(--primary-yellow) !important; }
        h1, h2, h3, h4, h5, h6, .fw-bold { color: var(--secondary-black); font-weight: 700; letter-spacing: -0.02em; }
        .form-control, .form-select { border-radius: 10px; padding: 12px 16px; border-color: #e2e8f0; }
        .form-control:focus, .form-select:focus { border-color: var(--primary-yellow); box-shadow: 0 0 0 4px rgba(255, 184, 0, 0.15); }
        .nav-tabs .nav-link.active { color: var(--secondary-black); border-bottom: 3px solid var(--primary-yellow); font-weight: 600; background: transparent; }
        .nav-tabs .nav-link { color: #64748b; font-weight: 500; border: none; padding: 12px 24px; }
        .nav-tabs .nav-link:hover { color: var(--secondary-black); }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark sticky-top">
        <div class="container-xl px-4">
            <a class="navbar-brand" href="/dashboard">
                <img src="{{url_for('static',filename='logo.png')}}" alt="ELITE VEHICLE SOLUTION">
            </a>
            <button class="navbar-toggler border-0 shadow-none" type="button" data-bs-toggle="collapse" data-bs-target="#mainNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="mainNav">
                <ul class="navbar-nav me-auto mb-2 mb-lg-0 ms-lg-4">
                    <li class="nav-item">
                        <a class="nav-link" href="/dashboard"><i class="bi bi-speedometer2 me-1"></i> Dashboard</a>
                    </li>
                    <li class="nav-item dropdown">
                        <a class="nav-link dropdown-toggle" href="#" data-bs-toggle="dropdown"><i class="bi bi-grid me-1"></i> Core Setup</a>
                        <ul class="dropdown-menu">
                            <li><a class="dropdown-item" href="/investors"><i class="bi bi-people text-primary"></i> Investors & Owners</a></li>
                            <li><a class="dropdown-item" href="/companies"><i class="bi bi-building text-primary"></i> Corporate Clients</a></li>
                            <li><a class="dropdown-item" href="/vehicles"><i class="bi bi-truck text-primary"></i> Vehicle Fleet</a></li>
                            <li><a class="dropdown-item" href="/agents"><i class="bi bi-person-badge text-primary"></i> Agents</a></li>
                        </ul>
                    </li>
                    <li class="nav-item dropdown">
                        <a class="nav-link dropdown-toggle" href="#" data-bs-toggle="dropdown"><i class="bi bi-briefcase me-1"></i> Operations</a>
                        <ul class="dropdown-menu">
                            <li><a class="dropdown-item" href="/short-term-rentals"><i class="bi bi-calendar-week text-primary"></i> Short-Term Rentals</a></li>
                            <li><a class="dropdown-item" href="/maintenance"><i class="bi bi-wrench-adjustable text-primary"></i> Maintenance Logs</a></li>
                            <li><a class="dropdown-item" href="/monthly-status"><i class="bi bi-calendar-check text-primary"></i> Monthly Status</a></li>
                            <li><a class="dropdown-item" href="/deductions"><i class="bi bi-scissors text-primary"></i> Deductions</a></li>
                        </ul>
                    </li>
                    <li class="nav-item dropdown">
                        <a class="nav-link dropdown-toggle active" href="#" data-bs-toggle="dropdown"><i class="bi bi-graph-up-arrow me-1"></i> Financials</a>
                        <ul class="dropdown-menu">
                            <li><a class="dropdown-item" href="/contracts"><i class="bi bi-file-text text-primary"></i> Contracts & Invoices</a></li>
                            <li><a class="dropdown-item" href="/investor-payments"><i class="bi bi-cash-coin text-primary"></i> Investor Payments</a></li>
                            <li><hr class="dropdown-divider"></li>
                            <li><a class="dropdown-item" href="/reports/profit-loss"><i class="bi bi-pie-chart text-primary"></i> Profit & Loss</a></li>
                            <li><a class="dropdown-item" href="/reports/vehicle-ledger"><i class="bi bi-journal-bookmark text-primary"></i> Vehicle Ledger</a></li>
                            <li><a class="dropdown-item" href="/reports/vendor-summary"><i class="bi bi-building text-primary"></i> Vendor Summary</a></li>
                            <li><a class="dropdown-item" href="/reports/investor-summary"><i class="bi bi-person-badge text-primary"></i> Investor Summary</a></li>
                            <li><a class="dropdown-item" href="/reports/monthly-profit-summary"><i class="bi bi-calculator text-primary"></i> Monthly Profit</a></li>
                        </ul>
                    </li>
                </ul>
                <div class="d-flex align-items-center mt-3 mt-lg-0">
                    <span class="me-4 text-light fw-medium d-none d-lg-block"><i class="bi bi-person-circle me-1 text-primary"></i> {{ session.user }}</span>
                    <a href="/logout" class="btn btn-primary btn-sm px-4 shadow-sm w-100 w-lg-auto"><i class="bi bi-box-arrow-right me-1"></i> Logout</a>
                </div>
            </div>
        </div>
    </nav>
    <div class="d-flex flex-column flex-grow-1">
        <div class="main-content container-xl">
            <div class="d-flex justify-content-between align-items-center mb-4">
                <div><h4 class="fw-bold mb-1"><i class="bi bi-file-text me-2 text-primary"></i>Contract Management</h4><p class="text-muted mb-0">Generate and download rental agreements for companies and vendors</p></div>
            </div>
            <ul class="nav nav-tabs mb-4 border-0" role="tablist">
                <li class="nav-item"><a class="nav-link active" data-bs-toggle="tab" href="#company-tab"><i class="bi bi-building me-2"></i>Company Contract</a></li>
                <li class="nav-item"><a class="nav-link" data-bs-toggle="tab" href="#vendor-tab"><i class="bi bi-person-check me-2"></i>Owner/Vendor Contract</a></li>
            </ul>
            <div class="tab-content">
                <div class="tab-pane fade show active" id="company-tab">
                    <div class="card shadow-sm"><div class="card-header bg-transparent border-0 pt-4 px-4"><h6 class="fw-bold mb-0"><i class="bi bi-building me-2 text-primary"></i>Company Rental Agreement</h6></div>
                    <div class="card-body px-4 pb-4"><p class="text-muted">Select a company to generate their rental agreement.</p>
                    <form method="GET" action="/contracts/company-agreement"><div class="mb-4"><label class="form-label fw-semibold">Select Company *</label><select name="company_id" class="form-select form-select-lg bg-light" required><option value="">-- Choose a company --</option>{% for company in companies %}<option value="{{ company.id }}">{{ company.name }} - {{ company.contact_person }}</option>{% endfor %}</select></div><button type="submit" class="btn btn-primary btn-lg w-100"><i class="bi bi-file-text me-2"></i>Generate & Download Company Agreement</button></form></div></div>
                </div>
                <div class="tab-pane fade" id="vendor-tab">
                    <div class="card shadow-sm"><div class="card-header bg-transparent border-0 pt-4 px-4"><h6 class="fw-bold mb-0"><i class="bi bi-person-check me-2 text-primary"></i>Owner/Vendor Agreement</h6></div>
                    <div class="card-body px-4 pb-4"><p class="text-muted">Select a vehicle owner/investor to generate their agreement.</p>
                    <form method="GET" action="/contracts/vendor-agreement"><div class="mb-4"><label class="form-label fw-semibold">Select Owner/Vendor *</label><select name="investor_id" class="form-select form-select-lg bg-light" required><option value="">-- Choose an owner/vendor --</option>{% for investor in investors %}<option value="{{ investor.id }}">{{ investor.name }} - CNIC: {{ investor.cnic }}</option>{% endfor %}</select></div><button type="submit" class="btn btn-primary btn-lg w-100"><i class="bi bi-file-text me-2"></i>Generate & Download Owner Agreement</button></form></div></div>
                </div>
            </div>
            <div class="card mt-4 bg-primary-subtle border-0"><div class="card-body p-4"><h6 class="fw-bold mb-3"><i class="bi bi-info-circle me-2 text-primary"></i>How to Use</h6><ol class="mb-0" style="color: #475569;"><li class="mb-2">Select either <strong>Company Contract</strong> or <strong>Owner/Vendor Contract</strong> tab</li><li class="mb-2">Choose the company or owner from the dropdown menu</li><li class="mb-2">Click the <strong>Generate & Download</strong> button</li><li class="mb-2">A new window will open with the complete agreement</li><li class="mb-2">Click <strong>Print / Download PDF</strong> to save or print the document</li></ol></div></div>
        </div>
    </div>
    <footer>
        <div class="container-xl px-4">
            <div class="d-flex flex-column flex-md-row justify-content-between align-items-center">
                <div class="mb-2 mb-md-0"><span class="fw-medium">&copy; 2026 <strong>ELITE VEHICLE SOLUTION</strong>. All Rights Reserved.</span></div>
                <div><span class="small">System Developed By <strong class="text-primary">Origins Solution</strong></span></div>
            </div>
        </div>
    </footer>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>'''

# ========== COMPANY AGREEMENT TEMPLATE (unchanged) ==========
COMPANY_AGREEMENT_TEMPLATE = r'''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        @page { size: A4; margin: 0.5in; }
        body { font-family: 'Times New Roman', serif; line-height: 1.6; color: #000; padding: 10px; }
        .header-space { height: 350px; } 
        .title { text-align: center; font-weight: bold; font-size: 18pt; text-decoration: underline; margin-bottom: 30px; text-transform: uppercase; }
        .content { text-align: justify; font-size: 12pt; margin-bottom: 15px; }
        .bold { font-weight: bold; }
        .underline-box { border-bottom: 1px solid black; display: inline-block; min-width: 80px; text-align: center; font-weight: bold; }
        .def-table { width: 100%; border-collapse: collapse; margin-top: 10px; margin-left: 20px; }
        .def-table td { vertical-align: top; padding-bottom: 15px; font-size: 12pt; }
        @media print { .no-print { display: none; } }
    </style>
</head>
<body>
    <div class="no-print" style="text-align: right; padding: 10px;"><button onclick="window.print()" style="padding: 10px 20px; background: #FFB800; color: black; border: none; cursor: pointer; font-weight: bold;">Print Now</button></div>
    <div class="header-space"></div>
    <div class="title">LEASE AGREEMENT</div>
    <div class="content">This agreement is entered into at Karachi, Pakistan on this the <span class="underline-box">&nbsp;{{ day_str }}&nbsp;</span> day of <span class="underline-box">&nbsp;{{ month_str }}&nbsp;</span> <span class="underline-box">&nbsp;{{ year_str }}&nbsp;</span></div>
    <div class="content"><p class="bold">By and Between</p><p><span class="bold">ELITE VEHICLE SOLUTION</span> through its Proprietor <span class="bold">Ms. Shahzreah Husain</span>, holding CNIC NO. <span class="bold">42301-9857415-2</span>, having its Corporate Office Address: 6-C, Mezzanine 2, South Park Avenue, Phase II Extension, DHA, Karachi, (hereinafter referred to as the <span class="bold">"VENDOR"</span>) which expression wherever the context so permit shall mean and include his heirs, successors, administrators, legal representative, executors and assigns of the <span class="bold">FIRST PART</span>;</p></div>
    <div class="content"><p class="bold">And</p></div>
    <div class="content"><span class="underline-box" style="min-width: 300px;">&nbsp;{{ company['name'] }}&nbsp;</span>, through its manager <span class="underline-box" style="min-width: 150px;">&nbsp;{{ company['contact_person'] }}&nbsp;</span> holding CNIC NO. <span class="underline-box" style="min-width: 150px;">&nbsp;{{ company['manager_cnic'] }}&nbsp;</span> a company incorporated in Pakistan and having its Corporate Office: <span class="underline-box" style="min-width: 250px;">&nbsp;{{ company['address'] }}&nbsp;</span> Karachi (hereinafter referred to as the <span class="bold">"COMPANY"</span>) which expression wherever the context so permit shall mean and include his heirs, successors, administrators, legal representative, executors and assigns of the <span class="bold">SECOND PART</span>.</div>
    <div class="content">The Vendor and the Company may be referred to individually as <span class="bold">"Party"</span> and/or collectively as <span class="bold">"Parties"</span>.</div>
    <div class="content"><span class="bold">WHEREAS</span> the Vendor is the legal custodian of the Motor Vehicle and is authorized to rent / lease the Motor Vehicle to the Company;</div>
    <div style="page-break-before: always; height: 30px;"></div>
    <div class="content"><p>AND WHEREAS the Company is desirous to lease a particular Motor Vehicle from the Vendor at such rate and conditions as specified in this Agreement;</p><p>AND WHEREAS the Vendor hereby agrees to lease the said Motor Vehicle to the Company on such consideration and terms & conditions as stated herein.</p></div>
    <div class="content" style="margin-top: 30px;"><p><span class="bold">Article 1:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Definitions</span><br>In this Agreement, unless the context requires otherwise, the following terms and expressions shall have the meanings assigned to them:</p></div>
    <table class="def-table"><tr><td style="width: 28%;" class="bold">"Agreement"</td><td style="width: 12%;">means</td><td>this Agreement for lease / rent of the Motor Vehicle by the Vendor to the Company;</td></tr>
    <tr><td class="bold">"Effective Date"</td><td>means</td><td><span class="underline-box" style="min-width: 180px;">&nbsp;{{ company['effective_date'] or '__________' }}&nbsp;</span>;</td></tr>
    <tr><td class="bold">"Motor Vehicle"</td><td>means</td><td>the motor car vehicle bearing Registration No. <span class="underline-box"><b>&nbsp;{{ vehicle['reg_no'] if vehicle else '__________' }}&nbsp;</b></span>, Model <span class="underline-box"><b>&nbsp;{{ vehicle['model'] if vehicle else '__________' }}&nbsp;</b></span> having Engine/Chassis No. <span class="underline-box"><b>&nbsp;{{ vehicle['engine_no'] if vehicle else '__________' }}&nbsp;</b></span>;</td></tr>
    <tr><td class="bold">"Period of Agreement"</td><td>means</td><td>the time period from the Effective Date until the Termination Date as provided under this Agreement;</td></tr>
    <tr><td class="bold">"Rental Amount"</td><td>means</td><td>the amount of <span class="bold">Rs. {{ company['payment_terms'] or '75,000/-' }} per month</span> payable by the Company to the Vendor for renting the Motor Vehicle;</td></tr>
    <tr><td class="bold">"Termination Date"</td><td>means</td><td><span class="underline-box" style="min-width: 180px;">&nbsp;{{ company['termination_date'] or '__________' }}&nbsp;</span>, the date on which this Agreement reaches its natural conclusion and the Motor Vehicle must be returned to the Vendor;</td></tr>
    <tr><td class="bold">"Territory"</td><td>means</td><td>the city of Karachi – Pakistan;</td></tr>
    <tr><td class="bold">"Third party"</td><td>means</td><td>any person/entity who is neither the Vendor nor the Company.</td></tr></table>
    <div class="content" style="margin-top: 40px;"><p><span class="bold">Article 2:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Permission to use the Motor Vehicle</span></p></div>
    <div style="page-break-before: always; height: 50px;"></div>
    <div class="content"><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 40px; vertical-align: top;">2.1</td><td style="text-align: justify;">Subject to the terms and conditions set forth in this Agreement, the Vendor hereby grants the Company permission along with necessary authority and rights to use the Motor Vehicle in a lawful and legal manner.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">2.2</td><td style="text-align: justify;">The permission granted by the Vendor to the Company is subject to the Company ensuring any person(s) driving the Motor Vehicle shall hold a valid driver's license which is legally acceptable in the Territory.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">2.3</td><td style="text-align: justify;">It shall at all times be the Vendor's sole responsibility during the Period of Agreement to ensure that all comprehensive insurance policy, tax, duty and/or any other legal requirements of the Motor Vehicle are strictly complied at all times, and where necessary at the Vendor's expense.</td></tr></table></div>
    <div class="content" style="margin-top: 30px;"><p><span class="bold">Article 3:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Rights and Obligations of Parties</span></p><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 40px; vertical-align: top;">3.1</td><td style="text-align: justify;">The Company shall ensure the Motor Vehicle is at all times maintained to the highest standards and that the Motor Vehicle is periodically maintained and serviced at a reputable workshop at the Vendor's expense, so the Motor Vehicle remains in top condition and roadworthy.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">3.2</td><td style="text-align: justify;">The Company is not entitled to transfer or delegate any rights and/or obligations under this Agreement to any third party, and shall not be allowed to sub-lease or further rent the Motor Vehicle to any third party.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">3.3</td><td style="text-align: justify;">The Company shall ensure the Motor Vehicle is used in a lawful manner, and the Company shall be solely responsible for all usage of the Motor Vehicle, including but not limited to actions of all persons using the Motor Vehicle, throughout the Period of Agreement. The Company shall ensure the Motor Vehicle is not taken outside the Territory.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">3.4</td><td style="text-align: justify;">That if any person is misusing the Motor Vehicle in any manner whatsoever, including but not limited to carrying out any unlawful activity, being negligent or rash with the Motor Vehicle, or any other such activity, the Company shall be solely responsible for any repercussions arising from the same. The Company shall at all times keep the Vendor indemnified against any / all actions, claims, liabilities etc. arising from the Motor Vehicle, as well against the actions of any person(s) driving the Motor Vehicle including but not limited to accident, death, injury etc., for the duration of the Period of Agreement.</td></tr></table></div>
    <div style="page-break-before: always; height: 50px;"></div>
    <div class="content"><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 40px; vertical-align: top;">3.5</td><td style="text-align: justify;">The Company shall not undertake any activity or omit to undertake any activity which may be deemed by the Vendor to be detrimental or prejudicial to the Motor Vehicle; and the Company shall promptly comply with all the instructions and requests of the Vendor in that respect.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">3.6</td><td style="text-align: justify;">It shall be incumbent upon the Company to defend any / all legal, quasi-legal or any other proceeding(s) instituted against the Motor Vehicle for the duration of the Period of Agreement. The Company shall ensure the Motor Vehicle is properly represented and defended, and the legal counsel (where required) shall be decided with the consent of the Vendor, the costs / fees of which shall be borne by the Company.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">3.7</td><td style="text-align: justify;">The Company shall at all times for the Period of Agreement comply with any applicable law(s) and regulations applicable in the Territory relating to the running and operating of the Motor Vehicle and shall fully indemnify the Vendor against any and all claims, suits, liabilities, adjudications that may be incurred or arise as a result of the failure of the Company to comply with this clause or any other part of this Agreement, which indemnity shall include but not be limited to any and all losses, and/or damages sustained by the Vendor or the Motor Vehicle, whether foreseeable or not.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">3.8</td><td style="text-align: justify;">The Company shall be responsible for the Motor Vehicle, including all its parts and original license plates. Should any part of the Motor Vehicle be damaged, lost or stolen, the Company shall be responsible to replace the same with such brand new part, at their own cost. In the event the original license plates are lost, misplaced or stolen, the Company shall immediately carry out all necessary action as deemed prudent by the Vendor, including but not limited to filing necessary police complaints, applying for duplicate license plates etc. Moreover, the Company shall be liable to pay the Vendor the lost price difference in value of the Motor Vehicle (as may be assessed by an authorized dealer of the Motor Vehicle), due to not having original license plates, within twenty (20) days of getting the price assessment.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">3.9</td><td style="text-align: justify;">The Company shall upon the Vendor's request, permit the Vendor (through any of their authorized agents) to enter and inspect the Motor Vehicle. In the event the Vendor is of the reasonable opinion the Motor Vehicle is being misused or is not being handled in accordance with proper care, the Vendor shall have the right to repossess the Motor Vehicle.</td></tr></table></div>
    <div class="content" style="margin-top: 40px;"><p><span class="bold">Article 4:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Payments</span></p></div>
    <div style="page-break-before: always; height: 50px;"></div>
    <div class="content"><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 40px; vertical-align: top;">4.1</td><td style="text-align: justify;">The Company shall pay the Vendor a consideration of <span class="bold">Rs. {{ company['payment_terms'] or '75,000/-' }}</span> (Rupees Seventy Five Thousand Only) per month, being the Rental Amount of the Motor Vehicle.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">4.2</td><td style="text-align: justify;">The Company shall pay the Rental Amount on or before the 10th day of each (Gregorian) calendar month. In the event the Company does not make the Rental Amount payment by the 10th day of any given month in the Period of Agreement, the Vendor shall be entitled to immediately repossess the Motor Vehicle from the Company without giving any notice whatsoever.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">4.3</td><td style="text-align: justify;">Payment of the Rental Amount must be made each calendar month in full by the Company to the Vendor, irrespective of the usage or operation of the Motor Vehicle by the Company. Even if the Motor Vehicle is under repair or otherwise inoperative, the Company shall still be liable to make full and timely payment of the Rental Amount to the Vendor.</td></tr></table></div>
    <div class="content" style="margin-top: 30px;"><p><span class="bold">Article 5:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Confidentiality</span></p><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 40px; vertical-align: top;">5.1</td><td style="text-align: justify;">The Company shall at all times keep the terms and conditions of this Agreement confidential and shall not disclose the same to any third party.</td></tr></table></div>
    <div class="content" style="margin-top: 30px;"><p><span class="bold">Article 6:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Term and Termination</span></p><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 40px; vertical-align: top;">6.1</td><td style="text-align: justify;">This Agreement shall be deemed to have come into effect from the Effective Date until the Termination Date, i.e. for a period of eleven (11) months, after which, subject to fulfillment of all terms & conditions herein stated, it may be renewed by mutual consent of both Parties.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">6.2</td><td style="text-align: justify;">This Agreement may be terminated at any time by mutual written consent of both Parties. The Vendor may also terminate this Agreement effective immediately if the Company commits a breach of any of its obligations under this Agreement.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">6.3</td><td style="text-align: justify;">This Agreement may be terminated in the event of a force majeure, if such force majeure makes it impossible or highly unreasonable to continue with the terms stated in the Agreement for a continual period of fifteen (15) days, or unless the Parties agree otherwise by mutual consent. In event of a force majeure, the Party seeking the same shall inform the other Party in writing within three (3) days of the said force majeure occurring.</td></tr></table></div>
    <div class="content" style="margin-top: 40px;"><p><span class="bold">Article 7:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Consequences of Termination</span></p></div>
    <div style="page-break-before: always; height: 50px;"></div>
    <div class="content"><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 40px; vertical-align: top;">7.1</td><td style="text-align: justify;">Upon termination of this Agreement for any reason whatsoever, the Company shall immediately stop using the Motor Vehicle and shall return the same to the Company.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">7.2</td><td style="text-align: justify;">Where any breach of condition or violation of this Agreement by the Company has occurred, the Company shall pay the Vendor such amount as may be stated in this Agreement. In the event such amount is not stated, the Vendor shall calculate the amount of loss / damage suffered and present the same in writing to the Company, and the Company shall immediately make such payment to the Vendor.</td></tr></table></div>
    <div class="content" style="margin-top: 30px;"><p><span class="bold">Article 8:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Force Majeure</span></p><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 40px; vertical-align: top;">8.1</td><td style="text-align: justify;">A "force majeure event" means an event that is beyond the reasonable control of, or unforeseeable or even if foreseeable but unavoidable by both Parties, or would unreasonably prevent, affect or delay the performance by either Party of its respective obligations hereunder.</td></tr></table></div>
    <div class="content" style="margin-top: 30px;"><p><span class="bold">Article 9:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Indemnification</span></p><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 40px; vertical-align: top;">9.1</td><td style="text-align: justify;">The Company agrees to defend, indemnify and hold harmless the Vendor, from any and all third party lawsuits, actions, claims, damages, liabilities, costs and expenses, including reasonable attorney's fees, court costs and other legal expenses, through all levels of appeal arising out of or related to the Motor Vehicle.</td></tr></table></div>
    <div class="content" style="margin-top: 30px;"><p><span class="bold">Article 10:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Representations and Warranties</span></p><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 40px; vertical-align: top;">10.1</td><td style="text-align: justify;">Representations and Warranties. Each Party makes the following representations and warranties that:</td></tr></table><table style="width: 100%; border-collapse: collapse; margin-top: 10px; margin-left: 40px;"><tr><td style="width: 30px; vertical-align: top;">i)</td><td style="text-align: justify; padding-right: 40px;">The Party has the full legal right, title, interest, power and authority to enter into this Agreement and to perform its legal obligations hereunder, and has taken all necessary action to authorize the execution and delivery of this Agreement and the performance of its obligations hereunder. This Agreement has been duly executed and delivered on behalf of the Party, and constitutes a legal, valid, binding obligation, enforceable against the Party in accordance with its terms; and</td></tr><tr style="height: 10px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">ii)</td><td style="text-align: justify; padding-right: 40px;">To the best of the Party's knowledge and belief, the execution and delivery of this Agreement and the performance of the Party's obligations hereunder do not conflict with or violate any requirement of applicable laws or regulations and do not conflict with, or constitute a default under, any contractual obligation of the Party.</td></tr></table></div>
    <div style="page-break-before: always; height: 50px;"></div>
    <div class="content"><p><span class="bold">Article 11:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Miscellaneous Provisions</span></p><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 40px; vertical-align: top;">11.1</td><td style="text-align: justify;">This Agreement shall be executed in (two) counterparts, one of each which shall both be deemed to be an original and all of which together shall be deemed to be one and the same agreement.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">11.2</td><td style="text-align: justify;">The headings to the several sections hereof are not part of this Agreement, but are included merely for convenience of reference and shall not affect its meaning or interpretation.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">11.3</td><td style="text-align: justify;">All notices, hereunder shall be in writing and shall be hand delivered, or sent by express delivery service with confirmation of receipt, or sent by registered or certified mail, return receipt requested, postage prepaid, in each case to the respective address as indicated at the head of this Agreement. Any such notice shall be deemed to have been given when received. Should either party change its address it shall give the other party written notice.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">11.4</td><td style="text-align: justify;">This Agreement shall not, and neither shall in any manner be deemed to constitute a partnership between the Parties; nor shall the Company have any right or authority to assume, create or incur any liability or obligation of any kind against, in the name of, or on behalf of, the Vendor.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">11.5</td><td style="text-align: justify;">All words, phrases and terms, unless explicitly defined in this Agreement shall have their ordinary meaning in common commercial usage. All singular forms as used in this Agreement shall be understood to represent the plural form with equal force and all plural forms as used in this Agreement shall be understood to represent the singular form with equal force.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">11.6</td><td style="text-align: justify;">Any amendments, supplements or modifications to this Agreement shall only be binding when executed in writing and duly signed by both Parties.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">11.7</td><td style="text-align: justify;">Any / all costs arising out of this Agreement, including but not limited to stamp duty, registration fees etc. shall be borne by the Company.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">11.8</td><td style="text-align: justify;">In the event that any provision of this Agreement becomes or is declared by a court of competent jurisdiction or for any other reason to be illegal, unenforceable, invalid or void, this Agreement shall continue in full force and effect to the fullest extent permitted by law without said provision, and the Parties shall amend the Agreement to the extent feasible to lawfully include the substance of the excluded term to, as fully as possible, realize the intent of the Parties and their commercial bargain.</td></tr></table></div>
    <div class="content" style="margin-top: 40px;"><p><span class="bold">Article 12:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Governing Law and Jurisdiction</span></p></div>
    <div style="page-break-before: always; height: 50px;"></div>
    <div class="content"><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 50px; vertical-align: top;">12.1</td><td style="text-align: justify;">This Agreement shall be governed by and construed in accordance with the laws of the Islamic Republic of Pakistan.</td></tr><tr style="height: 15px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">12.2</td><td style="text-align: justify;">The competent Courts of law at Karachi– Pakistan shall have exclusive jurisdiction to settle any claims and/or dispute arising out of this Agreement or any acts done in pursuance thereof, regardless of the location of place of business or the place where work is to be performed.</td></tr></table></div>
    <div class="content" style="margin-top: 40px;"><p class="bold">WITNESSES:</p><p>IN WITNESS THEREOF, this Agreement is signed by duly authorized representatives of the Parties at Karachi - Pakistan on the date above written.</p></div>
    <div style="margin-top: 80px;"><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 50%; text-align: left;">__________________________<br><span class="bold">Vendor</span></td><td style="width: 50%; text-align: right;">__________________________<br><span class="bold">Company</span></td></tr></table></div>
    <div style="margin-top: 60px;"><table style="width: 100%; border-collapse: collapse;"><tr><td style="width: 50%; text-align: left;"><span class="bold">Witnesses:</span></td><td style="width: 50%; text-align: left;"><span class="bold">Witnesses:</span></td></tr><tr style="height: 40px;"><td></td><td></td></tr><tr><td style="vertical-align: top;">1. __________________________<br><br>Name: <span class="underline-box" style="min-width: 180px;">&nbsp;</span><br><br>CNIC: <span class="underline-box" style="min-width: 180px;">&nbsp;</span><br><br>Date: <span class="underline-box" style="min-width: 180px;">&nbsp;</span></td><td style="vertical-align: top;">2. __________________________<br><br>Name: <span class="underline-box" style="min-width: 180px;">&nbsp;</span><br><br>CNIC: <span class="underline-box" style="min-width: 180px;">&nbsp;</span><br><br>Date: <span class="underline-box" style="min-width: 180px;">&nbsp;</span></td></tr></table></div>
</body>
</html>
'''

# ========== VENDOR AGREEMENT TEMPLATE (unchanged) ==========
VENDOR_AGREEMENT_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <style>
        @page { size: A4; margin: 1.5cm; }
        body { font-family: 'Times New Roman', serif; line-height: 1.6; padding: 20px; margin-top: 220px; color: #000; }
        .header { text-align: center; font-weight: bold; font-size: 20pt; text-decoration: underline; margin-bottom: 30px; }
        .text { text-align: justify; font-size: 12pt; margin-bottom: 15px; }
        .clause { margin-bottom: 15px; text-align: justify; font-size: 12pt; }
        .underline { font-weight: bold; border-bottom: 1px solid #000; padding: 0 5px; }
        .page-break { page-break-before: always; padding-top: 50px; }
        .signature-table { width: 100%; margin-top: 50px; }
        .signature-table td { width: 50%; vertical-align: top; }
        @media print { .no-print { display: none; } }
    </style>
</head>
<body>
    <div class="no-print" style="text-align: center; margin-bottom: 20px;"><button onclick="window.print()" style="padding: 10px 20px; background: #FFB800; color: black; font-weight: bold; border: none; cursor: pointer;">Print PDF</button></div>
    <div class="header">Rent Agreement</div>
    <div class="text">This agreement is entered into at Karachi, Pakistan on this the <span class="underline">{{ day_str }}</span> day of <span class="underline">{{ month_str }}</span> <span class="underline">{{ year_str }}</span></div>
    <div style="text-align:center; font-weight:bold; margin:15px 0;">By and Between</div>
    <div class="text"><strong>ELITE VEHICLE SOLUTION</strong> through its Director <strong>Ms. Shahzreah Husain</strong>, holding CNIC NO. 42301-9857415-2, having its Corporate Office Address: Office 213, Office Wing, Park Towers, Block-5, Clifton, Karachi, (hereinafter referred to as the "LESSEE") which expression wherever the context so permit shall mean and include his heirs, successors, administrators, legal representative, executors and assigns of the FIRST PART;</div>
    <div style="text-align:center; font-weight:bold; margin:15px 0;">And</div>
    <div class="text"><strong>{{ investor.name }}</strong>, s/o <strong>{{ investor.father_name or '________________' }}</strong> holding CNIC NO. <strong>{{ investor.cnic or '________________' }}</strong> resident of <strong>{{ investor.address or '________________' }}</strong> Karachi (hereinafter referred to as the "LESSOR") which expression wherever the context so permit shall mean and include his heirs, successors, administrators, legal representative, executors and assigns of the SECOND PART.</div>
    <div class="text">The Lessor and the Lessee may be referred to individually as "Party" and/or collectively as "Parties".</div>
    <div class="text"><strong>Whereas</strong> the Lessor is the lawful owner of Motor Vehicle having Model No. <span class="underline">{{ investor.car_model or '________' }}</span>; Colour <span class="underline">{{ investor.color or '________' }}</span>; Engine <span class="underline">{{ investor.engine_no or '________' }}</span> / Chassis No. <span class="underline">{{ investor.chassis_no or '________' }}</span>; Registration No. <span class="underline">{{ investor.reg_no or '________' }}</span>, Meter reading <span class="underline">{{ investor.meter_reading or '________' }}</span> KM (at the time of this Agreement) being <span class="underline">{{ investor.color or '________' }}</span> Colour, (here in after referred to as the "VEHICLE");</div>
    <div class="text">And whereas the Lessor is desirous of leasing / renting the Vehicle to the Lessee;</div>
    <div class="text">And whereas the Lessee is desirous of hiring the Vehicle on lease / rent from the Lessor on such terms and conditions as stated herein.</div>
    <div class="clause">1. The Lessor hereby undertakes that he is the complete sole and lawful owner of the Vehicle.</div>
    <div class="clause">2. That the Lessor hereby undertakes the said Vehicle was lawfully purchased by him on <span class="underline">{{ investor.purchase_date or '___________' }}</span> and that he holds all requisite registration and document titles of the Vehicle.</div>
    <div class="clause">3. That the Lessor hereby undertakes no third person / party has any lien or claim on the Vehicle, nor is there any mortgage or other charge on the Vehicle.</div>
    <div class="clause">4. That the Lessor hereby undertakes that all proper comprehensive insurance has been purchased for the duration period of this Agreement, and that Trakker Security has been installed and paid-up.</div>
    <div class="clause">5. That the lease / rent amount of the Vehicle shall be <strong>Rs. {{ investor.monthly_rent or '_______' }}/-</strong> (Rupees <span class="underline">________________</span> Only) per (Gregorian) calendar month, which shall be payable by or before the 20th day of each month by the Lessee to the Lessor.</div>
    <div class="clause">6. That delivery of the Vehicle along with two (2) sets of keys have been handed over by the Lessor to the Lessee at the time of signing this Agreement.</div>
    <div class="clause">7. That the Lessee shall be permitted to use the Vehicle in any manner which is not in derogation of law. The Lessee is permitted to further rent / lease the Vehicle to any third person or persons at such rates / charges as the Lessee may deem appropriate, and the Lessor shall have no claim towards the same. The lease / rent amount stated in Clause 2 of this Agreement is full and final payment the Lessee is obligated to pay the Lessor.</div>
    <div class="clause">8. The in the event any car repair for the Vehicle for any reason whatsoever is required, the Lessee may inform the Lessor of the same, and all costs involved shall be paid by the Lessor. Payments for the repairs shall be made by the Lessor, but shall be made promptly so as to ensure the Vehicle is not restricted from being used by the Lessee or any other person permitted by the Lessee to use the Vehicle. All formalities, if any, as may be required for usage of insurance for repairs or any other work on the Vehicle shall be the sole responsibility of the Lessor, who shall ensure the same is carried out with proper diligence and in a timely manner in order not to disrupt the Lessee's (or any third party's) use of the Vehicle.</div>
    <div class="clause">9. That payment of all taxes / fees etc. on the Vehicle shall remain the sole responsibility and liability of the Lessor.</div>
    <div class="clause">10. That the validity of this Agreement is eleven (11) months, commencing on <span class="underline">{{ day_str }} {{ month_str }} 2022</span> and ending on <span class="underline">__________ 2023</span>. The Parties may by mutual consent in writing extend this Agreement.</div>
    <div class="clause">11. The Lessee shall keep the Vehicle in a good working condition and shall make their best endeavours to ensure it remains roadworthy.</div>
    <div class="page-break"></div>
    <div class="clause">12. That the Lessor shall not interfere with Lessee's use of the Vehicle for the duration period of this Agreement.</div>
    <div class="clause">13. That the Lessor hereby indemnifies the Lessee against any / all claims by any third party against the Vehicle. The Lessor further agrees to defend, indemnify and hold harmless the Lessee, from any and all third party lawsuits, actions, claims, damages, liabilities, costs and expenses, including reasonable attorney's fees, court costs and other legal expenses, through all levels of appeal arising out of or related to the Vehicle.</div>
    <div class="clause">14. That this Agreement may be terminated if:</div>
    <div style="margin-left: 40px;"><div class="clause">i. Either Party wishes to discontinue with their obligations under this Agreement, in which case such Party shall give the other Party thirty (30) days' notice, after which this Agreement will automatically terminate. This will not absolve either of the Parties from their obligations under this Agreement until the thirty (30) day period is reached;</div><div class="clause">ii. Either Party breaches any covenant of this Agreement, in which the case the other (non-breaching) Party shall have the option to continue or immediately terminate this Agreement;</div><div class="clause">iii. If both Parties by mutual consent agree to terminate this Agreement.</div></div>
    <div class="clause">15. That in the event of a force majeure (act of God beyond the control of either Party), if such force majeure makes it impossible or highly unreasonable to continue with the terms stated in the Agreement for a continual period of fifteen (15) days, or unless the Parties agree otherwise by mutual consent this Agreement may be terminated. In event of a force majeure, the Party seeking the same shall inform the other Party in writing within three (3) days of the said force majeure occurring.</div>
    <div class="clause">16. That the Lessor shall not sell the Vehicle to any third person during the Agreement period.</div>
    <div class="clause">17. That this Agreement shall be executed in (two) counterparts, one of each which shall both be deemed to be an original and all of which together shall be deemed to be one and the same agreement.</div>
    <div class="clause">18. That Agreement shall not, and neither shall in any manner be deemed to constitute a partnership between the Parties; nor shall either Party have any right or authority to assume, create or incur any liability or obligation of any kind against, in the name of, or on behalf of, the other Party.</div>
    <div class="clause">19. That each Party shall be responsible for payment of their own income tax etc. arising from the outcome of this Agreement.</div>
    <div class="clause">20. That words, phrases and terms, unless explicitly defined in this Agreement shall have their ordinary meaning in common commercial usage. All singular forms as used in this Agreement shall be understood to represent the plural form with equal force and all plural forms as used in this Agreement shall be understood to represent the singular form with equal force.</div>
    <div class="clause">21. That amendments, supplements or modifications to this Agreement shall only be binding when executed in writing and duly signed by both Parties.</div>
    <div class="clause">22. That Agreement shall be governed by and construed in accordance with the laws of the Islamic Republic of Pakistan, and the competent Courts of law at Karachi – Pakistan shall have jurisdiction over the matter.</div>
    <div class="text" style="margin-top: 30px; font-weight: bold;">IN WITNESS THEREOF, this Agreement is signed by duly authorized representatives of the Parties at Karachi - Pakistan on the date above written.</div>
    <table class="signature-table"><tr><td>_________________<br><strong>Lessee</strong><br><br><strong>Witnesses:</strong><br><br>1. _________________<br>Name:<br>CNIC:<br>Date:</td><td>_________________<br><strong>Lessor</strong><br><br><strong>Witnesses:</strong><br><br>2. _________________<br>Name:<br>CNIC:<br>Date:</td></tr></table>
</body>
</html>
'''

# ========== INVESTOR INVOICE TEMPLATE (unchanged) ==========
INVESTOR_INVOICE_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
        @page { size: A4; margin: 0; }
        body { font-family: 'Inter', sans-serif; margin: 0; padding: 0; color: #1a1a1a; }
        .invoice-container { padding: 40px; }
        .accent-bar { height: 8px; background: #1e3c72; width: 100%; }
        .header { display: flex; justify-content: space-between; border-bottom: 2px solid #eee; padding-bottom: 20px; margin-bottom: 30px; }
        .company-info h1 { margin: 0; color: #1e3c72; font-size: 22pt; text-transform: uppercase; }
        .company-info p { margin: 3px 0; font-size: 9pt; color: #555; }
        .invoice-meta { text-align: right; }
        .invoice-meta h2 { margin: 0; font-size: 24pt; color: #ddd; letter-spacing: 2px; }
        .meta-box { display: inline-block; background: #f8f9fa; padding: 10px; border-radius: 5px; margin-top: 10px; text-align: left; border: 1px solid #eee; }
        .meta-box div { font-size: 9pt; margin-bottom: 2px; }
        .bill-to { margin-bottom: 30px; }
        .bill-to-label { font-size: 9pt; font-weight: bold; color: #1e3c72; text-transform: uppercase; margin-bottom: 5px; }
        .bill-to-name { font-size: 13pt; font-weight: bold; border-left: 4px solid #1e3c72; padding-left: 15px; }
        .main-table { width: 100%; border-collapse: collapse; margin-top: 10px; }
        .main-table th { background: #1e3c72; color: white; padding: 12px 8px; font-size: 8.5pt; text-transform: uppercase; text-align: center; }
        .main-table td { padding: 12px 8px; border-bottom: 1px solid #eee; font-size: 9pt; text-align: center; }
        .main-table .desc-col { text-align: left; }
        .bottom-section { margin-top: 30px; display: flex; justify-content: space-between; align-items: flex-start; }
        .bank-info { width: 45%; padding: 15px; background: #f9f9f9; border-left: 4px solid #1e3c72; border-radius: 4px; }
        .bank-info h3 { margin: 0 0 10px 0; font-size: 10pt; color: #1e3c72; text-transform: uppercase; }
        .bank-row { font-size: 8.5pt; margin-bottom: 5px; display: flex; }
        .bank-label { width: 110px; font-weight: 600; color: #555; }
        .bank-value { color: #000; font-family: 'Courier New', Courier, monospace; font-weight: 600; }
        .totals-section { width: 45%; }
        .totals-table { width: 100%; border-collapse: collapse; border: 1px solid #eee; }
        .totals-table td { padding: 10px; font-size: 10pt; }
        .grand-total { background: #1e3c72; color: white; font-weight: bold; font-size: 11pt !important; }
        .footer { margin-top: 60px; text-align: center; font-size: 8pt; color: #888; border-top: 1px solid #eee; padding-top: 15px; }
        @media print { .no-print { display: none; } }
    </style>
</head>
<body>
    <div class="accent-bar"></div>
    <div class="no-print" style="text-align: center; padding: 15px; background: #f4f4f4;"><button onclick="window.print()" style="padding: 10px 20px; background: #1e3c72; color: white; border: none; cursor: pointer; border-radius: 4px; font-weight: bold;">PRINT INVESTOR INVOICE</button></div>
    <div class="invoice-container">
        <div class="header"><div class="company-info"><h1>ELITE VEHICLE SOLUTION</h1><p>Office # 118, 1st Floor, Office Wing, Park Towers,<br>Block 5, Clifton, Karachi. | Phone: 021-35290310<br><strong>NTN: 3006294-2</strong></p></div><div class="invoice-meta"><h2>INVESTOR INVOICE</h2><div class="meta-box"><div><strong>Inv-ID:</strong> EVS-INV-{{ investor.id + 100 }}</div><div><strong>Date:</strong> {{ current_date }}</div><div><strong>Type:</strong> Investment Return</div></div></div></div>
        <div class="bill-to"><div class="bill-to-label">Investor Details:</div><div class="bill-to-name">{{ investor.name }}</div><div style="font-size: 9pt; color: #666; padding-left: 20px; margin-top: 5px;">{{ investor.address or 'Karachi, Pakistan' }}</div></div>
        <table class="main-table"><thead><tr><th>S.No</th><th style="width: 20%;">Period</th><th>Vehicle</th><th>Model</th><th>Registration</th><th>Duration</th><th>Monthly Profit</th><th style="text-align: right;">Total Return</th></tr></thead><tbody>{% for v in vehicles %}<tr><td>{{ loop.index }}</td><td style="font-size: 8pt;">{{ start_date }} - {{ end_date }}</td><td class="desc-col"><strong>{{ v.company_name or 'Honda' }}</strong></td><td>{{ v.car_model }}</td><td><span style="background: #f0f0f0; padding: 2px 5px; border-radius: 3px; font-family: monospace;">{{ v.reg_no }}</span></td><td>30 Days</td><td>{{ "{:,.0f}".format(v.monthly_rent) }}</td><td style="text-align: right; font-weight: 600;">{{ "{:,.0f}".format(v.monthly_rent) }}</td></tr>{% endfor %}</tbody></table>
        <div class="bottom-section"><div class="bank-info"><h3>Bank Payment Details</h3><div class="bank-row"><span class="bank-label">Bank:</span><span class="bank-value">Habib Bank Ltd</span></div><div class="bank-row"><span class="bank-label">A/C Title:</span><span class="bank-value">ELITE VEHICLE SOLUTION</span></div><div class="bank-row"><span class="bank-label">Account #:</span><span class="bank-value">24417000595901</span></div><div class="bank-row"><span class="bank-label">IBAN:</span><span class="bank-value" style="font-size: 7.5pt;">PK40HABB0024417000595901</span></div></div><div class="totals-section"><table class="totals-table"><tr><td>Gross Profit Share</td><td style="text-align: right;">{{ "{:,.0f}".format(total_rent) }}</td></tr><tr class="grand-total"><td>NET PAYABLE</td><td style="text-align: right;">PKR {{ "{:,.0f}".format(total_rent) }}</td></tr></table></div></div>
        <div style="clear: both;"></div><div class="footer"><p>This is a computer-generated statement for investment returns. For any queries, contact accounts at 021-35290310.<br><strong>ELITE VEHICLE SOLUTION</strong> - Partnering in Progress.</p></div>
    </div>
</body>
</html>
'''

# ========== COMPANY INVOICE TEMPLATE (unchanged) ==========
COMPANY_INVOICE_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
        @page { size: A4; margin: 0; }
        body { font-family: 'Inter', sans-serif; margin: 0; padding: 0; color: #1a1a1a; }
        .invoice-container { padding: 40px; }
        .accent-bar { height: 8px; background: #0d6efd; width: 100%; }
        .header { display: flex; justify-content: space-between; border-bottom: 2px solid #eee; padding-bottom: 20px; margin-bottom: 30px; }
        .company-info h1 { margin: 0; color: #0d6efd; font-size: 22pt; text-transform: uppercase; }
        .company-info p { margin: 3px 0; font-size: 9pt; color: #555; }
        .invoice-meta { text-align: right; }
        .invoice-meta h2 { margin: 0; font-size: 28pt; color: #ddd; }
        .meta-box { display: inline-block; background: #f8f9fa; padding: 10px; border-radius: 5px; margin-top: 10px; text-align: left; border: 1px solid #eee; }
        .meta-box div { font-size: 9pt; margin-bottom: 2px; }
        .bill-to { margin-bottom: 30px; }
        .bill-to-label { font-size: 9pt; font-weight: bold; color: #0d6efd; text-transform: uppercase; margin-bottom: 5px; }
        .bill-to-name { font-size: 13pt; font-weight: bold; border-left: 4px solid #0d6efd; padding-left: 15px; }
        .main-table { width: 100%; border-collapse: collapse; margin-top: 10px; }
        .main-table th { background: #0d6efd; color: white; padding: 12px 8px; font-size: 8.5pt; text-transform: uppercase; text-align: center; }
        .main-table td { padding: 12px 8px; border-bottom: 1px solid #eee; font-size: 9pt; text-align: center; }
        .main-table .desc-col { text-align: left; }
        .summary-wrapper { margin-top: 25px; display: flex; justify-content: space-between; align-items: flex-start; }
        .bank-details-box { width: 45%; padding: 15px; background: #fcfcfc; border: 1px solid #eee; border-radius: 5px; }
        .bank-details-box h3 { margin: 0 0 10px 0; font-size: 9pt; color: #0d6efd; text-transform: uppercase; border-bottom: 1px solid #0d6efd; display: inline-block; padding-bottom: 2px; }
        .bank-row { font-size: 8.5pt; margin-bottom: 4px; display: flex; }
        .bank-label { width: 100px; font-weight: bold; color: #666; }
        .bank-value { color: #000; font-family: 'Courier New', Courier, monospace; font-weight: 600; }
        .totals-section { width: 40%; }
        .totals-table { width: 100%; border-collapse: collapse; border: 1px solid #eee; }
        .totals-table td { padding: 10px; font-size: 10pt; }
        .grand-total { background: #0d6efd; color: white; font-weight: bold; font-size: 11pt !important; }
        .footer { margin-top: 80px; text-align: center; font-size: 8pt; color: #888; border-top: 1px solid #eee; padding-top: 15px; }
        @media print { .no-print { display: none; } }
    </style>
</head>
<body>
    <div class="accent-bar"></div>
    <div class="no-print" style="text-align: center; padding: 15px; background: #f4f4f4;"><button onclick="window.print()" style="padding: 10px 20px; background: #0d6efd; color: white; border: none; cursor: pointer; border-radius: 4px; font-weight: bold;">PRINT COMPANY INVOICE</button></div>
    <div class="invoice-container">
        <div class="header"><div class="company-info"><h1>ELITE VEHICLE SOLUTION</h1><p>Office # 118, 1st Floor, Office Wing, Park Towers,<br>Block 5, Clifton, Karachi. | Phone: 021-35290310<br><strong>NTN: 3006294-2</strong></p></div><div class="invoice-meta"><h2>INVOICE</h2><div class="meta-box"><div><strong>Invoice #:</strong> EVS-CORP-{{ company.id + 100 }}</div><div><strong>Date:</strong> {{ current_date }}</div><div><strong>Status:</strong> Generated</div></div></div></div>
        <div class="bill-to"><div class="bill-to-label">Bill To (Company):</div><div class="bill-to-name">{{ company.name }}</div><div style="font-size: 9pt; color: #666; padding-left: 20px; margin-top: 5px;">{{ company.address or 'Karachi, Pakistan' }}</div></div>
        <table class="main-table"><thead><tr><th>S.No</th><th style="width: 20%;">Billing Period</th><th>Make</th><th>Model</th><th>Registration</th><th>Rent Type</th><th style="text-align: right;">Amount</th></tr></thead><tbody>{% for v in vehicles %}<tr><td>{{ loop.index }}</td><td style="font-size: 8pt;">{{ start_date }} - {{ end_date }}</td><td class="desc-col"><strong>{{ v.make }}</strong></td><td>{{ v.variant }}</td><td><span style="background: #f0f0f0; padding: 2px 5px; border-radius: 3px; font-family: monospace;">{{ v.reg }}</span></td><td>Monthly Rental</td><td style="text-align: right; font-weight: 600;">{{ "{:,.0f}".format(v.monthly_rent_from_company) }}</td></tr>{% endfor %}</tbody></table>
        <div class="summary-wrapper"><div class="bank-details-box"><h3>Payment Instructions</h3><div class="bank-row"><span class="bank-label">Bank Name:</span><span class="bank-value">Habib Bank Ltd</span></div><div class="bank-row"><span class="bank-label">A/C Title:</span><span class="bank-value">ELITE VEHICLE SOLUTION</span></div><div class="bank-row"><span class="bank-label">A/C Number:</span><span class="bank-value">24417000595901</span></div><div class="bank-row"><span class="bank-label">IBAN:</span><span class="bank-value" style="font-size: 8pt;">PK40HABB0024417000595901</span></div></div><div class="totals-section"><table class="totals-table"><tr><td>Gross Total</td><td style="text-align: right;">{{ "{:,.0f}".format(total_revenue) }}</td></tr><tr class="grand-total"><td>NET PAYABLE (PKR)</td><td style="text-align: right;">{{ "{:,.0f}".format(total_revenue) }}</td></tr></table></div></div>
        <div style="clear: both;"></div><div class="footer"><p>Computer generated corporate invoice. Please make payments in favor of <strong>ELITE VEHICLE SOLUTION</strong>.<br>Thank you for your business!</p></div>
    </div>
</body>
</html>
'''

# ========== DATABASE SETUP ==========
def init_db():
    print("Initializing ELITE VEHICLE SOLUTION database...")
    if os.path.exists(DB):
        try: os.remove(DB)
        except: pass
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    cursor.execute('''CREATE TABLE investors (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, father_name TEXT, email TEXT, phone TEXT, address TEXT, cnic TEXT, agreement_start TEXT, agreement_end TEXT, witness_1_name TEXT, witness_1_cnic TEXT, witness_2_name TEXT, witness_2_cnic TEXT, bank_details TEXT, monthly_payment_rate REAL DEFAULT 75000.0, status TEXT DEFAULT 'Active', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    cursor.execute('''CREATE TABLE companies (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, contact_person TEXT, manager_cnic TEXT, email TEXT, phone TEXT, address TEXT, billing_address TEXT, effective_date TEXT, termination_date TEXT, witness_1_name TEXT, witness_1_cnic TEXT, witness_2_name TEXT, witness_2_cnic TEXT, ntn TEXT, payment_terms TEXT DEFAULT 'Net 30', status TEXT DEFAULT 'Active', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    cursor.execute('''CREATE TABLE vehicles (id INTEGER PRIMARY KEY AUTOINCREMENT, reg TEXT UNIQUE NOT NULL, variant TEXT NOT NULL, model TEXT, year INTEGER, color TEXT, engine_no TEXT, chassis_no TEXT, meter_reading INTEGER, investor_id INTEGER, company_id INTEGER, monthly_rent_from_company REAL, monthly_pay_to_investor REAL, status TEXT DEFAULT 'Available', onboarded_by TEXT, deployed_to TEXT, rent_stopped_date DATE, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (investor_id) REFERENCES investors (id), FOREIGN KEY (company_id) REFERENCES companies (id))''')
    cursor.execute('''CREATE TABLE short_term_rentals (id INTEGER PRIMARY KEY AUTOINCREMENT, vehicle_id INTEGER NOT NULL, client_name TEXT NOT NULL, booker_name TEXT, start_date DATE NOT NULL, end_date DATE NOT NULL, per_day_rate REAL, duration_days INTEGER, total_amount REAL, fuel_expense REAL DEFAULT 0, investor_cost REAL, driver_cost REAL DEFAULT 0, maintenance_percentage REAL DEFAULT 0, profit REAL, agent_id INTEGER, agent_commission REAL, status TEXT DEFAULT 'Active', driver_name TEXT, notes TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (vehicle_id) REFERENCES vehicles (id), FOREIGN KEY (agent_id) REFERENCES agents (id))''')
    cursor.execute('''CREATE TABLE agents (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, phone TEXT, email TEXT, commission_percentage REAL DEFAULT 20.0, status TEXT DEFAULT 'Active', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    cursor.execute('''CREATE TABLE investor_payments (id INTEGER PRIMARY KEY AUTOINCREMENT, investor_id INTEGER NOT NULL, vehicle_id INTEGER, amount REAL NOT NULL, payment_date DATE NOT NULL, cheque_no TEXT, description TEXT, month_year TEXT, status TEXT DEFAULT 'Pending', payment_method TEXT DEFAULT 'Cheque', notes TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (investor_id) REFERENCES investors (id), FOREIGN KEY (vehicle_id) REFERENCES vehicles (id))''')
    cursor.execute('''CREATE TABLE agent_commissions (id INTEGER PRIMARY KEY AUTOINCREMENT, agent_id INTEGER NOT NULL, rental_id INTEGER, amount REAL NOT NULL, commission_percentage REAL DEFAULT 20.0, payment_date DATE, status TEXT DEFAULT 'Pending', notes TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (agent_id) REFERENCES agents (id))''')
    cursor.execute('''CREATE TABLE maintenance (id INTEGER PRIMARY KEY AUTOINCREMENT, vehicle_id INTEGER NOT NULL, description TEXT NOT NULL, workshop TEXT, amount REAL DEFAULT 0, maintenance_date DATE, current_mileage INTEGER, next_due_date DATE, status TEXT DEFAULT 'Completed', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (vehicle_id) REFERENCES vehicles (id))''')
    # New tables for proposal
    cursor.execute('''CREATE TABLE monthly_vehicle_status (id INTEGER PRIMARY KEY AUTOINCREMENT, vehicle_id INTEGER NOT NULL, month_year TEXT NOT NULL, running_days INTEGER DEFAULT 0, workshop_days INTEGER DEFAULT 0, idle_days INTEGER DEFAULT 0, vendor_gross REAL DEFAULT 0, investor_gross REAL DEFAULT 0, vendor_net REAL DEFAULT 0, investor_net REAL DEFAULT 0, company_gross_profit REAL DEFAULT 0, company_net_profit REAL DEFAULT 0, notes TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (vehicle_id) REFERENCES vehicles (id), UNIQUE(vehicle_id, month_year))''')
    cursor.execute('''CREATE TABLE deductions (id INTEGER PRIMARY KEY AUTOINCREMENT, vehicle_id INTEGER NOT NULL, party_type TEXT NOT NULL, amount REAL NOT NULL, description TEXT, deduction_date DATE, month_year TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (vehicle_id) REFERENCES vehicles (id))''')
    try: cursor.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'admin', 'Admin')")
    except: pass
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

def generate_sample_data():
    print("\nGenerating sample data...")
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM vehicles")
    if cursor.fetchone()[0] > 0:
        print("Data already exists. Skipping.")
        conn.close()
        return
    investors = [('Irfan AGHA', 'Irfan AGHA', 'irfan@example.com', '+92-300-111-1111', 'Karachi', '42301-1234567-8', 'HBL Account', 100000.0),
                 ('Ramzan Ali', 'Ramzan Ali', 'ramzan@example.com', '+92-300-222-2222', 'Karachi', '42301-2345678-9', 'MCB Account', 95000.0),
                 ('Anthony', 'Anthony', 'anthony@example.com', '+92-300-333-3333', 'Karachi', '42301-3456789-0', 'UBL Account', 80000.0),
                 ('Muhammad Rafiq', 'Muhammad Rafiq', 'rafiq@example.com', '+92-300-444-4444', 'Karachi', '42301-4567890-1', 'ABL Account', 85000.0)]
    cursor.executemany('INSERT INTO investors (name, father_name, email, phone, address, cnic, bank_details, monthly_payment_rate) VALUES (?,?,?,?,?,?,?,?)', investors)
    cursor.execute("SELECT id FROM investors")
    investor_ids = [r[0] for r in cursor.fetchall()]
    companies = [('Magento', 'John Smith', 'john@magento.com', '+92-300-666-6666', 'Karachi', 'Karachi', 'TIN-001'),
                 ('GCS', 'Sarah Khan', 'sarah@gcs.com', '+92-300-777-7777', 'Lahore', 'Lahore', 'TIN-002'),
                 ('Umair', 'Ali Ahmed', 'ali@umair.com', '+92-300-888-8888', 'Islamabad', 'Islamabad', 'TIN-003'),
                 ('Kapec', 'Fatima Raza', 'fatima@kapec.com', '+92-300-999-9999', 'Rawalpindi', 'Rawalpindi', 'TIN-004')]
    cursor.executemany('INSERT INTO companies (name, contact_person, email, phone, address, billing_address, ntn) VALUES (?,?,?,?,?,?,?)', companies)
    cursor.execute("SELECT id FROM companies")
    company_ids = [r[0] for r in cursor.fetchall()]
    vehicles = [('BRG-522', 'Honda Civic', 'Civic', 2019, 'White', investor_ids[0], company_ids[0], 125000, 100000, 'Deployed', 'Saqib', 'Farhan', None),
                ('BWB-513', 'Toyota Corolla Altis X', 'Corolla Altis X', 2022, 'Black', investor_ids[0], company_ids[1], 120000, 95000, 'Deployed', 'Saqib', 'Farhan', None),
                ('BXU-846', 'Suzuki Alto AGS', 'Alto AGS', 2022, 'Red', investor_ids[0], company_ids[2], 65000, 60000, 'Available', 'Saqib', 'Tariq', None),
                ('BST-609', 'Suzuki Alto AGS', 'Alto AGS', 2021, 'Silver', investor_ids[1], company_ids[3], 65000, 50000, 'Deployed', 'Saqib', 'Farhan', None)]
    cursor.executemany('INSERT INTO vehicles (reg, variant, model, year, color, investor_id, company_id, monthly_rent_from_company, monthly_pay_to_investor, status, onboarded_by, deployed_to, rent_stopped_date) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)', vehicles)
    agents = [('Farhan', '+92-300-111-2222', 'farhan@elitevehicle.com', 20.0), ('Tariq', '+92-300-222-3333', 'tariq@elitevehicle.com', 20.0), ('Shahzaib', '+92-300-333-4444', 'shahzaib@elitevehicle.com', 20.0)]
    cursor.executemany('INSERT INTO agents (name, phone, email, commission_percentage) VALUES (?,?,?,?)', agents)
    conn.commit()
    conn.close()
    print("Sample data generated.")

init_db()
generate_sample_data()

# ========== HELPER FUNCTIONS ==========
def get_db_connection():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def logged():
    return 'user' in session

def render_with_base(title, content):
    return render_template_string(BASE_TEMPLATE, title=title, content=content, session=session, request=request)

def days_in_month(year, month):
    return calendar.monthrange(year, month)[1]

# ========== AUTHENTICATION ==========
@app.route('/', methods=['GET','POST'])
def login():
    if logged(): return redirect('/dashboard')
    if request.method == 'POST':
        username = request.form.get('username','').strip()
        password = request.form.get('password','').strip()
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username,password)).fetchone()
        conn.close()
        if user:
            session['user'] = user['username']
            session['role'] = user['role']
            session['user_id'] = user['id']
            return redirect('/dashboard')
        else:
            return render_template_string(LOGIN_PAGE, error="Invalid credentials. Try admin/admin")
    return render_template_string(LOGIN_PAGE)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# ========== DASHBOARD ==========
@app.route('/dashboard')
def dashboard():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    total_vehicles = conn.execute('SELECT COUNT(*) FROM vehicles').fetchone()[0]
    active_investors = conn.execute("SELECT COUNT(*) FROM investors WHERE status='Active'").fetchone()[0]
    active_companies = conn.execute("SELECT COUNT(*) FROM companies WHERE status='Active'").fetchone()[0]
    total_running_days = conn.execute("SELECT COALESCE(SUM(running_days),0) FROM monthly_vehicle_status").fetchone()[0]
    total_workshop_days = conn.execute("SELECT COALESCE(SUM(workshop_days),0) FROM monthly_vehicle_status").fetchone()[0]
    total_idle_days = conn.execute("SELECT COALESCE(SUM(idle_days),0) FROM monthly_vehicle_status").fetchone()[0]
    pending_deductions = conn.execute("SELECT COUNT(*) FROM deductions").fetchone()[0]
    company_gross = conn.execute("SELECT COALESCE(SUM(company_gross_profit),0) FROM monthly_vehicle_status").fetchone()[0]
    conn.close()
    dashboard_content = f'''
    <div class="container-fluid px-4 py-3">
        <div class="d-flex justify-content-between align-items-center mb-4 pb-3 border-bottom">
            <div><h3 class="fw-bold text-dark mb-0">Operations Dashboard</h3><p class="text-secondary mb-0 small">Real-time fleet performance</p></div>
            <div class="text-end"><div class="p-2 bg-white rounded shadow-sm border small fw-bold"><i class="bi bi-calendar3 me-2 text-primary"></i>{date.today().strftime('%A, %B %d, %Y')}</div></div>
        </div>
        <div class="row g-4 mb-5">
            <div class="col-md-3"><div class="card h-100 border-0 shadow-sm rounded-4 p-3 bg-white"><div class="d-flex align-items-center"><div class="flex-shrink-0 bg-primary-subtle p-3 rounded-3 me-3"><i class="bi bi-truck fs-4 text-primary"></i></div><div><p class="text-muted small mb-0 fw-medium text-uppercase">Total Fleet</p><h3 class="fw-bold mb-0">{total_vehicles}</h3></div></div></div></div>
            <div class="col-md-3"><div class="card h-100 border-0 shadow-sm rounded-4 p-3 bg-white"><div class="d-flex align-items-center"><div class="flex-shrink-0 bg-success-subtle p-3 rounded-3 me-3"><i class="bi bi-people fs-4 text-success"></i></div><div><p class="text-muted small mb-0 fw-medium text-uppercase">Investors</p><h3 class="fw-bold mb-0">{active_investors}</h3></div></div></div></div>
            <div class="col-md-3"><div class="card h-100 border-0 shadow-sm rounded-4 p-3 bg-white"><div class="d-flex align-items-center"><div class="flex-shrink-0 bg-warning-subtle p-3 rounded-3 me-3"><i class="bi bi-building fs-4 text-warning"></i></div><div><p class="text-muted small mb-0 fw-medium text-uppercase">Vendors</p><h3 class="fw-bold mb-0">{active_companies}</h3></div></div></div></div>
            <div class="col-md-3"><div class="card h-100 border-0 shadow-sm rounded-4 p-3 bg-primary text-white"><div class="d-flex align-items-center"><div class="flex-shrink-0 bg-white bg-opacity-25 p-3 rounded-3 me-3"><i class="bi bi-graph-up fs-4 text-white"></i></div><div><p class="text-white-50 small mb-0 fw-medium text-uppercase">Gross Profit</p><h3 class="fw-bold mb-0">PKR {company_gross:,.0f}</h3></div></div></div></div>
        </div>
        <div class="row g-4">
            <div class="col-md-4"><div class="card border-0 shadow-sm rounded-4 p-3"><div class="d-flex justify-content-between"><span><i class="bi bi-play-circle-fill text-success"></i> Running Days</span><strong>{total_running_days}</strong></div><div class="d-flex justify-content-between mt-2"><span><i class="bi bi-tools text-warning"></i> Workshop Days</span><strong>{total_workshop_days}</strong></div><div class="d-flex justify-content-between mt-2"><span><i class="bi bi-hourglass-split text-secondary"></i> Idle Days</span><strong>{total_idle_days}</strong></div></div></div>
            <div class="col-md-4"><div class="card border-0 shadow-sm rounded-4 p-3"><div class="d-flex justify-content-between"><span><i class="bi bi-scissors text-danger"></i> Pending Deductions</span><strong>{pending_deductions}</strong></div><div class="mt-2"><a href="/deductions" class="btn btn-sm btn-outline-primary w-100">Manage Deductions</a></div></div></div>
            <div class="col-md-4"><div class="card border-0 shadow-sm rounded-4 p-3"><div class="d-flex justify-content-between"><span><i class="bi bi-calendar-check"></i> Monthly Status</span></div><div class="mt-2"><a href="/monthly-status" class="btn btn-sm btn-outline-primary w-100">Enter Running Days</a></div></div></div>
        </div>
    </div>'''
    return render_with_base("Dashboard", dashboard_content)

# ========== MONTHLY STATUS ==========
@app.route('/monthly-status', methods=['GET', 'POST'])
def monthly_status():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            vehicle_id = request.form['vehicle_id']
            month_year = request.form['month_year']
            running = int(request.form.get('running_days',0))
            workshop = int(request.form.get('workshop_days',0))
            idle = int(request.form.get('idle_days',0))
            year, month = map(int, month_year.split('-'))
            max_days = days_in_month(year, month)
            if running + workshop + idle > max_days:
                conn.close()
                return "Total days exceed month days", 400
            vehicle = conn.execute("SELECT monthly_rent_from_company as vendor_rate, monthly_pay_to_investor as investor_rate FROM vehicles WHERE id=?", (vehicle_id,)).fetchone()
            vendor_rate = vehicle['vendor_rate'] or 0
            investor_rate = vehicle['investor_rate'] or 0
            vendor_gross = (vendor_rate / 30) * running
            investor_gross = (investor_rate / 30) * running
            vendor_ded = conn.execute("SELECT COALESCE(SUM(amount),0) FROM deductions WHERE vehicle_id=? AND party_type='vendor' AND month_year=?", (vehicle_id, month_year)).fetchone()[0]
            investor_ded = conn.execute("SELECT COALESCE(SUM(amount),0) FROM deductions WHERE vehicle_id=? AND party_type='investor' AND month_year=?", (vehicle_id, month_year)).fetchone()[0]
            vendor_net = vendor_gross - vendor_ded
            investor_net = investor_gross - investor_ded
            company_gross_profit = vendor_gross - investor_gross
            company_net_profit = company_gross_profit - (vendor_ded + investor_ded)
            conn.execute('''INSERT OR REPLACE INTO monthly_vehicle_status (vehicle_id, month_year, running_days, workshop_days, idle_days, vendor_gross, investor_gross, vendor_net, investor_net, company_gross_profit, company_net_profit) VALUES (?,?,?,?,?,?,?,?,?,?,?)''', (vehicle_id, month_year, running, workshop, idle, vendor_gross, investor_gross, vendor_net, investor_net, company_gross_profit, company_net_profit))
            conn.commit()
            conn.close()
            return redirect('/monthly-status?success=added')
        elif action == 'delete':
            conn.execute("DELETE FROM monthly_vehicle_status WHERE id=?", (request.form['id'],))
            conn.commit()
            conn.close()
            return redirect('/monthly-status?success=deleted')
    statuses = conn.execute('''SELECT m.*, v.reg, v.variant, c.name as vendor_name, i.name as investor_name FROM monthly_vehicle_status m JOIN vehicles v ON m.vehicle_id = v.id LEFT JOIN companies c ON v.company_id = c.id LEFT JOIN investors i ON v.investor_id = i.id ORDER BY m.month_year DESC, v.reg''').fetchall()
    vehicles = conn.execute("SELECT id, reg, variant FROM vehicles ORDER BY reg").fetchall()
    conn.close()
    today = datetime.now()
    month_options = []
    for i in range(12):
        d = today.replace(day=1) - timedelta(days=30*i)
        month_options.append(d.strftime("%Y-%m"))
    month_options_html = ''.join(f'<option value="{m}">{datetime.strptime(m,"%Y-%m").strftime("%B %Y")}</option>' for m in month_options)
    vehicle_options = ''.join(f'<option value="{v["id"]}">{v["reg"]} - {v["variant"]}</option>' for v in vehicles)
    rows = ''
    for s in statuses:
        rows += f'''<tr><td>{s['reg']}<br><small>{s['variant']}</small></td><td>{datetime.strptime(s['month_year'],"%Y-%m").strftime("%B %Y")}</td><td>{s['running_days']}</td><td>{s['workshop_days']}</td><td>{s['idle_days']}</td><td>PKR {s['vendor_gross']:,.0f}</td><td>PKR {s['investor_gross']:,.0f}</td><td>PKR {s['company_gross_profit']:,.0f}</td><td><form method="POST"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="{s['id']}"><button class="btn btn-sm btn-danger" onclick="return confirm('Delete?')"><i class="bi bi-trash"></i></button></form></td></tr>'''
    content = f'''
    <div class="container-fluid"><div class="d-flex justify-content-between align-items-center mb-4"><h3 class="fw-bold">Monthly Operational Status</h3><button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#addModal"><i class="bi bi-plus-circle"></i> Add Entry</button></div>
    <div class="card shadow-sm"><div class="card-body"><div class="table-responsive"><table class="table table-hover"><thead><tr><th>Vehicle</th><th>Month</th><th>Running</th><th>Workshop</th><th>Idle</th><th>Vendor Gross</th><th>Investor Gross</th><th>Company Gross Profit</th><th></th></tr></thead><tbody>{rows if rows else '<tr><td colspan="9" class="text-center">No records</td></tr>'}</tbody></table></div></div></div></div>
    <div class="modal fade" id="addModal"><div class="modal-dialog"><div class="modal-content"><form method="POST"><div class="modal-header"><h5 class="modal-title">Add Monthly Status</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div><div class="modal-body"><input type="hidden" name="action" value="add"><div class="mb-3"><label>Vehicle</label><select name="vehicle_id" class="form-select" required>{vehicle_options}</select></div><div class="mb-3"><label>Month & Year</label><select name="month_year" class="form-select" required>{month_options_html}</select></div><div class="row"><div class="col-md-4"><label>Running Days</label><input type="number" name="running_days" class="form-control" required></div><div class="col-md-4"><label>Workshop Days</label><input type="number" name="workshop_days" class="form-control" required></div><div class="col-md-4"><label>Idle Days</label><input type="number" name="idle_days" class="form-control" required></div></div></div><div class="modal-footer"><button type="submit" class="btn btn-primary">Save</button></div></form></div></div></div>'''
    return render_with_base("Monthly Status", content)

# ========== DEDUCTIONS ==========
@app.route('/deductions', methods=['GET','POST'])
def deductions():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            conn.execute('''INSERT INTO deductions (vehicle_id, party_type, amount, description, deduction_date, month_year) VALUES (?,?,?,?,?,?)''', (request.form['vehicle_id'], request.form['party_type'], float(request.form['amount']), request.form.get('description',''), request.form.get('deduction_date'), request.form['month_year']))
            conn.commit()
            conn.close()
            return redirect('/deductions?success=added')
        elif action == 'delete':
            conn.execute("DELETE FROM deductions WHERE id=?", (request.form['id'],))
            conn.commit()
            conn.close()
            return redirect('/deductions?success=deleted')
    deductions_list = conn.execute('''SELECT d.*, v.reg, c.name as vendor_name, i.name as investor_name FROM deductions d JOIN vehicles v ON d.vehicle_id = v.id LEFT JOIN companies c ON v.company_id = c.id LEFT JOIN investors i ON v.investor_id = i.id ORDER BY d.deduction_date DESC''').fetchall()
    vehicles = conn.execute("SELECT id, reg FROM vehicles ORDER BY reg").fetchall()
    conn.close()
    vehicle_options = ''.join(f'<option value="{v["id"]}">{v["reg"]}</option>' for v in vehicles)
    rows = ''
    for d in deductions_list:
        party = d['party_type'].capitalize()
        rows += f'''<tr><td>{d['reg']}</td><td>{party}</td><td>PKR {d['amount']:,.0f}</td><td>{d['description'] or '-'}</td><td>{d['deduction_date']}</td><td>{d['month_year']}</td><td><form method="POST"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="{d['id']}"><button class="btn btn-sm btn-danger"><i class="bi bi-trash"></i></button></form></td></tr>'''
    content = f'''
    <div class="container-fluid"><div class="d-flex justify-content-between align-items-center mb-4"><h3 class="fw-bold">Deductions (Maintenance, Oil, Penalties)</h3><button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#addModal"><i class="bi bi-plus-circle"></i> Add Deduction</button></div>
    <div class="card shadow-sm"><div class="card-body"><div class="table-responsive"><table class="table table-hover"><thead><tr><th>Vehicle</th><th>Party</th><th>Amount</th><th>Description</th><th>Date</th><th>Month/Year</th><th></th></tr></thead><tbody>{rows if rows else '<tr><td colspan="7" class="text-center">No deductions</td></tr>'}</tbody></table></div></div></div></div>
    <div class="modal fade" id="addModal"><div class="modal-dialog"><div class="modal-content"><form method="POST"><div class="modal-header"><h5 class="modal-title">Add Deduction</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div><div class="modal-body"><input type="hidden" name="action" value="add"><div class="mb-3"><label>Vehicle</label><select name="vehicle_id" class="form-select" required>{vehicle_options}</select></div><div class="mb-3"><label>Party Type</label><select name="party_type" class="form-select" required><option value="vendor">Vendor (Company)</option><option value="investor">Investor (Owner)</option></select></div><div class="mb-3"><label>Amount (PKR)</label><input type="number" step="0.01" name="amount" class="form-control" required></div><div class="mb-3"><label>Description</label><input type="text" name="description" class="form-control" placeholder="e.g., Engine Oil Change"></div><div class="mb-3"><label>Date</label><input type="date" name="deduction_date" class="form-control" value="{date.today()}"></div><div class="mb-3"><label>Month/Year (YYYY-MM)</label><input type="month" name="month_year" class="form-control" required></div></div><div class="modal-footer"><button type="submit" class="btn btn-primary">Save</button></div></form></div></div></div>'''
    return render_with_base("Deductions", content)

# ========== REPORTS (NEW) ==========
@app.route('/reports/vehicle-ledger')
def vehicle_ledger():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    ledger = conn.execute('''SELECT m.*, v.reg, v.variant, c.name as vendor, i.name as investor FROM monthly_vehicle_status m JOIN vehicles v ON m.vehicle_id = v.id LEFT JOIN companies c ON v.company_id = c.id LEFT JOIN investors i ON v.investor_id = i.id ORDER BY v.reg, m.month_year DESC''').fetchall()
    conn.close()
    rows = ''
    for r in ledger:
        rows += f'''<tr><td>{r['reg']}<br><small>{r['variant']}</small></td><td>{r['month_year']}</td><td>{r['running_days']}</td><td>{r['workshop_days']}</td><td>{r['idle_days']}</td><td>PKR {r['vendor_gross']:,.0f}</td><td>PKR {r['investor_gross']:,.0f}</td><td>PKR {r['vendor_net']:,.0f}</td><td>PKR {r['investor_net']:,.0f}</td><td>PKR {r['company_gross_profit']:,.0f}</td></tr>'''
    content = f'''<div class="container-fluid"><h3 class="fw-bold mb-4">Vehicle Monthly Ledger</h3><div class="card shadow-sm"><div class="card-body"><div class="table-responsive"><table class="table table-sm table-hover"><thead><tr><th>Vehicle</th><th>Month</th><th>Run</th><th>Wkshp</th><th>Idle</th><th>Vendor Gross</th><th>Investor Gross</th><th>Vendor Net</th><th>Investor Net</th><th>Co. Gross Profit</th></tr></thead><tbody>{rows if rows else '<tr><td colspan="10" class="text-center">No data</td></tr>'}</tbody></table></div></div></div></div>'''
    return render_with_base("Vehicle Ledger", content)

@app.route('/reports/vendor-summary')
def vendor_summary():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    summary = conn.execute('''SELECT c.name as vendor, m.month_year, SUM(m.vendor_gross) as total_gross, SUM(m.vendor_net) as total_net FROM monthly_vehicle_status m JOIN vehicles v ON m.vehicle_id = v.id JOIN companies c ON v.company_id = c.id GROUP BY c.id, m.month_year ORDER BY m.month_year DESC, vendor''').fetchall()
    conn.close()
    rows = ''.join(f'<tr><td>{s["vendor"]}</td><td>{s["month_year"]}</td><td>PKR {s["total_gross"]:,.0f}</td><td>PKR {s["total_net"]:,.0f}</td></tr>' for s in summary)
    content = f'''<div class="container-fluid"><h3 class="fw-bold mb-4">Vendor (Company) Monthly Summary</h3><div class="card shadow-sm"><div class="card-body"><div class="table-responsive"><table class="table table-hover"><thead><tr><th>Vendor</th><th>Month</th><th>Gross Payable</th><th>Net Payable (after deductions)</th></tr></thead><tbody>{rows if rows else "<tr><td colspan=4 class='text-center'>No data</td></tr>"}</tbody></table></div></div></div></div>'''
    return render_with_base("Vendor Summary", content)

@app.route('/reports/investor-summary')
def investor_summary():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    summary = conn.execute('''SELECT i.name as investor, m.month_year, SUM(m.investor_gross) as total_gross, SUM(m.investor_net) as total_net FROM monthly_vehicle_status m JOIN vehicles v ON m.vehicle_id = v.id JOIN investors i ON v.investor_id = i.id GROUP BY i.id, m.month_year ORDER BY m.month_year DESC, investor''').fetchall()
    conn.close()
    rows = ''.join(f'<tr><td>{s["investor"]}</td><td>{s["month_year"]}</td><td>PKR {s["total_gross"]:,.0f}</td><td>PKR {s["total_net"]:,.0f}</td></tr>' for s in summary)
    content = f'''<div class="container-fluid"><h3 class="fw-bold mb-4">Investor Monthly Summary</h3><div class="card shadow-sm"><div class="card-body"><div class="table-responsive"><table class="table table-hover"><thead><tr><th>Investor</th><th>Month</th><th>Gross Earnings</th><th>Net Earnings (after deductions)</th></tr></thead><tbody>{rows if rows else "<tr><td colspan=4 class='text-center'>No data</td></tr>"}</tbody></table></div></div></div></div>'''
    return render_with_base("Investor Summary", content)

@app.route('/reports/monthly-profit-summary')
def monthly_profit_summary():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    summary = conn.execute('''SELECT month_year, SUM(company_gross_profit) as gross_profit, SUM(company_net_profit) as net_profit FROM monthly_vehicle_status GROUP BY month_year ORDER BY month_year DESC''').fetchall()
    conn.close()
    rows = ''.join(f'<tr><td>{s["month_year"]}</td><td>PKR {s["gross_profit"]:,.0f}</td><td>PKR {s["net_profit"]:,.0f}</td></tr>' for s in summary)
    content = f'''<div class="container-fluid"><h3 class="fw-bold mb-4">Monthly Profit Summary</h3><div class="card shadow-sm"><div class="card-body"><div class="table-responsive"><table class="table table-hover"><thead><tr><th>Month</th><th>Gross Profit (Vendor - Investor)</th><th>Net Profit (after deductions)</th></tr></thead><tbody>{rows if rows else "<tr><td colspan=3 class='text-center'>No data</td></tr>"}</tbody></table></div></div></div></div>'''
    return render_with_base("Monthly Profit Summary", content)

# ========== INVESTORS MANAGEMENT (full original) ==========
@app.route('/investors', methods=['GET', 'POST'])
def investors():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    if request.method == 'POST':
        action = request.form.get('action', 'add')
        if action == 'add':
            conn.execute('''INSERT INTO investors (name, father_name, email, phone, address, cnic, agreement_start, agreement_end, witness_1_name, witness_1_cnic, witness_2_name, witness_2_cnic, bank_details, monthly_payment_rate, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', (request.form['name'], request.form.get('father_name', ''), request.form.get('email', ''), request.form.get('phone', ''), request.form.get('address', ''), request.form.get('cnic', ''), request.form.get('agreement_start', ''), request.form.get('agreement_end', ''), request.form.get('witness_1_name', ''), request.form.get('witness_1_cnic', ''), request.form.get('witness_2_name', ''), request.form.get('witness_2_cnic', ''), request.form.get('bank_details', ''), float(request.form.get('monthly_payment_rate', 75000.0)), request.form.get('status', 'Active')))
            conn.commit()
            conn.close()
            return redirect('/investors?success=added')
        elif action == 'edit':
            conn.execute('''UPDATE investors SET name=?, father_name=?, email=?, phone=?, address=?, cnic=?, agreement_start=?, agreement_end=?, witness_1_name=?, witness_1_cnic=?, witness_2_name=?, witness_2_cnic=?, bank_details=?, monthly_payment_rate=?, status=? WHERE id = ?''', (request.form['name'], request.form.get('father_name', ''), request.form.get('email', ''), request.form.get('phone', ''), request.form.get('address', ''), request.form.get('cnic', ''), request.form.get('agreement_start', ''), request.form.get('agreement_end', ''), request.form.get('witness_1_name', ''), request.form.get('witness_1_cnic', ''), request.form.get('witness_2_name', ''), request.form.get('witness_2_cnic', ''), request.form.get('bank_details', ''), float(request.form.get('monthly_payment_rate', 75000.0)), request.form.get('status', 'Active'), request.form['id']))
            conn.commit()
            conn.close()
            return redirect('/investors?success=updated')
        elif action == 'delete':
            conn.execute('DELETE FROM investors WHERE id=?', (request.form['id'],))
            conn.commit()
            conn.close()
            return redirect('/investors?success=deleted')
    investors_list = conn.execute('SELECT i.*, (SELECT COUNT(*) FROM vehicles WHERE investor_id = i.id) as vehicle_count FROM investors i ORDER BY i.status DESC, i.name ASC').fetchall()
    conn.close()
    success_msg = ''
    success = request.args.get('success')
    if success: success_msg = f'<div class="alert alert-success border-0 shadow-sm rounded-4 mb-4"><i class="bi bi-check-circle-fill me-2"></i>Investor {success} successfully!</div>'
    investors_content = f'''
    <div class="container-fluid px-4 py-3"><div class="d-flex justify-content-between align-items-center mb-4"><div><h3 class="fw-bold text-dark mb-1">Investors Directory</h3><p class="text-secondary small mb-0">List of all active vehicle owners and partners</p></div><button class="btn btn-primary rounded-pill px-4" data-bs-toggle="modal" data-bs-target="#addInvestorModal"><i class="bi bi-person-plus-fill me-2"></i>New Investor</button></div>{success_msg}<div class="card border-0 shadow-sm rounded-4 overflow-hidden"><div class="card-header bg-white py-3"><div class="row align-items-center"><div class="col"><h6 class="mb-0 fw-bold">Active Partners ({len(investors_list)})</h6></div><div class="col-auto"><input type="text" class="form-control form-control-sm" placeholder="Search investor..."></div></div></div><div class="table-responsive"><table class="table table-hover align-middle mb-0"><thead class="bg-light"><tr><th class="px-4 border-0">INVESTOR INFO</th><th class="border-0 text-center">FLEET</th><th class="border-0">MONTHLY RATE</th><th class="border-0">CONTACT & CNIC</th><th class="border-0">STATUS</th><th class="border-0 text-end px-4">ACTIONS</th></tr></thead><tbody>'''
    for inv in investors_list:
        status_clr = "success" if inv["status"] == "Active" else "secondary"
        investors_content += f'''<tr><td class="px-4 py-3"><div class="d-flex align-items-center"><div class="rounded-circle bg-primary-subtle text-primary p-2 me-3 fw-bold" style="width:40px;height:40px;display:grid;place-items:center;">{inv['name'][0].upper()}</div><div><div class="fw-bold text-dark">{inv['name']}</div><div class="small text-muted">S/O {inv['father_name'] or '---'}</div></div></div></td><td class="text-center"><span class="badge rounded-pill bg-info-subtle text-info border border-info-subtle px-3">{inv['vehicle_count']} Vehicles</span></td><td><div class="fw-bold text-dark">PKR {inv['monthly_payment_rate']:,.0f}</div></td><td><div class="small"><i class="bi bi-phone me-1"></i>{inv['phone'] or 'N/A'}</div><div class="small text-muted font-monospace"><i class="bi bi-card-text me-1"></i>{inv['cnic'] or 'N/A'}</div></td><td><span class="badge rounded-pill bg-{status_clr}-subtle text-{status_clr} border border-{status_clr}-subtle">{inv['status']}</span></td><td class="text-end px-4"><div class="btn-group"><button class="btn btn-sm btn-light border" onclick="loadInvestorData({inv['id']}, '{inv['name']}', '{inv['father_name'] or ''}', '{inv['email'] or ''}', '{inv['phone'] or ''}', '{inv['address'] or ''}', '{inv['cnic'] or ''}', '{inv['agreement_start'] or ''}', '{inv['agreement_end'] or ''}', '{inv['witness_1_name'] or ''}', '{inv['witness_1_cnic'] or ''}', '{inv['witness_2_name'] or ''}', '{inv['witness_2_cnic'] or ''}', '{inv['bank_details'] or ''}', {inv['monthly_payment_rate']}, '{inv['status']}')" data-bs-toggle="modal" data-bs-target="#editInvestorModal"><i class="bi bi-pencil text-warning"></i></button><form method="POST" style="display:inline" onsubmit="return confirm('Archive this investor?')"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="{inv['id']}"><button class="btn btn-sm btn-light border ms-1"><i class="bi bi-trash text-danger"></i></button></form></div></td></tr>'''
    investors_content += '''</tbody></table></div></div></div>
    <div class="modal fade" id="addInvestorModal" tabindex="-1"><div class="modal-dialog modal-lg modal-dialog-centered"><div class="modal-content border-0 shadow-lg rounded-4"><div class="modal-header border-bottom-0 p-4"><h5 class="fw-bold mb-0">Register New Investor</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div><form method="POST"><input type="hidden" name="action" value="add"><div class="modal-body p-4 pt-0"><h6 class="text-primary fw-bold small text-uppercase mb-3"><i class="bi bi-person-fill me-2"></i>Personal Information</h6><div class="row g-3 mb-4"><div class="col-md-6"><label class="small fw-bold text-muted">Full Name *</label><input type="text" name="name" class="form-control bg-light border-0 shadow-none" required></div><div class="col-md-6"><label class="small fw-bold text-muted">Father/Guardian Name</label><input type="text" name="father_name" class="form-control bg-light border-0"></div><div class="col-md-6"><label class="small fw-bold text-muted">CNIC Number</label><input type="text" name="cnic" class="form-control bg-light border-0" placeholder="42xxx-xxxxxxx-x"></div><div class="col-md-6"><label class="small fw-bold text-muted">Phone Number</label><input type="text" name="phone" class="form-control bg-light border-0"></div><div class="col-12"><label class="small fw-bold text-muted">Residential Address</label><textarea name="address" class="form-control bg-light border-0" rows="2"></textarea></div></div><h6 class="text-primary fw-bold small text-uppercase mb-3"><i class="bi bi-file-earmark-check-fill me-2"></i>Agreement & Financials</h6><div class="row g-3 mb-4"><div class="col-md-4"><label class="small fw-bold text-muted">Start Date</label><input type="date" name="agreement_start" class="form-control bg-light border-0"></div><div class="col-md-4"><label class="small fw-bold text-muted">Expiry Date</label><input type="date" name="agreement_end" class="form-control bg-light border-0"></div><div class="col-md-4"><label class="small fw-bold text-muted">Monthly Rate (PKR)</label><input type="number" step="0.01" name="monthly_payment_rate" class="form-control bg-light border-0" value="75000"></div><div class="col-12"><label class="small fw-bold text-muted">Bank Details / Payment Instructions</label><textarea name="bank_details" class="form-control bg-light border-0" rows="2" placeholder="Bank Name, Account Number, IBAN..."></textarea></div></div><h6 class="text-primary fw-bold small text-uppercase mb-3"><i class="bi bi-shield-check me-2"></i>Legal Witnesses</h6><div class="row g-3"><div class="col-md-6"><input type="text" name="witness_1_name" class="form-control bg-light border-0 mb-2" placeholder="Witness 1 Name"><input type="text" name="witness_1_cnic" class="form-control bg-light border-0 small" placeholder="Witness 1 CNIC"></div><div class="col-md-6"><input type="text" name="witness_2_name" class="form-control bg-light border-0 mb-2" placeholder="Witness 2 Name"><input type="text" name="witness_2_cnic" class="form-control bg-light border-0 small" placeholder="Witness 2 CNIC"></div></div></div><div class="modal-footer border-top-0 p-4"><button type="button" class="btn btn-light rounded-pill px-4" data-bs-dismiss="modal">Discard</button><button type="submit" class="btn btn-primary rounded-pill px-4">Confirm Registration</button></div></form></div></div></div>
    <div class="modal fade" id="editInvestorModal" tabindex="-1"><div class="modal-dialog modal-lg modal-dialog-centered"><div class="modal-content border-0 shadow-lg rounded-4"><div class="modal-header border-bottom-0 p-4"><h5 class="fw-bold mb-0">Update Investor Profile</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div><form method="POST"><input type="hidden" name="action" value="edit"><input type="hidden" name="id" id="edit_investor_id"><div class="modal-body p-4 pt-0"><div class="row g-3 mb-4"><div class="col-md-6"><label class="small fw-bold text-muted">Full Name</label><input type="text" name="name" id="edit_investor_name" class="form-control bg-light border-0 shadow-none" required></div><div class="col-md-6"><label class="small fw-bold text-muted">Father Name</label><input type="text" name="father_name" id="edit_investor_father" class="form-control bg-light border-0"></div><div class="col-md-6"><label class="small fw-bold text-muted">CNIC</label><input type="text" name="cnic" id="edit_investor_cnic" class="form-control bg-light border-0"></div><div class="col-md-6"><label class="small fw-bold text-muted">Phone</label><input type="text" name="phone" id="edit_investor_phone" class="form-control bg-light border-0"></div><div class="col-12"><label class="small fw-bold text-muted">Address</label><textarea name="address" id="edit_investor_address" class="form-control bg-light border-0" rows="2"></textarea></div></div><div class="row g-3 mb-4"><div class="col-md-4"><label class="small fw-bold text-muted">Agreement Start</label><input type="date" name="agreement_start" id="edit_investor_start" class="form-control bg-light border-0"></div><div class="col-md-4"><label class="small fw-bold text-muted">Agreement End</label><input type="date" name="agreement_end" id="edit_investor_end" class="form-control bg-light border-0"></div><div class="col-md-4"><label class="small fw-bold text-muted">Monthly Rate</label><input type="number" step="0.01" name="monthly_payment_rate" id="edit_investor_rate" class="form-control bg-light border-0"></div><div class="col-md-12"><label class="small fw-bold text-muted">Status</label><select name="status" id="edit_investor_status" class="form-select bg-light border-0"><option value="Active">Active</option><option value="Inactive">Inactive</option></select></div><div class="col-12"><label class="small fw-bold text-muted">Bank Details</label><textarea name="bank_details" id="edit_investor_bank" class="form-control bg-light border-0" rows="2"></textarea></div></div><h6 class="text-primary fw-bold small text-uppercase mb-3">Witness Updates</h6><div class="row g-3"><div class="col-md-6"><input type="text" name="witness_1_name" id="edit_investor_w1n" class="form-control bg-light border-0 mb-2" placeholder="W1 Name"><input type="text" name="witness_1_cnic" id="edit_investor_w1c" class="form-control bg-light border-0 small" placeholder="W1 CNIC"></div><div class="col-md-6"><input type="text" name="witness_2_name" id="edit_investor_w2n" class="form-control bg-light border-0 mb-2" placeholder="W2 Name"><input type="text" name="witness_2_cnic" id="edit_investor_w2c" class="form-control bg-light border-0 small" placeholder="W2 CNIC"></div></div></div><div class="modal-footer border-top-0 p-4"><button type="button" class="btn btn-light rounded-pill px-4" data-bs-dismiss="modal">Cancel</button><button type="submit" class="btn btn-warning rounded-pill px-4 text-dark fw-bold">Update Records</button></div></form></div></div></div>
    <script>function loadInvestorData(id, name, father, email, phone, address, cnic, start, end, w1n, w1c, w2n, w2c, bank, rate, status) { document.getElementById('edit_investor_id').value = id; document.getElementById('edit_investor_name').value = name; document.getElementById('edit_investor_father').value = father; document.getElementById('edit_investor_phone').value = phone; document.getElementById('edit_investor_address').value = address; document.getElementById('edit_investor_cnic').value = cnic; document.getElementById('edit_investor_start').value = start; document.getElementById('edit_investor_end').value = end; document.getElementById('edit_investor_w1n').value = w1n; document.getElementById('edit_investor_w1c').value = w1c; document.getElementById('edit_investor_w2n').value = w2n; document.getElementById('edit_investor_w2c').value = w2c; document.getElementById('edit_investor_bank').value = bank; document.getElementById('edit_investor_rate').value = rate; document.getElementById('edit_investor_status').value = status; }</script>'''
    return render_with_base("Investors", investors_content)

# ========== COMPANIES MANAGEMENT (full original) ==========
@app.route('/companies', methods=['GET', 'POST'])
def companies():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    if request.method == 'POST':
        action = request.form.get('action', 'add')
        if action == 'add':
            conn.execute('''INSERT INTO companies (name, contact_person, manager_cnic, email, phone, address, billing_address, ntn, effective_date, termination_date, witness_1_name, witness_1_cnic, witness_2_name, witness_2_cnic, payment_terms, status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (request.form['name'], request.form.get('contact_person', ''), request.form.get('manager_cnic', ''), request.form.get('email', ''), request.form.get('phone', ''), request.form.get('address', ''), request.form.get('billing_address', ''), request.form.get('ntn', ''), request.form.get('effective_date', ''), request.form.get('termination_date', ''), request.form.get('witness_1_name', ''), request.form.get('witness_1_cnic', ''), request.form.get('witness_2_name', ''), request.form.get('witness_2_cnic', ''), request.form.get('payment_terms', 'Net 30'), request.form.get('status', 'Active')))
            conn.commit()
            conn.close()
            return redirect('/companies?success=added')
        elif action == 'edit':
            conn.execute('''UPDATE companies SET name=?, contact_person=?, manager_cnic=?, email=?, phone=?, address=?, billing_address=?, ntn=?, effective_date=?, termination_date=?, witness_1_name=?, witness_1_cnic=?, witness_2_name=?, witness_2_cnic=?, payment_terms=?, status=? WHERE id = ?''', (request.form['name'], request.form.get('contact_person', ''), request.form.get('manager_cnic', ''), request.form.get('email', ''), request.form.get('phone', ''), request.form.get('address', ''), request.form.get('billing_address', ''), request.form.get('ntn', ''), request.form.get('effective_date', ''), request.form.get('termination_date', ''), request.form.get('witness_1_name', ''), request.form.get('witness_1_cnic', ''), request.form.get('witness_2_name', ''), request.form.get('witness_2_cnic', ''), request.form.get('payment_terms', 'Net 30'), request.form.get('status', 'Active'), request.form['id']))
            conn.commit()
            conn.close()
            return redirect('/companies?success=updated')
        elif action == 'delete':
            conn.execute('DELETE FROM companies WHERE id=?', (request.form['id'],))
            conn.commit()
            conn.close()
            return redirect('/companies?success=deleted')
    companies_list = conn.execute('SELECT c.*, (SELECT COUNT(*) FROM vehicles WHERE company_id = c.id) as vehicle_count FROM companies c ORDER BY c.status DESC, c.name ASC').fetchall()
    conn.close()
    success_message = ''
    success = request.args.get('success')
    if success == 'added': success_message = '<div class="alert alert-success alert-dismissible fade show border-0 shadow-sm">Company added successfully!<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>'
    elif success == 'updated': success_message = '<div class="alert alert-success alert-dismissible fade show border-0 shadow-sm">Company updated successfully!<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>'
    elif success == 'deleted': success_message = '<div class="alert alert-success alert-dismissible fade show border-0 shadow-sm">Company deleted successfully!<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>'
    companies_content = f'''<div class="d-flex justify-content-between align-items-center mb-4"><div><h4 class="fw-bold mb-1 text-dark"><i class="bi bi-building-fill me-2 text-primary"></i>Companies Management</h4><p class="text-muted mb-0 small">Corporate client management and contract tracking</p></div><button type="button" class="btn btn-primary px-4 shadow-sm" data-bs-toggle="modal" data-bs-target="#addCompanyModal"><i class="bi bi-plus-lg me-2"></i>Add Company</button></div>{success_message}<div class="card border-0 shadow-sm overflow-hidden"><div class="card-header bg-white py-3"><h6 class="mb-0 fw-bold">Active Partnerships <span class="badge bg-light text-primary ms-2">{len(companies_list)}</span></h6></div><div class="card-body p-0">'''
    if companies_list:
        companies_content += '''<div class="table-responsive"><table class="table table-hover align-middle mb-0"><thead class="bg-light"><tr><th class="ps-4">Company Details</th><th>Contact Person</th><th>Contract Dates</th><th>Vehicles</th><th>Status</th><th class="text-end pe-4">Actions</th></tr></thead><tbody>'''
        for company in companies_list:
            status_cls = "bg-success-subtle text-success" if company['status'] == 'Active' else "bg-secondary-subtle text-secondary"
            companies_content += f'''<tr><td class="ps-4"><div class="fw-bold text-dark">{company['name']}</div><div class="small text-muted"><i class="bi bi-geo-alt me-1"></i>{company['address'] or 'N/A'}</div></td><td><div class="small fw-semibold">{company['contact_person'] or 'N/A'}</div><div class="small text-muted">{company['phone'] or company['email'] or '-'}</div></td><td><div class="small"><strong>Start:</strong> {company['effective_date'] or '-'}</div><div class="small text-danger"><strong>End:</strong> {company['termination_date'] or '-'}</div></td><td><span class="badge rounded-pill bg-primary-subtle text-primary fw-bold px-3">{company['vehicle_count']}</span></td><td><span class="badge {status_cls} border-0">{company['status']}</span></td><td class="text-end pe-4"><div class="btn-group"><button class="btn btn-light btn-sm border shadow-sm me-1" onclick="loadCompanyData({company['id']}, '{company['name']}', '{company['contact_person']}', '{company['manager_cnic']}', '{company['email']}', '{company['phone']}', '{company['address']}', '{company['billing_address']}', '{company['ntn']}', '{company['payment_terms']}', '{company['status']}', '{company['effective_date']}', '{company['termination_date']}', '{company['witness_1_name']}', '{company['witness_1_cnic']}', '{company['witness_2_name']}', '{company['witness_2_cnic']}')" data-bs-toggle="modal" data-bs-target="#editCompanyModal"><i class="bi bi-pencil-square"></i></button><form method="POST" class="d-inline"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="{company['id']}"><button type="submit" class="btn btn-light btn-sm border shadow-sm text-danger" onclick="return confirm('Delete this company?')"><i class="bi bi-trash"></i></button></form></div></td></tr>'''
        companies_content += '</tbody></table></div>'
    else:
        companies_content += '<div class="text-center py-5 text-muted"><i class="bi bi-inbox fs-1 d-block mb-3"></i>No companies registered.</div>'
    companies_content += '''</div></div>
    <div class="modal fade" id="addCompanyModal" tabindex="-1"><div class="modal-dialog modal-lg modal-dialog-centered"><div class="modal-content border-0 shadow"><div class="modal-header bg-primary text-white py-3"><h5 class="modal-title fw-bold"><i class="bi bi-building me-2"></i>Add New Corporate Client</h5><button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button></div><form method="POST"><input type="hidden" name="action" value="add"><div class="modal-body p-4"><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Basic Information</h6><div class="row g-3 mb-4"><div class="col-md-8"><label class="form-label fw-semibold small">Company Name *</label><input type="text" name="name" class="form-control shadow-sm" placeholder="e.g. Magento Pvt Ltd" required></div><div class="col-md-4"><label class="form-label fw-semibold small">NTN Number</label><input type="text" name="ntn" class="form-control shadow-sm" placeholder="1234567-8"></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Contact & Management</h6><div class="row g-3 mb-4"><div class="col-md-6"><label class="form-label fw-semibold small">Manager Name</label><input type="text" name="contact_person" class="form-control shadow-sm"></div><div class="col-md-6"><label class="form-label fw-semibold small">Manager CNIC</label><input type="text" name="manager_cnic" class="form-control shadow-sm" placeholder="42101-XXXXXXX-X"></div><div class="col-md-6"><label class="form-label fw-semibold small">Email Address</label><input type="email" name="email" class="form-control shadow-sm"></div><div class="col-md-6"><label class="form-label fw-semibold small">Phone / Mobile</label><input type="tel" name="phone" class="form-control shadow-sm"></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Contract Details</h6><div class="row g-3 mb-4"><div class="col-md-6"><label class="form-label fw-semibold small">Effective Date</label><input type="date" name="effective_date" class="form-control shadow-sm"></div><div class="col-md-6"><label class="form-label fw-semibold small">Termination Date</label><input type="date" name="termination_date" class="form-control shadow-sm"></div><div class="col-md-6"><label class="form-label fw-semibold small">Payment Terms</label><select name="payment_terms" class="form-select shadow-sm"><option value="Net 30">Net 30</option><option value="Net 15">Net 15</option><option value="Due on Receipt">Due on Receipt</option></select></div><div class="col-md-6"><label class="form-label fw-semibold small">Status</label><select name="status" class="form-select shadow-sm"><option value="Active">Active</option><option value="Inactive">Inactive</option></select></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Legal Witnesses</h6><div class="row g-3 mb-4"><div class="col-md-6"><label class="form-label fw-semibold small">Witness 1 Name</label><input type="text" name="witness_1_name" class="form-control shadow-sm bg-light"></div><div class="col-md-6"><label class="form-label fw-semibold small">Witness 1 CNIC</label><input type="text" name="witness_1_cnic" class="form-control shadow-sm bg-light"></div><div class="col-md-6"><label class="form-label fw-semibold small">Witness 2 Name</label><input type="text" name="witness_2_name" class="form-control shadow-sm bg-light"></div><div class="col-md-6"><label class="form-label fw-semibold small">Witness 2 CNIC</label><input type="text" name="witness_2_cnic" class="form-control shadow-sm bg-light"></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Addresses</h6><div class="row g-3"><div class="col-md-6"><label class="form-label fw-semibold small">Office Address</label><textarea name="address" class="form-control shadow-sm" rows="2"></textarea></div><div class="col-md-6"><label class="form-label fw-semibold small">Billing Address</label><textarea name="billing_address" class="form-control shadow-sm" rows="2"></textarea></div></div></div><div class="modal-footer bg-light"><button type="button" class="btn btn-secondary px-4" data-bs-dismiss="modal">Discard</button><button type="submit" class="btn btn-primary px-4">Register Company</button></div></form></div></div></div>
    <div class="modal fade" id="editCompanyModal" tabindex="-1"><div class="modal-dialog modal-lg modal-dialog-centered"><div class="modal-content border-0 shadow"><div class="modal-header bg-primary text-white py-3"><h5 class="modal-title fw-bold"><i class="bi bi-building me-2"></i>Update Company Profile</h5><button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button></div><form method="POST"><input type="hidden" name="action" value="edit"><input type="hidden" name="id" id="edit_company_id"><div class="modal-body p-4"><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Basic Information</h6><div class="row g-3 mb-4"><div class="col-md-8"><label class="form-label fw-semibold small">Company Name *</label><input type="text" name="name" id="edit_company_name" class="form-control shadow-sm" required></div><div class="col-md-4"><label class="form-label fw-semibold small">NTN Number</label><input type="text" name="ntn" id="edit_company_ntn" class="form-control shadow-sm"></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Contact & Management</h6><div class="row g-3 mb-4"><div class="col-md-6"><label class="form-label fw-semibold small">Manager Name</label><input type="text" name="contact_person" id="edit_company_contact" class="form-control shadow-sm"></div><div class="col-md-6"><label class="form-label fw-semibold small">Manager CNIC</label><input type="text" name="manager_cnic" id="edit_company_cnic" class="form-control shadow-sm"></div><div class="col-md-6"><label class="form-label fw-semibold small">Email Address</label><input type="email" name="email" id="edit_company_email" class="form-control shadow-sm"></div><div class="col-md-6"><label class="form-label fw-semibold small">Phone / Mobile</label><input type="tel" name="phone" id="edit_company_phone" class="form-control shadow-sm"></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Contract Details</h6><div class="row g-3 mb-4"><div class="col-md-6"><label class="form-label fw-semibold small">Effective Date</label><input type="date" name="effective_date" id="edit_eff_date" class="form-control shadow-sm"></div><div class="col-md-6"><label class="form-label fw-semibold small">Termination Date</label><input type="date" name="termination_date" id="edit_term_date" class="form-control shadow-sm"></div><div class="col-md-6"><label class="form-label fw-semibold small">Payment Terms</label><select name="payment_terms" id="edit_company_terms" class="form-select shadow-sm"><option value="Net 30">Net 30</option><option value="Net 15">Net 15</option><option value="Due on Receipt">Due on Receipt</option></select></div><div class="col-md-6"><label class="form-label fw-semibold small">Status</label><select name="status" id="edit_company_status" class="form-select shadow-sm"><option value="Active">Active</option><option value="Inactive">Inactive</option></select></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Legal Witnesses</h6><div class="row g-3 mb-4"><div class="col-md-6"><label class="form-label fw-semibold small">Witness 1 Name</label><input type="text" name="witness_1_name" id="edit_w1n" class="form-control shadow-sm bg-light"></div><div class="col-md-6"><label class="form-label fw-semibold small">Witness 1 CNIC</label><input type="text" name="witness_1_cnic" id="edit_w1c" class="form-control shadow-sm bg-light"></div><div class="col-md-6"><label class="form-label fw-semibold small">Witness 2 Name</label><input type="text" name="witness_2_name" id="edit_w2n" class="form-control shadow-sm bg-light"></div><div class="col-md-6"><label class="form-label fw-semibold small">Witness 2 CNIC</label><input type="text" name="witness_2_cnic" id="edit_w2c" class="form-control shadow-sm bg-light"></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Addresses</h6><div class="row g-3"><div class="col-md-6"><label class="form-label fw-semibold small">Office Address</label><textarea name="address" id="edit_company_address" class="form-control shadow-sm" rows="2"></textarea></div><div class="col-md-6"><label class="form-label fw-semibold small">Billing Address</label><textarea name="billing_address" id="edit_company_billing" class="form-control shadow-sm" rows="2"></textarea></div></div></div><div class="modal-footer bg-light"><button type="button" class="btn btn-secondary px-4" data-bs-dismiss="modal">Discard</button><button type="submit" class="btn btn-primary px-4">Save Changes</button></div></form></div></div></div>
    <script>function loadCompanyData(id, name, contact, cnic, email, phone, address, billing, ntn, terms, status, eff_date, term_date, w1n, w1c, w2n, w2c) { document.getElementById('edit_company_id').value = id; document.getElementById('edit_company_name').value = name; document.getElementById('edit_company_contact').value = contact; document.getElementById('edit_company_cnic').value = cnic; document.getElementById('edit_company_email').value = email; document.getElementById('edit_company_phone').value = phone; document.getElementById('edit_company_address').value = address; document.getElementById('edit_company_billing').value = billing; document.getElementById('edit_company_ntn').value = ntn; document.getElementById('edit_company_terms').value = terms; document.getElementById('edit_company_status').value = status; document.getElementById('edit_eff_date').value = eff_date; document.getElementById('edit_term_date').value = term_date; document.getElementById('edit_w1n').value = w1n; document.getElementById('edit_w1c').value = w1c; document.getElementById('edit_w2n').value = w2n; document.getElementById('edit_w2c').value = w2c; }</script>'''
    return render_with_base("Companies", companies_content)

# ========== VEHICLES MANAGEMENT (full original) ==========
@app.route('/vehicles', methods=['GET', 'POST'])
def vehicles():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    if request.method == 'POST':
        action = request.form.get('action', 'add')
        if action == 'add':
            conn.execute('''INSERT INTO vehicles (reg, variant, model, year, color, engine_no, chassis_no, meter_reading, investor_id, company_id, monthly_rent_from_company, monthly_pay_to_investor, status, onboarded_by, deployed_to, rent_stopped_date) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (request.form['reg'], request.form['variant'], request.form.get('model', ''), request.form.get('year') or None, request.form.get('color', ''), request.form.get('engine_no', ''), request.form.get('chassis_no', ''), request.form.get('meter_reading', ''), request.form.get('investor_id') or None, request.form.get('company_id') or None, request.form.get('monthly_rent_from_company') or 0, request.form.get('monthly_pay_to_investor') or 0, request.form.get('status', 'Available'), request.form.get('onboarded_by', ''), request.form.get('deployed_to', ''), request.form.get('rent_stopped_date') or None))
            conn.commit()
            conn.close()
            return redirect('/vehicles?success=added')
        elif action == 'edit':
            conn.execute('''UPDATE vehicles SET reg=?, variant=?, model=?, year=?, color=?, engine_no=?, chassis_no=?, meter_reading=?, investor_id=?, company_id=?, monthly_rent_from_company=?, monthly_pay_to_investor=?, status=?, onboarded_by=?, deployed_to=?, rent_stopped_date=? WHERE id = ?''', (request.form['reg'], request.form['variant'], request.form.get('model', ''), request.form.get('year') or None, request.form.get('color', ''), request.form.get('engine_no', ''), request.form.get('chassis_no', ''), request.form.get('meter_reading', ''), request.form.get('investor_id') or None, request.form.get('company_id') or None, request.form.get('monthly_rent_from_company') or 0, request.form.get('monthly_pay_to_investor') or 0, request.form.get('status', 'Available'), request.form.get('onboarded_by', ''), request.form.get('deployed_to', ''), request.form.get('rent_stopped_date') or None, request.form['id']))
            conn.commit()
            conn.close()
            return redirect('/vehicles?success=updated')
        elif action == 'delete':
            conn.execute('DELETE FROM vehicles WHERE id=?', (request.form['id'],))
            conn.commit()
            conn.close()
            return redirect('/vehicles?success=deleted')
    vehicles_list = conn.execute('SELECT v.*, inv.name as investor_name, comp.name as company_name FROM vehicles v LEFT JOIN investors inv ON v.investor_id = inv.id LEFT JOIN companies comp ON v.company_id = comp.id ORDER BY v.status DESC, v.reg ASC').fetchall()
    investors = conn.execute('SELECT id, name FROM investors WHERE status = "Active" ORDER BY name').fetchall()
    companies = conn.execute('SELECT id, name FROM companies WHERE status = "Active" ORDER BY name').fetchall()
    conn.close()
    investor_options = '<option value="">Select Investor</option>' + ''.join([f'<option value="{i["id"]}">{i["name"]}</option>' for i in investors])
    company_options = '<option value="">Select Company</option>' + ''.join([f'<option value="{c["id"]}">{c["name"]}</option>' for c in companies])
    success_message = ''
    success = request.args.get('success')
    if success: success_message = f'''<div class="alert alert-success alert-dismissible fade show border-0 shadow-sm"><i class="bi bi-check-circle-fill me-2"></i>Vehicle {success} successfully!<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>'''
    vehicles_content = f'''<div class="d-flex justify-content-between align-items-center mb-4"><div><h4 class="fw-bold mb-1 text-dark"><i class="bi bi-truck-front-fill me-2 text-primary"></i>Vehicle Fleet</h4><p class="text-muted mb-0 small">Comprehensive inventory and deployment tracking</p></div><button type="button" class="btn btn-primary px-4 shadow-sm" data-bs-toggle="modal" data-bs-target="#addVehicleModal"><i class="bi bi-plus-lg me-2"></i>Add Vehicle</button></div>{success_message}<div class="card border-0 shadow-sm overflow-hidden"><div class="card-header bg-white py-3"><h6 class="mb-0 fw-bold">Active Fleet Status <span class="badge bg-light text-primary ms-2">{len(vehicles_list)} Total</span></h6></div><div class="card-body p-0">'''
    if vehicles_list:
        vehicles_content += '''<div class="table-responsive"><table class="table table-hover align-middle mb-0"><thead class="bg-light"><tr><th class="ps-4">Vehicle Details</th><th>Ownership</th><th>Deployment</th><th>Financials</th><th>Status</th><th class="text-end pe-4">Actions</th></tr></thead><tbody>'''
        for v in vehicles_list:
            status_map = {'Available':'bg-success-subtle text-success','Deployed':'bg-primary-subtle text-primary','Maintenance':'bg-warning-subtle text-warning','Inactive':'bg-danger-subtle text-danger'}
            badge_cls = status_map.get(v['status'], 'bg-light text-dark')
            profit = (v['monthly_rent_from_company'] or 0) - (v['monthly_pay_to_investor'] or 0)
            vehicles_content += f'''<tr><td class="ps-4"><div class="fw-bold text-dark">{v['reg']}</div><div class="small text-muted">{v['variant']} {v['model'] or ''} ({v['year'] or '-'})</div></td><td><div class="small fw-semibold">{v['investor_name'] or 'Company Owned'}</div><div class="small text-muted">ID: #00{v['id']}</div></td><td><div class="small fw-semibold">{v['company_name'] or 'Not Assigned'}</div><div class="small text-muted"><i class="bi bi-person me-1"></i>{v['deployed_to'] or '-'}</div></td><td><div class="small text-success">In: {v['monthly_rent_from_company'] or 0:,.0f}</div><div class="small text-danger">Out: {v['monthly_pay_to_investor'] or 0:,.0f}</div><div class="small fw-bold">P: {profit:,.0f}</div></td><td><span class="badge {badge_cls} border-0">{v['status']}</span></td><td class="text-end pe-4"><div class="btn-group"><button class="btn btn-light btn-sm border shadow-sm me-1" onclick="loadVehicleData({v['id']}, '{v['reg']}', '{v['variant']}', '{v['model'] or ''}', '{v['year'] or ''}', '{v['color'] or ''}', '{v['engine_no'] or ''}', '{v['chassis_no'] or ''}', '{v['meter_reading'] or ''}', {v['investor_id'] or 'null'}, {v['company_id'] or 'null'}, {v['monthly_rent_from_company'] or 0}, {v['monthly_pay_to_investor'] or 0}, '{v['status']}', '{v['onboarded_by'] or ''}', '{v['deployed_to'] or ''}', '{v['rent_stopped_date'] or ''}')" data-bs-toggle="modal" data-bs-target="#editVehicleModal"><i class="bi bi-pencil-square"></i></button><form method="POST" class="d-inline"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="{v['id']}"><button type="submit" class="btn btn-light btn-sm border shadow-sm text-danger" onclick="return confirm('Delete vehicle {v['reg']}?')"><i class="bi bi-trash"></i></button></form></div></td></tr>'''
        vehicles_content += '</tbody></table></div>'
    else:
        vehicles_content += '<div class="text-center py-5 text-muted"><i class="bi bi-car-front fs-1 d-block mb-3"></i>No vehicles in fleet.</div>'
    vehicles_content += '''</div></div>
    <div class="modal fade" id="addVehicleModal" tabindex="-1"><div class="modal-dialog modal-lg modal-dialog-centered"><div class="modal-content border-0 shadow"><div class="modal-header bg-dark text-white py-3"><h5 class="modal-title fw-bold"><i class="bi bi-car-front me-2"></i>Register New Vehicle</h5><button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button></div><form method="POST"><input type="hidden" name="action" value="add"><div class="modal-body p-4"><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Specifications</h6><div class="row g-3 mb-4"><div class="col-md-4"><label class="form-label fw-semibold small">Reg. Number *</label><input type="text" name="reg" id="add_vehicle_reg" class="form-control shadow-sm" placeholder="e.g. LEC-1234" required></div><div class="col-md-4"><label class="form-label fw-semibold small">Make / Variant *</label><input type="text" name="variant" id="add_vehicle_variant" class="form-control shadow-sm" placeholder="e.g. Toyota Corolla" required></div><div class="col-md-4"><label class="form-label fw-semibold small">Model (Sub-variant)</label><input type="text" name="model" id="add_vehicle_model" class="form-control shadow-sm" placeholder="e.g. GLI"></div><div class="col-md-4"><label class="form-label fw-semibold small">Year</label><input type="number" name="year" id="add_vehicle_year" class="form-control shadow-sm" placeholder="2024"></div><div class="col-md-4"><label class="form-label fw-semibold small">Color</label><input type="text" name="color" id="add_vehicle_color" class="form-control shadow-sm"></div><div class="col-md-4"><label class="form-label fw-semibold small">Current Meter Reading</label><input type="text" name="meter_reading" id="add_vehicle_meter" class="form-control shadow-sm" placeholder="KM count"></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Engine & Chassis</h6><div class="row g-3 mb-4"><div class="col-md-6"><label class="form-label fw-semibold small">Engine Number</label><input type="text" name="engine_no" id="add_vehicle_engine" class="form-control shadow-sm"></div><div class="col-md-6"><label class="form-label fw-semibold small">Chassis Number</label><input type="text" name="chassis_no" id="add_vehicle_chassis" class="form-control shadow-sm"></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Ownership & Assignment</h6><div class="row g-3 mb-4"><div class="col-md-6"><label class="form-label fw-semibold small">Investor / Owner</label><select name="investor_id" id="add_vehicle_investor" class="form-select shadow-sm">''' + investor_options + '''</select></div><div class="col-md-6"><label class="form-label fw-semibold small">Assigned To (Company)</label><select name="company_id" id="add_vehicle_company" class="form-select shadow-sm">''' + company_options + '''</select></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Financial Terms & Status</h6><div class="row g-3 mb-4"><div class="col-md-6"><label class="form-label fw-semibold small">Monthly Rent (From Company)</label><div class="input-group"><span class="input-group-text">PKR</span><input type="number" step="0.01" name="monthly_rent_from_company" id="add_vehicle_rent" class="form-control shadow-sm"></div></div><div class="col-md-6"><label class="form-label fw-semibold small">Monthly Pay (To Investor)</label><div class="input-group"><span class="input-group-text">PKR</span><input type="number" step="0.01" name="monthly_pay_to_investor" id="add_vehicle_pay" class="form-control shadow-sm"></div></div><div class="col-md-4"><label class="form-label fw-semibold small">Onboarded By</label><input type="text" name="onboarded_by" id="add_vehicle_onboarded" class="form-control shadow-sm"></div><div class="col-md-4"><label class="form-label fw-semibold small">Deployment Status</label><select name="status" id="add_vehicle_status" class="form-select shadow-sm"><option value="Available">Available</option><option value="Deployed">Deployed</option><option value="Maintenance">Maintenance</option><option value="Inactive">Inactive</option></select></div><div class="col-md-4"><label class="form-label fw-semibold small">Rent Stopped Date</label><input type="date" name="rent_stopped_date" id="add_vehicle_stopped" class="form-control shadow-sm"></div><div class="col-md-12"><label class="form-label fw-semibold small">Driver / Deployed To (Name)</label><input type="text" name="deployed_to" id="add_vehicle_deployed" class="form-control shadow-sm" placeholder="e.g. Farhan Ali"></div></div></div><div class="modal-footer bg-light border-0"><button type="button" class="btn btn-secondary px-4" data-bs-dismiss="modal">Discard</button><button type="submit" class="btn btn-primary px-4">Add to Fleet</button></div></form></div></div></div>
    <div class="modal fade" id="editVehicleModal" tabindex="-1"><div class="modal-dialog modal-lg modal-dialog-centered"><div class="modal-content border-0 shadow"><div class="modal-header bg-dark text-white py-3"><h5 class="modal-title fw-bold"><i class="bi bi-car-front me-2"></i>Update Vehicle Profile</h5><button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button></div><form method="POST"><input type="hidden" name="action" value="edit"><input type="hidden" name="id" id="edit_vehicle_id"><div class="modal-body p-4"><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Specifications</h6><div class="row g-3 mb-4"><div class="col-md-4"><label class="form-label fw-semibold small">Reg. Number *</label><input type="text" name="reg" id="edit_vehicle_reg" class="form-control shadow-sm" required></div><div class="col-md-4"><label class="form-label fw-semibold small">Make / Variant *</label><input type="text" name="variant" id="edit_vehicle_variant" class="form-control shadow-sm" required></div><div class="col-md-4"><label class="form-label fw-semibold small">Model (Sub-variant)</label><input type="text" name="model" id="edit_vehicle_model" class="form-control shadow-sm"></div><div class="col-md-4"><label class="form-label fw-semibold small">Year</label><input type="number" name="year" id="edit_vehicle_year" class="form-control shadow-sm"></div><div class="col-md-4"><label class="form-label fw-semibold small">Color</label><input type="text" name="color" id="edit_vehicle_color" class="form-control shadow-sm"></div><div class="col-md-4"><label class="form-label fw-semibold small">Current Meter Reading</label><input type="text" name="meter_reading" id="edit_vehicle_meter" class="form-control shadow-sm"></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Engine & Chassis</h6><div class="row g-3 mb-4"><div class="col-md-6"><label class="form-label fw-semibold small">Engine Number</label><input type="text" name="engine_no" id="edit_vehicle_engine" class="form-control shadow-sm"></div><div class="col-md-6"><label class="form-label fw-semibold small">Chassis Number</label><input type="text" name="chassis_no" id="edit_vehicle_chassis" class="form-control shadow-sm"></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Ownership & Assignment</h6><div class="row g-3 mb-4"><div class="col-md-6"><label class="form-label fw-semibold small">Investor / Owner</label><select name="investor_id" id="edit_vehicle_investor" class="form-select shadow-sm">''' + investor_options + '''</select></div><div class="col-md-6"><label class="form-label fw-semibold small">Assigned To (Company)</label><select name="company_id" id="edit_vehicle_company" class="form-select shadow-sm">''' + company_options + '''</select></div></div><h6 class="text-primary fw-bold border-bottom pb-2 mb-3">Financial Terms & Status</h6><div class="row g-3 mb-4"><div class="col-md-6"><label class="form-label fw-semibold small">Monthly Rent (From Company)</label><div class="input-group"><span class="input-group-text">PKR</span><input type="number" step="0.01" name="monthly_rent_from_company" id="edit_vehicle_rent" class="form-control shadow-sm"></div></div><div class="col-md-6"><label class="form-label fw-semibold small">Monthly Pay (To Investor)</label><div class="input-group"><span class="input-group-text">PKR</span><input type="number" step="0.01" name="monthly_pay_to_investor" id="edit_vehicle_pay" class="form-control shadow-sm"></div></div><div class="col-md-4"><label class="form-label fw-semibold small">Onboarded By</label><input type="text" name="onboarded_by" id="edit_vehicle_onboarded" class="form-control shadow-sm"></div><div class="col-md-4"><label class="form-label fw-semibold small">Deployment Status</label><select name="status" id="edit_vehicle_status" class="form-select shadow-sm"><option value="Available">Available</option><option value="Deployed">Deployed</option><option value="Maintenance">Maintenance</option><option value="Inactive">Inactive</option></select></div><div class="col-md-4"><label class="form-label fw-semibold small">Rent Stopped Date</label><input type="date" name="rent_stopped_date" id="edit_vehicle_stopped" class="form-control shadow-sm"></div><div class="col-md-12"><label class="form-label fw-semibold small">Driver / Deployed To (Name)</label><input type="text" name="deployed_to" id="edit_vehicle_deployed" class="form-control shadow-sm" placeholder="e.g. Farhan Ali"></div></div></div><div class="modal-footer bg-light border-0"><button type="button" class="btn btn-secondary px-4" data-bs-dismiss="modal">Discard</button><button type="submit" class="btn btn-primary px-4">Save Changes</button></div></form></div></div></div>
    <script>function loadVehicleData(id, reg, variant, model, year, color, engine, chassis, meter, investorId, companyId, rent, pay, status, onboarded, deployed, stopped) { document.getElementById('edit_vehicle_id').value = id; document.getElementById('edit_vehicle_reg').value = reg; document.getElementById('edit_vehicle_variant').value = variant; document.getElementById('edit_vehicle_model').value = model; document.getElementById('edit_vehicle_year').value = year; document.getElementById('edit_vehicle_color').value = color; document.getElementById('edit_vehicle_engine').value = engine; document.getElementById('edit_vehicle_chassis').value = chassis; document.getElementById('edit_vehicle_meter').value = meter; document.getElementById('edit_vehicle_investor').value = investorId || ""; document.getElementById('edit_vehicle_company').value = companyId || ""; document.getElementById('edit_vehicle_rent').value = rent; document.getElementById('edit_vehicle_pay').value = pay; document.getElementById('edit_vehicle_status').value = status; document.getElementById('edit_vehicle_onboarded').value = onboarded; document.getElementById('edit_vehicle_deployed').value = deployed; document.getElementById('edit_vehicle_stopped').value = stopped; }</script>'''
    return render_with_base("Vehicles", vehicles_content)

# ========== SHORT-TERM RENTALS (full original) ==========
@app.route('/short-term-rentals', methods=['GET', 'POST'])
def short_term_rentals():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    if request.method == 'POST':
        action = request.form.get('action', 'add')
        if action == 'add':
            vehicle_id = request.form['vehicle_id']
            cursor = conn.execute('SELECT investor_id, monthly_pay_to_investor FROM vehicles WHERE id = ?', (vehicle_id,))
            vehicle = cursor.fetchone()
            start_date = request.form['start_date']
            end_date = request.form['end_date']
            per_day_rate = float(request.form.get('per_day_rate', 0))
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            duration_days = (end_dt - start_dt).days
            if duration_days <= 0: duration_days = 1
            total_amount = per_day_rate * duration_days
            investor_monthly = vehicle['monthly_pay_to_investor'] if vehicle else 0
            investor_cost = (investor_monthly * duration_days / 30) if duration_days < 30 else investor_monthly
            fuel_expense = float(request.form.get('fuel_expense', 0))
            driver_cost = float(request.form.get('driver_cost', 0))
            maintenance_percentage = float(request.form.get('maintenance_percentage', 1.0))
            maintenance_cost = total_amount * (maintenance_percentage / 100)
            profit = total_amount - investor_cost - driver_cost - maintenance_cost - fuel_expense
            agent_id = request.form.get('agent_id')
            agent_commission = profit * 0.20 if agent_id and agent_id != "" else 0
            conn.execute('''INSERT INTO short_term_rentals (vehicle_id, client_name, booker_name, start_date, end_date, per_day_rate, duration_days, total_amount, fuel_expense, investor_cost, driver_cost, maintenance_percentage, profit, agent_id, agent_commission, status, driver_name, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', (vehicle_id, request.form['client_name'], request.form.get('booker_name', ''), start_date, end_date, per_day_rate, duration_days, total_amount, fuel_expense, investor_cost, driver_cost, maintenance_percentage, profit, agent_id if agent_id != "" else None, agent_commission, request.form.get('status', 'Active'), request.form.get('driver_name', ''), request.form.get('notes', '')))
            conn.commit()
            conn.close()
            return redirect('/short-term-rentals?success=added')
        elif action == 'edit':
            vehicle_id = request.form['vehicle_id']
            cursor = conn.execute('SELECT monthly_pay_to_investor FROM vehicles WHERE id = ?', (vehicle_id,))
            vehicle = cursor.fetchone()
            start_date = request.form['start_date']
            end_date = request.form['end_date']
            per_day_rate = float(request.form.get('per_day_rate', 0))
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            duration_days = (end_dt - start_dt).days
            if duration_days <= 0: duration_days = 1
            total_amount = per_day_rate * duration_days
            investor_monthly = vehicle['monthly_pay_to_investor'] if vehicle else 0
            investor_cost = (investor_monthly * duration_days / 30) if duration_days < 30 else investor_monthly
            fuel_expense = float(request.form.get('fuel_expense', 0))
            driver_cost = float(request.form.get('driver_cost', 0))
            maintenance_percentage = float(request.form.get('maintenance_percentage', 1.0))
            maintenance_cost = total_amount * (maintenance_percentage / 100)
            profit = total_amount - investor_cost - driver_cost - maintenance_cost - fuel_expense
            agent_id = request.form.get('agent_id')
            agent_commission = profit * 0.20 if agent_id and agent_id != "" else 0
            conn.execute('''UPDATE short_term_rentals SET vehicle_id=?, client_name=?, booker_name=?, start_date=?, end_date=?, per_day_rate=?, duration_days=?, total_amount=?, fuel_expense=?, investor_cost=?, driver_cost=?, maintenance_percentage=?, profit=?, agent_id=?, agent_commission=?, status=?, driver_name=?, notes=? WHERE id = ?''', (vehicle_id, request.form['client_name'], request.form.get('booker_name', ''), start_date, end_date, per_day_rate, duration_days, total_amount, fuel_expense, investor_cost, driver_cost, maintenance_percentage, profit, agent_id if agent_id != "" else None, agent_commission, request.form.get('status', 'Active'), request.form.get('driver_name', ''), request.form.get('notes', ''), request.form['id']))
            conn.commit()
            conn.close()
            return redirect('/short-term-rentals?success=updated')
        elif action == 'delete':
            conn.execute('DELETE FROM short_term_rentals WHERE id=?', (request.form['id'],))
            conn.commit()
            conn.close()
            return redirect('/short-term-rentals?success=deleted')
    rentals_list = conn.execute('''SELECT str.*, v.reg, v.variant, a.name as agent_name FROM short_term_rentals str LEFT JOIN vehicles v ON str.vehicle_id = v.id LEFT JOIN agents a ON str.agent_id = a.id ORDER BY str.start_date DESC''').fetchall()
    available_vehicles = conn.execute('SELECT id, reg, variant FROM vehicles WHERE status IN ("Available", "Deployed")').fetchall()
    agents_list = conn.execute('SELECT id, name FROM agents WHERE status = "Active"').fetchall()
    conn.close()
    vehicle_options = ''.join([f'<option value="{v["id"]}">{v["reg"]} - {v["variant"]}</option>' for v in available_vehicles])
    agent_options = '<option value="">No Agent (Direct Booking)</option>' + ''.join([f'<option value="{a["id"]}">{a["name"]}</option>' for a in agents_list])
    rentals_content = f'''<style>:root {{ --primary: #FFB800; --bg: #f8f9fc; }} .header-card {{ background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); color: white; border-radius: 20px; padding: 1.5rem 2rem; margin-bottom: 2rem; }} .table-card {{ border: none; border-radius: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.03); background: white; }} .modal-content {{ border-radius: 24px; border: none; }} .form-control, .form-select {{ border-radius: 12px; padding: 0.75rem 1rem; border: 1px solid #e2e8f0; }} .badge-modern {{ padding: 6px 12px; border-radius: 10px; font-weight: 600; font-size: 0.75rem; }} .bg-soft-success {{ background: #dcfce7; color: #15803d; }}</style><div class="container-fluid py-4"><div class="header-card d-flex justify-content-between align-items-center"><div><h2 class="fw-bold mb-1">Short-term Rentals</h2><p class="mb-0 opacity-75">Daily & Weekly Booking Management</p></div><button class="btn btn-light fw-bold" style="border-radius:12px;" data-bs-toggle="modal" data-bs-target="#addRentalModal"><i class="bi bi-plus-lg me-2"></i>New Booking</button></div><div class="table-card overflow-hidden"><div class="table-responsive"><table class="table table-hover align-middle mb-0"><thead class="bg-light"><tr><th class="ps-4">Client / Booker</th><th>Vehicle</th><th>Schedule</th><th>Financials</th><th>Status</th><th class="text-end pe-4">Actions</th></tr></thead><tbody>'''
    for rental in rentals_list:
        status_color = "success" if rental['status'] == 'Active' else "primary" if rental['status'] == 'Completed' else "warning"
        rentals_content += f'''<tr><td class="ps-4"><div class="fw-bold text-dark">{rental['client_name']}</div><div class="text-muted small">Ref: {rental['booker_name'] or 'Direct'}</div></td><td><div class="fw-bold text-primary">{rental['reg']}</div><div class="small text-muted">{rental['variant']}</div></td><td><div class="small fw-bold">{rental['start_date']}</div><div class="small text-muted">to {rental['end_date']} ({rental['duration_days']}d)</div></td><td><div class="small">Total: <strong>{rental['total_amount']:,.0f}</strong></div><div class="small text-success">Profit: +{rental['profit']:,.0f}</div></td><td><span class="badge-modern bg-soft-{status_color} text-{status_color}">{rental['status']}</span></td><td class="text-end pe-4"><button class="btn btn-light btn-sm rounded-3 me-1" onclick="loadRentalData({rental['id']}, {rental['vehicle_id']}, '{rental['client_name']}', '{rental['booker_name'] or ''}', '{rental['start_date']}', '{rental['end_date']}', {rental['per_day_rate']}, {rental['fuel_expense'] or 0}, {rental['driver_cost'] or 0}, '{rental['driver_name'] or ''}', {rental['maintenance_percentage'] or 1.0}, '{rental['agent_id'] or ''}', '{rental['status']}', `{rental['notes'] or ''}`)" data-bs-toggle="modal" data-bs-target="#editRentalModal"><i class="bi bi-pencil text-warning"></i></button><form method="POST" class="d-inline"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="{rental['id']}"><button type="submit" class="btn btn-light btn-sm rounded-3" onclick="return confirm('Archive record?')"><i class="bi bi-trash text-danger"></i></button></form></td></tr>'''
    rentals_content += f'''</tbody></table></div></div></div>
    <div class="modal fade" id="addRentalModal" tabindex="-1"><div class="modal-dialog modal-lg modal-dialog-centered"><div class="modal-content shadow"><form method="POST"><input type="hidden" name="action" value="add"><div class="modal-header border-0"><h5 class="fw-bold"><i class="bi bi-plus-circle me-2 text-primary"></i>New Rental Booking</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div><div class="modal-body p-4"><div class="row g-3"><div class="col-md-6"><label class="form-label small fw-bold">Client Name</label><input type="text" name="client_name" class="form-control" required></div><div class="col-md-6"><label class="form-label small fw-bold">Booker Name</label><input type="text" name="booker_name" class="form-control"></div><div class="col-md-7"><label class="form-label small fw-bold">Vehicle</label><select name="vehicle_id" class="form-select" required><option value="">Select Vehicle</option>{vehicle_options}</select></div><div class="col-md-5"><label class="form-label small fw-bold">Agent</label><select name="agent_id" class="form-select">{agent_options}</select></div><div class="col-md-6"><label class="form-label small fw-bold">Start Date</label><input type="date" name="start_date" class="form-control" value="{date.today()}" required></div><div class="col-md-6"><label class="form-label small fw-bold">End Date</label><input type="date" name="end_date" class="form-control" value="{date.today() + timedelta(days=1)}" required></div><div class="col-md-4"><label class="form-label small fw-bold">Daily Rate</label><input type="number" name="per_day_rate" class="form-control" required></div><div class="col-md-4"><label class="form-label small fw-bold">Fuel Cost</label><input type="number" name="fuel_expense" class="form-control" value="0"></div><div class="col-md-4"><label class="form-label small fw-bold">Driver Cost</label><input type="number" name="driver_cost" class="form-control" value="0"></div><div class="col-md-6"><label class="form-label small fw-bold">Driver Name</label><input type="text" name="driver_name" class="form-control" placeholder="Driver name if any"></div><div class="col-12"><label class="form-label small fw-bold">Notes</label><textarea name="notes" class="form-control" rows="2"></textarea></div></div></div><div class="modal-footer border-0"><button type="submit" class="btn btn-primary px-5">Generate Booking</button></div></form></div></div></div>
    <div class="modal fade" id="editRentalModal" tabindex="-1"><div class="modal-dialog modal-lg modal-dialog-centered"><div class="modal-content shadow"><form method="POST"><input type="hidden" name="action" value="edit"><input type="hidden" name="id" id="edit_rental_id"><div class="modal-header border-0"><h5 class="fw-bold text-warning"><i class="bi bi-pencil-square me-2"></i>Update Rental</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div><div class="modal-body p-4"><div class="row g-3"><div class="col-md-6"><label class="form-label small fw-bold">Client Name</label><input type="text" name="client_name" id="edit_rental_client" class="form-control" required></div><div class="col-md-6"><label class="form-label small fw-bold">Booker Name</label><input type="text" name="booker_name" id="edit_rental_booker" class="form-control"></div><div class="col-md-7"><label class="form-label small fw-bold">Vehicle</label><select name="vehicle_id" id="edit_rental_vehicle" class="form-select" required>{vehicle_options}</select></div><div class="col-md-5"><label class="form-label small fw-bold">Status</label><select name="status" id="edit_rental_status" class="form-select"><option value="Active">Active</option><option value="Completed">Completed</option><option value="Cancelled">Cancelled</option></select></div><div class="col-md-6"><label class="form-label small fw-bold">Start Date</label><input type="date" name="start_date" id="edit_rental_start" class="form-control" required></div><div class="col-md-6"><label class="form-label small fw-bold">End Date</label><input type="date" name="end_date" id="edit_rental_end" class="form-control" required></div><div class="col-md-4"><label class="form-label small fw-bold">Daily Rate</label><input type="number" name="per_day_rate" id="edit_rental_rate" class="form-control" required></div><div class="col-md-4"><label class="form-label small fw-bold">Fuel Cost</label><input type="number" name="fuel_expense" id="edit_rental_fuel" class="form-control"></div><div class="col-md-4"><label class="form-label small fw-bold">Maint. %</label><input type="number" name="maintenance_percentage" id="edit_rental_maintenance" class="form-control"></div><div class="col-md-6"><label class="form-label small fw-bold">Driver Name</label><input type="text" name="driver_name" id="edit_rental_driver_name" class="form-control"></div><div class="col-md-6"><label class="form-label small fw-bold">Driver Cost</label><input type="number" name="driver_cost" id="edit_rental_driver_cost" class="form-control"></div><div class="col-md-12"><label class="form-label small fw-bold">Agent</label><select name="agent_id" id="edit_rental_agent" class="form-select">{agent_options}</select></div><div class="col-12"><label class="form-label small fw-bold">Notes</label><textarea name="notes" id="edit_rental_notes" class="form-control" rows="2"></textarea></div></div></div><div class="modal-footer border-0"><button type="submit" class="btn btn-warning px-5 fw-bold">Save Changes</button></div></form></div></div></div>
    <script>function loadRentalData(id, vId, client, booker, start, end, rate, fuel, driverCost, driverName, maint, agent, status, notes) {{ document.getElementById('edit_rental_id').value = id; document.getElementById('edit_rental_client').value = client; document.getElementById('edit_rental_booker').value = booker; document.getElementById('edit_rental_vehicle').value = vId; document.getElementById('edit_rental_start').value = start; document.getElementById('edit_rental_end').value = end; document.getElementById('edit_rental_rate').value = rate; document.getElementById('edit_rental_fuel').value = fuel; document.getElementById('edit_rental_driver_cost').value = driverCost; document.getElementById('edit_rental_driver_name').value = driverName; document.getElementById('edit_rental_maintenance').value = maint; document.getElementById('edit_rental_agent').value = agent; document.getElementById('edit_rental_status').value = status; document.getElementById('edit_rental_notes').value = notes; }}</script>'''
    return render_with_base("Short-term Rentals", rentals_content)

# ========== AGENTS MANAGEMENT (full original) ==========
@app.route('/agents', methods=['GET', 'POST'])
def agents():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    if request.method == 'POST':
        action = request.form.get('action', 'add')
        if action == 'add':
            conn.execute('INSERT INTO agents (name, phone, email, commission_percentage, status) VALUES (?,?,?,?,?)', (request.form['name'], request.form.get('phone', ''), request.form.get('email', ''), float(request.form.get('commission_percentage', 20.0)), request.form.get('status', 'Active')))
            conn.commit()
            conn.close()
            return redirect('/agents?success=added')
        elif action == 'edit':
            conn.execute('UPDATE agents SET name=?, phone=?, email=?, commission_percentage=?, status=? WHERE id = ?', (request.form['name'], request.form.get('phone', ''), request.form.get('email', ''), float(request.form.get('commission_percentage', 20.0)), request.form.get('status', 'Active'), request.form['id']))
            conn.commit()
            conn.close()
            return redirect('/agents?success=updated')
        elif action == 'delete':
            conn.execute('DELETE FROM agents WHERE id=?', (request.form['id'],))
            conn.commit()
            conn.close()
            return redirect('/agents?success=deleted')
    agents_list = conn.execute('SELECT a.*, (SELECT COUNT(*) FROM short_term_rentals WHERE agent_id = a.id) as rental_count, (SELECT SUM(agent_commission) FROM short_term_rentals WHERE agent_id = a.id) as total_commission FROM agents a ORDER BY a.status DESC, a.name ASC').fetchall()
    conn.close()
    agents_content = f'''<style>:root {{ --primary: #FFB800; --bg: #f8f9fc; }} .header-card {{ background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); color: white; border-radius: 20px; padding: 1.5rem 2rem; margin-bottom: 2rem; }} .table-card {{ border: none; border-radius: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.03); background: white; }} .modal-content {{ border-radius: 24px; border: none; overflow: hidden; }} .form-control, .form-select {{ border-radius: 12px; padding: 0.75rem 1rem; border: 1px solid #e2e8f0; }} .badge-modern {{ padding: 6px 12px; border-radius: 10px; font-weight: 600; font-size: 0.75rem; }} .bg-soft-success {{ background: #dcfce7; color: #15803d; }} .bg-soft-secondary {{ background: #f1f5f9; color: #475569; }} .agent-icon {{ width: 40px; height: 40px; background: #eef2ff; color: #FFB800; border-radius: 10px; display: flex; align-items: center; justify-content: center; }}</style><div class="container-fluid py-4"><div class="header-card d-flex justify-content-between align-items-center"><div><h2 class="fw-bold mb-1">Agents Management</h2><p class="mb-0 opacity-75">Manage booking agents and commissions</p></div><button class="btn btn-light fw-bold" style="border-radius:12px;" data-bs-toggle="modal" data-bs-target="#addAgentModal"><i class="bi bi-plus-lg me-2"></i>Add New Agent</button></div><div class="table-card overflow-hidden"><div class="table-responsive"><table class="table table-hover align-middle mb-0"><thead class="bg-light"><tr><th class="ps-4">Agent Name</th><th>Contact Info</th><th>Commission %</th><th>Total Rentals</th><th>Total Earned</th><th>Status</th><th class="text-end pe-4">Actions</th></tr></thead><tbody>'''
    for agent in agents_list:
        status_color = "success" if agent['status'] == 'Active' else "secondary"
        total_comm = agent['total_commission'] or 0
        agents_content += f'''<tr><td class="ps-4"><div class="d-flex align-items-center"><div class="agent-icon me-3 fw-bold">{agent['name'][0]}</div><div class="fw-bold text-dark">{agent['name']}</div></div></td><td><div class="small"><i class="bi bi-telephone me-1 text-muted"></i>{agent['phone'] or 'N/A'}</div><div class="small text-muted"><i class="bi bi-envelope me-1"></i>{agent['email'] or 'N/A'}</div></td><td><span class="badge-modern bg-soft-primary text-primary">{agent['commission_percentage']}%</span></td><td><div class="fw-bold">{agent['rental_count']}</div></td><td><div class="text-success fw-bold">PKR {total_comm:,.0f}</div></td><td><span class="badge-modern bg-soft-{status_color} text-{status_color}">{agent['status']}</span></td><td class="text-end pe-4"><button class="btn btn-light btn-sm rounded-3 me-1" onclick="loadAgentData({agent['id']}, '{agent['name']}', '{agent['phone'] or ''}', '{agent['email'] or ''}', {agent['commission_percentage']}, '{agent['status']}')" data-bs-toggle="modal" data-bs-target="#editAgentModal"><i class="bi bi-pencil text-warning"></i></button><form method="POST" class="d-inline"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="{agent['id']}"><button type="submit" class="btn btn-light btn-sm rounded-3" onclick="return confirm('Remove agent?')"><i class="bi bi-trash text-danger"></i></button></form></td></tr>'''
    agents_content += f'''</tbody></table></div></div></div>
    <div class="modal fade" id="addAgentModal" tabindex="-1"><div class="modal-dialog modal-dialog-centered"><div class="modal-content"><form method="POST"><input type="hidden" name="action" value="add"><div class="modal-header border-0 bg-primary text-white p-4"><h5 class="fw-bold mb-0"><i class="bi bi-person-plus me-2"></i>Add New Agent</h5><button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button></div><div class="modal-body p-4"><div class="row g-3"><div class="col-12"><label class="form-label small fw-bold">Full Name</label><input type="text" name="name" class="form-control" placeholder="e.g. Farhan Tariq" required></div><div class="col-md-6"><label class="form-label small fw-bold">Phone Number</label><input type="tel" name="phone" class="form-control" placeholder="+92 XXX XXXXXXX"></div><div class="col-md-6"><label class="form-label small fw-bold">Email Address</label><input type="email" name="email" class="form-control" placeholder="agent@mail.com"></div><div class="col-md-6"><label class="form-label small fw-bold">Commission %</label><div class="input-group"><input type="number" step="0.1" name="commission_percentage" class="form-control" value="20.0" required><span class="input-group-text bg-light">%</span></div></div><div class="col-md-6"><label class="form-label small fw-bold">Initial Status</label><select name="status" class="form-select"><option value="Active">Active</option><option value="Inactive">Inactive</option></select></div></div></div><div class="modal-footer border-0 p-4 pt-0"><button type="submit" class="btn btn-primary w-100 fw-bold py-2">Create Agent Profile</button></div></form></div></div></div>
    <div class="modal fade" id="editAgentModal" tabindex="-1"><div class="modal-dialog modal-dialog-centered"><div class="modal-content"><form method="POST"><input type="hidden" name="action" value="edit"><input type="hidden" name="id" id="edit_agent_id"><div class="modal-header border-0 bg-warning text-dark p-4"><h5 class="fw-bold mb-0"><i class="bi bi-pencil-square me-2"></i>Update Agent Details</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div><div class="modal-body p-4"><div class="row g-3"><div class="col-12"><label class="form-label small fw-bold">Full Name</label><input type="text" name="name" id="edit_agent_name" class="form-control" required></div><div class="col-md-6"><label class="form-label small fw-bold">Phone Number</label><input type="tel" name="phone" id="edit_agent_phone" class="form-control"></div><div class="col-md-6"><label class="form-label small fw-bold">Email Address</label><input type="email" name="email" id="edit_agent_email" class="form-control"></div><div class="col-md-6"><label class="form-label small fw-bold">Commission %</label><input type="number" step="0.1" name="commission_percentage" id="edit_agent_commission" class="form-control" required></div><div class="col-md-6"><label class="form-label small fw-bold">Status</label><select name="status" id="edit_agent_status" class="form-select"><option value="Active">Active</option><option value="Inactive">Inactive</option></select></div></div></div><div class="modal-footer border-0 p-4 pt-0"><button type="submit" class="btn btn-warning w-100 fw-bold py-2">Save Changes</button></div></form></div></div></div>
    <script>function loadAgentData(id, name, phone, email, commission, status) {{ document.getElementById('edit_agent_id').value = id; document.getElementById('edit_agent_name').value = name; document.getElementById('edit_agent_phone').value = phone; document.getElementById('edit_agent_email').value = email; document.getElementById('edit_agent_commission').value = commission; document.getElementById('edit_agent_status').value = status; }}</script>'''
    return render_with_base("Agents", agents_content)

# ========== MAINTENANCE (full original) ==========
@app.route('/maintenance', methods=['GET', 'POST'])
def maintenance():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    if request.method == 'POST':
        action = request.form.get('action', 'add')
        if action == 'add':
            v_id = request.form.get('vehicle_id')
            desc = request.form.get('description')
            workshop = request.form.get('workshop', '')
            amt = float(request.form.get('amount', 0))
            m_date = request.form.get('maintenance_date')
            mileage = request.form.get('current_mileage')
            next_due = request.form.get('next_due_date')
            status = request.form.get('status', 'Completed')
            conn.execute('INSERT INTO maintenance (vehicle_id, description, workshop, amount, maintenance_date, current_mileage, next_due_date, status) VALUES (?,?,?,?,?,?,?,?)', (v_id, desc, workshop, amt, m_date, mileage, next_due, status))
            conn.commit()
            conn.close()
            return redirect('/maintenance?success=added')
        elif action == 'edit':
            m_id = request.form.get('id')
            desc = request.form.get('description')
            workshop = request.form.get('workshop', '')
            amt = float(request.form.get('amount', 0))
            status = request.form.get('status')
            conn.execute('UPDATE maintenance SET description=?, workshop=?, amount=?, status=? WHERE id=?', (desc, workshop, amt, status, m_id))
            conn.commit()
            conn.close()
            return redirect('/maintenance?success=updated')
        elif action == 'delete':
            conn.execute('DELETE FROM maintenance WHERE id=?', (request.form['id'],))
            conn.commit()
            conn.close()
            return redirect('/maintenance?success=deleted')
    records = conn.execute('SELECT m.*, v.reg, v.variant FROM maintenance m JOIN vehicles v ON m.vehicle_id = v.id ORDER BY m.maintenance_date DESC').fetchall()
    vehicles = conn.execute('SELECT id, reg, variant FROM vehicles').fetchall()
    conn.close()
    success_message = ''
    success = request.args.get('success')
    if success == 'added': success_message = '<div class="alert alert-success border-0 shadow-sm rounded-3">✨ Maintenance record added successfully!</div>'
    elif success == 'updated': success_message = '<div class="alert alert-info border-0 shadow-sm rounded-3">🔄 Record updated successfully!</div>'
    v_opts = "".join([f'<option value="{v["id"]}">{v["reg"]} - {v["variant"]}</option>' for v in vehicles])
    clean_datalist = '''<datalist id="clean_maintenance_list"><option value="Engine Oil Change"><option value="Oil Filter Replacement"><option value="AC Filter Cleaning"><option value="Air Filter Change"><option value="Brake Service"><option value="Suspension Check"></datalist>'''
    rows = ""
    for r in records:
        status_color = "success" if r['status'] == 'Completed' else "warning"
        ws = r['workshop'] if 'workshop' in r.keys() and r['workshop'] else 'Not Specified'
        rows += f'''<tr><td><div class="fw-bold text-dark">{datetime.strptime(r['maintenance_date'], '%Y-%m-%d').strftime('%d %b, %Y')}</div><small class="text-muted">{r['current_mileage']} km</small></td><td><span class="badge bg-light text-dark border">{r['reg']}</span><div class="small text-muted">{r['variant']}</div></td><td><div class="fw-semibold text-dark">{r['description']}</div><div class="small text-primary"><i class="bi bi-shop me-1"></i>{ws}</div></td><td><div class="fw-bold text-dark">Rs. {float(r['amount']):,.0f}</div></td><td><span class="badge rounded-pill bg-{status_color}-subtle text-{status_color} px-3 border border-{status_color}">{r['status']}</span></td><td class="text-end"><button class="btn btn-sm btn-light border shadow-sm rounded-3" data-bs-toggle="modal" data-bs-target="#editMModal" onclick="loadMData({r['id']}, '{r['description']}', '{ws}', {r['amount']}, '{r['status']}')"><i class="bi bi-pencil-square text-primary"></i></button></td></tr>'''
    content = f'''<style>.modal-content {{ border-radius: 20px; border: none; box-shadow: 0 15px 50px rgba(0,0,0,0.1); }} .form-control, .form-select {{ border-radius: 10px; padding: 10px 15px; border: 1px solid #e0e0e0; }} .form-control:focus {{ box-shadow: 0 0 0 4px rgba(255, 184, 0, 0.1); border-color: #FFB800; }} .btn-primary {{ border-radius: 12px; padding: 12px; font-weight: 600; background: #FFB800; border: none; color: black; }} .btn-warning {{ border-radius: 12px; padding: 12px; font-weight: 600; }} .table thead th {{ font-size: 0.8rem; text-transform: uppercase; letter-spacing: 1px; color: #64748b; padding: 15px; }} .table tbody td {{ padding: 15px; vertical-align: middle; }} .card {{ border-radius: 20px; }}</style><div class="d-flex justify-content-between align-items-center mb-4"><div><h3 class="fw-bold mb-0 text-dark">Vehicle Maintenance</h3><p class="text-muted small mb-0">Track repairs, workshops, and service history</p></div><button class="btn btn-primary shadow-sm px-4" data-bs-toggle="modal" data-bs-target="#addMModal"><i class="bi bi-plus-lg me-2"></i>New Record</button></div>{success_message}<div class="card border-0 shadow-sm overflow-hidden"><div class="table-responsive"><table class="table table-hover align-middle mb-0"><thead class="bg-light"><tr><th>Service Date</th><th>Vehicle</th><th>Description / Workshop</th><th>Total Cost</th><th>Status</th><th class="text-end">Actions</th></tr></thead><tbody>{rows if rows else '<tr><td colspan="6" class="text-center py-5 text-muted">No maintenance records found.</td></tr>'}</tbody></table></div></div>{clean_datalist}
    <div class="modal fade" id="addMModal" tabindex="-1" aria-hidden="true"><div class="modal-dialog modal-dialog-centered"><form class="modal-content" method="POST"><div class="modal-header border-0 pb-0"><h5 class="fw-bold mt-2 ms-2">Add New Maintenance</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div><input type="hidden" name="action" value="add"><div class="modal-body p-4"><div class="mb-3"><label class="form-label small fw-bold text-muted">Vehicle Selection</label><select name="vehicle_id" class="form-select shadow-sm" required>{v_opts}</select></div><div class="row"><div class="col-md-6 mb-3"><label class="form-label small fw-bold text-muted">Description</label><input type="text" name="description" class="form-control shadow-sm" list="clean_maintenance_list" placeholder="e.g. Engine Oil" required></div><div class="col-md-6 mb-3"><label class="form-label small fw-bold text-muted">Workshop</label><input type="text" name="workshop" class="form-control shadow-sm" placeholder="Workshop Name"></div></div><div class="row"><div class="col-6 mb-3"><label class="form-label small fw-bold text-muted">Cost (PKR)</label><input type="number" name="amount" class="form-control shadow-sm" placeholder="0.00" required></div><div class="col-6 mb-3"><label class="form-label small fw-bold text-muted">Current Mileage</label><input type="number" name="current_mileage" class="form-control shadow-sm" placeholder="km"></div></div><div class="row"><div class="col-6 mb-3"><label class="form-label small fw-bold text-muted">Service Date</label><input type="date" name="maintenance_date" class="form-control shadow-sm" value="{date.today()}"></div><div class="col-6 mb-3"><label class="form-label small fw-bold text-muted">Next Due Date</label><input type="date" name="next_due_date" class="form-control shadow-sm"></div></div></div><div class="modal-footer border-0 pt-0"><button type="submit" class="btn btn-primary w-100 shadow">Save Maintenance Log</button></div></form></div></div>
    <div class="modal fade" id="editMModal" tabindex="-1" aria-hidden="true"><div class="modal-dialog modal-dialog-centered"><form class="modal-content" method="POST"><div class="modal-header border-0 pb-0"><h5 class="fw-bold mt-2 ms-2 text-warning">Edit Maintenance</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div><input type="hidden" name="action" value="edit"><input type="hidden" name="id" id="edit_m_id"><div class="modal-body p-4"><div class="mb-3"><label class="form-label small fw-bold text-muted">Description</label><input type="text" name="description" id="edit_m_desc" class="form-control shadow-sm" list="clean_maintenance_list"></div><div class="mb-3"><label class="form-label small fw-bold text-muted">Workshop Name</label><input type="text" name="workshop" id="edit_m_workshop" class="form-control shadow-sm"></div><div class="row"><div class="col-6 mb-3"><label class="form-label small fw-bold text-muted">Total Cost (PKR)</label><input type="number" name="amount" id="edit_m_amt" class="form-control shadow-sm"></div><div class="col-6 mb-3"><label class="form-label small fw-bold text-muted">Status</label><select name="status" id="edit_m_status" class="form-select shadow-sm"><option value="Completed">Completed</option><option value="Pending">Pending</option></select></div></div></div><div class="modal-footer border-0 pt-0"><button type="submit" class="btn btn-warning w-100 shadow text-white">Update Record</button></div></form></div></div>
    <script>function loadMData(id, desc, workshop, amt, status) {{ document.getElementById('edit_m_id').value = id; document.getElementById('edit_m_desc').value = desc; document.getElementById('edit_m_workshop').value = workshop; document.getElementById('edit_m_amt').value = amt; document.getElementById('edit_m_status').value = status; }}</script>'''
    return render_with_base("Maintenance", content)

# ========== INVESTOR PAYMENTS (full original) ==========
@app.route('/investor-payments', methods=['GET', 'POST'])
def investor_payments():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    if request.method == 'POST':
        action = request.form.get('action', 'add')
        if action == 'add':
            conn.execute('INSERT INTO investor_payments (investor_id, vehicle_id, amount, payment_date, cheque_no, description, month_year, status, payment_method, notes) VALUES (?,?,?,?,?,?,?,?,?,?)', (request.form['investor_id'], request.form.get('vehicle_id') or None, float(request.form['amount']), request.form['payment_date'], request.form.get('cheque_no', ''), request.form.get('description', ''), request.form.get('month_year', ''), request.form.get('status', 'Pending'), request.form.get('payment_method', 'Cheque'), request.form.get('notes', '')))
            conn.commit()
            conn.close()
            return redirect('/investor-payments?success=added')
        elif action == 'edit':
            conn.execute('UPDATE investor_payments SET investor_id=?, vehicle_id=?, amount=?, payment_date=?, cheque_no=?, description=?, month_year=?, status=?, payment_method=?, notes=? WHERE id = ?', (request.form['investor_id'], request.form.get('vehicle_id') or None, float(request.form['amount']), request.form['payment_date'], request.form.get('cheque_no', ''), request.form.get('description', ''), request.form.get('month_year', ''), request.form.get('status', 'Pending'), request.form.get('payment_method', 'Cheque'), request.form.get('notes', ''), request.form['id']))
            conn.commit()
            conn.close()
            return redirect('/investor-payments?success=updated')
        elif action == 'delete':
            conn.execute('DELETE FROM investor_payments WHERE id=?', (request.form['id'],))
            conn.commit()
            conn.close()
            return redirect('/investor-payments?success=deleted')
    payments_list = conn.execute('SELECT ip.*, inv.name as investor_name, v.reg as vehicle_reg FROM investor_payments ip LEFT JOIN investors inv ON ip.investor_id = inv.id LEFT JOIN vehicles v ON ip.vehicle_id = v.id ORDER BY ip.payment_date DESC').fetchall()
    investors_list = conn.execute('SELECT id, name FROM investors WHERE status = "Active" ORDER BY name').fetchall()
    vehicles_list = conn.execute('SELECT id, reg FROM vehicles ORDER BY reg').fetchall()
    conn.close()
    investor_options = "".join([f'<option value="{i["id"]}">{i["name"]}</option>' for i in investors_list])
    vehicle_options = "".join([f'<option value="{v["id"]}">{v["reg"]}</option>' for v in vehicles_list])
    total_paid = sum(p['amount'] for p in payments_list if p['status'] == 'Completed')
    total_pending = sum(p['amount'] for p in payments_list if p['status'] == 'Pending')
    success_message = ""
    success = request.args.get('success')
    if success: success_message = f'''<div class="alert alert-success alert-dismissible fade show border-0 shadow-sm" style="border-radius:12px;"><i class="bi bi-check-circle-fill me-2"></i> Payment {success} successfully!<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>'''
    payments_content = f'''<style>.stat-card {{ background: #fff; border-radius: 15px; padding: 20px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); border-left: 5px solid #FFB800; }} .premium-table {{ background: #fff; border-radius: 15px; overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.08); }} .premium-table thead {{ background: #f8f9fa; border-bottom: 2px solid #eee; }} .form-label {{ font-weight: 600; color: #444; font-size: 0.9rem; }} .modal-content {{ border-radius: 20px; border: none; }} .btn-pill {{ border-radius: 50px; padding: 8px 25px; }}</style><div class="d-flex justify-content-between align-items-center mb-4 mt-2"><div><h3 class="fw-bold mb-0 text-dark">Investor Ledger</h3><p class="text-muted">Manage payments and financial records for vehicle owners</p></div><button type="button" class="btn btn-primary btn-pill shadow" data-bs-toggle="modal" data-bs-target="#addPaymentModal"><i class="bi bi-plus-circle me-2"></i>Record New Payment</button></div>{success_message}<div class="row g-4 mb-4"><div class="col-md-4"><div class="stat-card" style="border-left-color: #198754;"><div class="text-muted small text-uppercase fw-bold">Total Paid</div><h2 class="fw-bold mb-0 text-success">PKR {total_paid:,.0f}</h2></div></div><div class="col-md-4"><div class="stat-card" style="border-left-color: #ffc107;"><div class="text-muted small text-uppercase fw-bold">Pending Amount</div><h2 class="fw-bold mb-0 text-warning">PKR {total_pending:,.0f}</h2></div></div><div class="col-md-4"><div class="stat-card" style="border-left-color: #0dcaf0;"><div class="text-muted small text-uppercase fw-bold">Total Records</div><h2 class="fw-bold mb-0 text-info">{len(payments_list)}</h2></div></div></div><div class="premium-table"><div class="table-responsive"><table class="table table-hover align-middle mb-0"><thead><tr><th class="ps-4">Date</th><th>Investor / Partner</th><th>Vehicle</th><th>Amount</th><th>Ref / Cheque</th><th>Description</th><th>Status</th><th class="text-center">Actions</th></tr></thead><tbody>'''
    for p in payments_list:
        status_badge = '<span class="badge rounded-pill bg-success bg-opacity-10 text-success border border-success px-3">Completed</span>' if p['status'] == 'Completed' else '<span class="badge rounded-pill bg-warning bg-opacity-10 text-dark border border-warning px-3">Pending</span>'
        payments_content += f'''<tr><td class="ps-4">{p['payment_date']}</td><td><strong>{p['investor_name']}</strong><br><small class="text-muted">{p['month_year'] or ''}</small></td><td><span class="badge bg-light text-dark">{p['vehicle_reg'] or 'Multiple/N/A'}</span></td><td><span class="fw-bold">PKR {p['amount']:,.2f}</span></td><td><code>{p['cheque_no'] or 'N/A'}</code></td><td><small class="text-truncate d-inline-block" style="max-width: 150px;">{p['description'] or '-'}</small></td><td>{status_badge}</td><td class="text-center"><div class="btn-group shadow-sm"><button class="btn btn-sm btn-outline-primary" onclick="loadPaymentData({p['id']}, {p['investor_id']}, {p['vehicle_id'] or 'null'}, {p['amount']}, '{p['payment_date']}', '{p['cheque_no']}', '{p['description']}', '{p['month_year']}', '{p['status']}', '{p['payment_method']}', '{p['notes']}')" data-bs-toggle="modal" data-bs-target="#editPaymentModal"><i class="bi bi-pencil"></i></button><form method="POST" class="d-inline" onsubmit="return confirm('Delete this record?')"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="{p['id']}"><button type="submit" class="btn btn-sm btn-outline-danger"><i class="bi bi-trash"></i></button></form></div></td></tr>'''
    if not payments_list: payments_content += '<tr><td colspan="8" class="text-center py-5">No payment records found.</td></tr>'
    payments_content += f'''</tbody></table></div></div>
    <div class="modal fade" id="addPaymentModal" tabindex="-1"><div class="modal-dialog modal-lg modal-dialog-centered"><div class="modal-content shadow-lg"><div class="modal-header bg-primary text-white border-0" style="border-radius: 20px 20px 0 0;"><h5 class="modal-title fw-bold"><i class="bi bi-plus-circle me-2"></i>Record Investor Payment</h5><button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button></div><form method="POST"><input type="hidden" name="action" value="add"><div class="modal-body p-4"><div class="row g-3"><div class="col-md-6"><label class="form-label">Select Investor *</label><select name="investor_id" class="form-select border-2" required><option value="">Select Investor</option>{investor_options}</select></div><div class="col-md-6"><label class="form-label">Vehicle (Optional)</label><select name="vehicle_id" class="form-select border-2"><option value="">Multiple / All Vehicles</option>{vehicle_options}</select></div><div class="col-md-6"><label class="form-label">Amount (PKR) *</label><input type="number" step="0.01" name="amount" class="form-control border-2" required placeholder="0.00"></div><div class="col-md-6"><label class="form-label">Payment Date *</label><input type="date" name="payment_date" class="form-control border-2" required value="{date.today().isoformat()}"></div><div class="col-md-6"><label class="form-label">Payment Method</label><select name="payment_method" class="form-select border-2"><option value="Cheque">Cheque</option><option value="Cash">Cash</option><option value="Bank Transfer">Bank Transfer</option></select></div><div class="col-md-6"><label class="form-label">Cheque / Ref Number</label><input type="text" name="cheque_no" class="form-control border-2" placeholder="000000"></div><div class="col-md-6"><label class="form-label">Month/Year</label><input type="text" name="month_year" class="form-control border-2" placeholder="Nov 2025"></div><div class="col-md-6"><label class="form-label">Status</label><select name="status" class="form-select border-2"><option value="Pending">Pending</option><option value="Completed">Completed</option></select></div><div class="col-md-12"><label class="form-label">Short Description</label><input type="text" name="description" class="form-control border-2" placeholder="e.g. Monthly Profit for LX-550"></div><div class="col-md-12"><label class="form-label">Notes</label><textarea name="notes" class="form-control border-2" rows="2" placeholder="Any additional internal notes..."></textarea></div></div></div><div class="modal-footer border-0 p-4"><button type="button" class="btn btn-light px-4" data-bs-dismiss="modal">Cancel</button><button type="submit" class="btn btn-primary btn-pill shadow px-5">Record Payment</button></div></form></div></div></div>
    <div class="modal fade" id="editPaymentModal" tabindex="-1"><div class="modal-dialog modal-lg modal-dialog-centered"><div class="modal-content shadow-lg"><div class="modal-header bg-warning text-dark border-0" style="border-radius: 20px 20px 0 0;"><h5 class="modal-title fw-bold"><i class="bi bi-pencil-square me-2"></i>Edit Payment Record</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div><form method="POST"><input type="hidden" name="action" value="edit"><input type="hidden" name="id" id="edit_id"><div class="modal-body p-4"><div class="row g-3"><div class="col-md-6"><label class="form-label">Investor</label><select name="investor_id" id="edit_investor" class="form-select border-2" required>{investor_options}</select></div><div class="col-md-6"><label class="form-label">Vehicle</label><select name="vehicle_id" id="edit_vehicle" class="form-select border-2"><option value="">Multiple / All Vehicles</option>{vehicle_options}</select></div><div class="col-md-6"><label class="form-label">Amount (PKR)</label><input type="number" step="0.01" name="amount" id="edit_amount" class="form-control border-2" required></div><div class="col-md-6"><label class="form-label">Date</label><input type="date" name="payment_date" id="edit_date" class="form-control border-2" required></div><div class="col-md-6"><label class="form-label">Method</label><select name="payment_method" id="edit_method" class="form-select border-2"><option value="Cheque">Cheque</option><option value="Cash">Cash</option><option value="Bank Transfer">Bank Transfer</option></select></div><div class="col-md-6"><label class="form-label">Cheque No</label><input type="text" name="cheque_no" id="edit_cheque" class="form-control border-2"></div><div class="col-md-6"><label class="form-label">Month/Year</label><input type="text" name="month_year" id="edit_month" class="form-control border-2"></div><div class="col-md-6"><label class="form-label">Status</label><select name="status" id="edit_status" class="form-select border-2"><option value="Pending">Pending</option><option value="Completed">Completed</option></select></div><div class="col-md-12"><label class="form-label">Description</label><input type="text" name="description" id="edit_desc" class="form-control border-2"></div><div class="col-md-12"><label class="form-label">Notes</label><textarea name="notes" id="edit_notes" class="form-control border-2" rows="2"></textarea></div></div></div><div class="modal-footer border-0 p-4"><button type="submit" class="btn btn-dark w-100 btn-pill">Update Payment Record</button></div></form></div></div></div>
    <script>function loadPaymentData(id, investorId, vehicleId, amount, date, cheque, desc, month, status, method, notes) {{ document.getElementById('edit_id').value = id; document.getElementById('edit_investor').value = investorId; document.getElementById('edit_vehicle').value = vehicleId; document.getElementById('edit_amount').value = amount; document.getElementById('edit_date').value = date; document.getElementById('edit_cheque').value = cheque; document.getElementById('edit_desc').value = desc; document.getElementById('edit_month').value = month; document.getElementById('edit_status').value = status; document.getElementById('edit_method').value = method; document.getElementById('edit_notes').value = notes; }}</script>'''
    return render_with_base("Investor Payments", payments_content)

# ========== AGENT COMMISSIONS (full original) ==========
@app.route('/agent-commissions')
def agent_commissions_page():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    # Fixed: use double quotes for the outer string to avoid conflict with single quotes inside SQL
    commissions = conn.execute("SELECT ac.*, a.name as agent_name, str.client_name, str.total_amount, str.profit FROM agent_commissions ac LEFT JOIN agents a ON ac.agent_id = a.id LEFT JOIN short_term_rentals str ON ac.rental_id = str.id ORDER BY CASE WHEN ac.status = 'Pending' THEN 0 ELSE 1 END, ac.created_at DESC").fetchall()
    conn.close()
    total_paid = sum(c['amount'] for c in commissions if c['status'] == 'Paid')
    total_pending = sum(c['amount'] for c in commissions if c['status'] == 'Pending')
    total_records = len(commissions)
    commissions_content = f'''<style>.page-header {{ background: #fff; padding: 20px; border-radius: 15px; box-shadow: 0 2px 10px rgba(0,0,0,0.03); margin-bottom: 25px; }} .stat-card {{ background: #fff; border-radius: 16px; padding: 20px; border: none; box-shadow: 0 4px 15px rgba(0,0,0,0.05); transition: transform 0.3s ease; position: relative; overflow: hidden; }} .stat-card:hover {{ transform: translateY(-5px); }} .stat-card i {{ position: absolute; right: -10px; bottom: -10px; font-size: 4rem; opacity: 0.1; transform: rotate(-15deg); }} .commission-table-card {{ border-radius: 15px; border: none; box-shadow: 0 10px 30px rgba(0,0,0,0.05); }} .badge-paid {{ background: #d1fae5; color: #065f46; border: 1px solid #10b981; }} .badge-pending {{ background: #fef3c7; color: #92400e; border: 1px solid #f59e0b; }} .btn-action {{ border-radius: 8px; font-weight: 600; padding: 5px 15px; transition: 0.3s; }} .agent-name {{ font-weight: 700; color: #1e293b; }} .rental-id {{ font-family: monospace; font-size: 0.8rem; background: #f1f5f9; padding: 2px 6px; border-radius: 4px; }}</style><div class="page-header"><h3 class="fw-bold mb-0 text-dark">Agent Commissions Manager</h3><p class="text-muted mb-0 small">Automated tracking and settlement of booking commissions</p></div><div class="row g-4 mb-4"><div class="col-md-4"><div class="stat-card border-start border-4 border-success"><p class="text-muted small fw-bold text-uppercase mb-1">Total Paid</p><h2 class="fw-bold text-success mb-0">PKR {total_paid:,.0f}</h2><i class="bi bi-check-circle text-success"></i></div></div><div class="col-md-4"><div class="stat-card border-start border-4 border-warning"><p class="text-muted small fw-bold text-uppercase mb-1">Outstanding Balance</p><h2 class="fw-bold text-warning mb-0">PKR {total_pending:,.0f}</h2><i class="bi bi-clock-history text-warning"></i></div></div><div class="col-md-4"><div class="stat-card border-start border-4 border-info"><p class="text-muted small fw-bold text-uppercase mb-1">Total Records</p><h2 class="fw-bold text-info mb-0">{total_records}</h2><i class="bi bi-receipt text-info"></i></div></div></div><div class="card commission-table-card"><div class="card-body p-0"><div class="table-responsive"><table class="table table-hover align-middle mb-0"><thead class="bg-light text-muted small text-uppercase"><tr><th class="ps-4 py-3">Agent & Booking</th><th>Rental Details</th><th>Commission Calculation</th><th>Status & Date</th><th class="text-center">Action</th></tr></thead><tbody>'''
    if commissions:
        for c in commissions:
            status_badge = f'<span class="badge rounded-pill badge-paid px-3">Paid</span>' if c['status'] == 'Paid' else f'<span class="badge rounded-pill badge-pending px-3">Pending</span>'
            action_btn = ""
            if c['status'] == 'Pending':
                action_btn = f'<form method="POST" action="/update-commission-status"><input type="hidden" name="commission_id" value="{c["id"]}"><input type="hidden" name="status" value="Paid"><button type="submit" class="btn btn-success btn-sm btn-action shadow-sm"><i class="bi bi-cash-stack me-1"></i> Mark as Paid</button></form>'
            else:
                action_btn = '<span class="text-muted small"><i class="bi bi-shield-check"></i> Settlement Done</span>'
            commissions_content += f'<tr><td class="ps-4 py-3"><div class="agent-name">{c["agent_name"]}</div><small class="text-muted">Rental ID: <span class="rental-id">#STR-{c["rental_id"]}</span></small></td><td><div class="fw-bold">{c["client_name"] or "General Rental"}</div><div class="small text-muted">Profit: PKR {c["profit"] or 0:,.0f}</div></td><td><div class="fw-bold text-primary">PKR {c["amount"]:,.2f}</div><div class="small text-muted">Formula: {c["commission_percentage"]}% of profit</div></td><td>{status_badge}<br><small class="text-muted">{c["payment_date"] or "Unpaid"}</small></td><td class="text-center">{action_btn}</td></tr>'
    else:
        commissions_content += '<tr><td colspan="5" class="text-center py-5"><div class="py-4"><i class="bi bi-database-exclamation text-muted" style="font-size: 3rem;"></i><h5 class="mt-3 text-muted">No commission records found.</h5></div></td></tr>'
    commissions_content += '''</tbody></table></div></div></div>'''
    return render_with_base("Agent Commissions", commissions_content)

@app.route('/update-commission-status', methods=['POST'])
def update_commission_status():
    if not logged(): return redirect('/')
    commission_id = request.form.get('commission_id')
    new_status = request.form.get('status')
    if commission_id and new_status:
        conn = get_db_connection()
        conn.execute('UPDATE agent_commissions SET status = ?, payment_date = datetime("now", "localtime") WHERE id = ?', (new_status, commission_id))
        conn.commit()
        conn.close()
    return redirect('/agent-commissions')

# ========== PROFIT & LOSS REPORT (original with enhancements) ==========
@app.route('/reports/profit-loss')
def profit_loss_report():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    vehicle_summary = conn.execute('SELECT SUM(monthly_rent_from_company) as total_company_rent, SUM(monthly_pay_to_investor) as total_investor_payment, SUM(monthly_rent_from_company - monthly_pay_to_investor) as total_profit, COUNT(*) as vehicle_count FROM vehicles WHERE company_id IS NOT NULL AND investor_id IS NOT NULL').fetchone()
    short_term_summary = conn.execute('SELECT SUM(total_amount) as total_revenue, SUM(investor_cost + driver_cost + fuel_expense + (total_amount * maintenance_percentage / 100)) as total_costs, SUM(profit) as total_profit, SUM(agent_commission) as total_agent_commission, COUNT(*) as rental_count FROM short_term_rentals WHERE status = "Active"').fetchone()
    investor_payments = conn.execute('SELECT SUM(amount) as total FROM investor_payments WHERE status = "Completed"').fetchone()[0] or 0
    conn.close()
    v_rev = vehicle_summary['total_company_rent'] or 0
    s_rev = short_term_summary['total_revenue'] or 0
    v_prof = vehicle_summary['total_profit'] or 0
    s_prof = short_term_summary['total_profit'] or 0
    s_comm = short_term_summary['total_agent_commission'] or 0
    total_revenue = v_rev + s_rev
    total_investor_costs = investor_payments
    total_agent_commissions = s_comm
    total_costs = total_investor_costs + total_agent_commissions
    net_profit = total_revenue - total_costs
    profit_margin = (net_profit / total_revenue * 100) if total_revenue > 0 else 0
    report_content = f'''<style>.report-gradient-card {{ background: linear-gradient(135deg, #1e293b 0%, #334155 100%); color: white; border-radius: 20px; padding: 30px; margin-bottom: 30px; box-shadow: 0 10px 25px rgba(0,0,0,0.1); }} .stat-widget {{ background: #fff; border-radius: 15px; padding: 20px; border: 1px solid #f1f5f9; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); height: 100%; transition: all 0.3s ease; }} .stat-widget:hover {{ transform: translateY(-5px); box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1); }} .icon-box {{ width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; margin-bottom: 15px; }} .revenue-bg {{ background: #eef2ff; color: #4f46e5; }} .cost-bg {{ background: #fff7ed; color: #ea580c; }} .profit-bg {{ background: #f0fdf4; color: #16a34a; }} .margin-bg {{ background: #faf5ff; color: #9333ea; }} .breakdown-table th {{ font-weight: 600; color: #64748b; text-transform: uppercase; font-size: 0.75rem; letter-spacing: 0.05em; }} .formula-card {{ background: #f8fafc; border-left: 4px solid #FFB800; border-radius: 8px; }} .progress {{ height: 8px; border-radius: 4px; }}</style><div class="report-gradient-card d-flex justify-content-between align-items-center"><div><h2 class="fw-bold mb-1">Financial Performance</h2><p class="text-white-50 mb-0">ELITE VEHICLE SOLUTION Operations | Consolidated Report</p></div><div class="text-end"><span class="badge bg-success-subtle text-success p-2 px-3 rounded-pill fw-bold"><i class="bi bi-calendar3 me-2"></i>Live Real-time Data</span></div></div><div class="row g-4 mb-4"><div class="col-md-3"><div class="stat-widget"><div class="icon-box revenue-bg"><i class="bi bi-cash-coin"></i></div><p class="text-muted small fw-bold mb-1">TOTAL REVENUE</p><h3 class="fw-bold mb-0">PKR {total_revenue:,.0f}</h3><div class="progress mt-3"><div class="progress-bar bg-primary" style="width: 100%"></div></div></div></div><div class="col-md-3"><div class="stat-widget"><div class="icon-box cost-bg"><i class="bi bi-wallet2"></i></div><p class="text-muted small fw-bold mb-1">TOTAL OPERATING COSTS</p><h3 class="fw-bold mb-0">PKR {total_costs:,.0f}</h3><div class="progress mt-3"><div class="progress-bar bg-warning" style="width: {(total_costs/total_revenue*100) if total_revenue > 0 else 0:.0f}%"></div></div></div></div><div class="col-md-3"><div class="stat-widget"><div class="icon-box profit-bg"><i class="bi bi-graph-up-arrow"></i></div><p class="text-muted small fw-bold mb-1">NET OPERATING PROFIT</p><h3 class="fw-bold mb-0">PKR {net_profit:,.0f}</h3><div class="progress mt-3"><div class="progress-bar bg-success" style="width: {profit_margin:.0f}%"></div></div></div></div><div class="col-md-3"><div class="stat-widget"><div class="icon-box margin-bg"><i class="bi bi-percent"></i></div><p class="text-muted small fw-bold mb-1">NET PROFIT MARGIN</p><h3 class="fw-bold mb-0">{profit_margin:.1f}%</h3><p class="text-muted small mt-2 mb-0">Return on Revenue</p></div></div></div><div class="row g-4"><div class="col-md-6"><div class="card border-0 shadow-sm rounded-4"><div class="card-header bg-transparent border-0 pt-4 px-4"><h5 class="fw-bold mb-0">Income Streams</h5></div><div class="card-body px-4 pb-4"><table class="table breakdown-table align-middle"><thead><tr><th>Category</th><th class="text-end">Amount (PKR)</th></tr></thead><tbody><tr><td><i class="bi bi-building text-primary me-2"></i> Corporate Rentals</td><td class="text-end fw-bold">{v_rev:,.2f}</td></tr><tr><td><i class="bi bi-clock-history text-info me-2"></i> Short-term Rentals</td><td class="text-end fw-bold">{s_rev:,.2f}</td></tr></tbody><tfoot class="border-top-2"><tr class="table-light"><td class="fw-bold">Gross Income</td><td class="text-end fw-bold text-primary">{total_revenue:,.2f}</td></tr></tfoot></table></div></div></div><div class="col-md-6"><div class="card border-0 shadow-sm rounded-4"><div class="card-header bg-transparent border-0 pt-4 px-4"><h5 class="fw-bold mb-0">Expense Ledger</h5></div><div class="card-body px-4 pb-4"><table class="table breakdown-table align-middle"><thead><tr><th>Category</th><th class="text-end">Amount (PKR)</th></tr></thead><tbody><tr><td><i class="bi bi-people text-warning me-2"></i> Investor Payouts</td><td class="text-end fw-bold">{total_investor_costs:,.2f}</td></tr><tr><td><i class="bi bi-person-badge text-danger me-2"></i> Agent Commissions (20%)</td><td class="text-end fw-bold">{total_agent_commissions:,.2f}</td></tr></tbody><tfoot><tr class="table-light"><td class="fw-bold">Total Outflow</td><td class="text-end fw-bold text-danger">{total_costs:,.2f}</td></tr></tfoot></table></div></div></div><div class="col-12"><div class="card border-0 shadow-sm rounded-4"><div class="card-header bg-transparent border-0 pt-4 px-4"><h5 class="fw-bold mb-0"><i class="bi bi-calculator me-2"></i>Net Profit Derivation</h5></div><div class="card-body px-4 pb-4"><div class="row g-4"><div class="col-md-6"><div class="p-3 formula-card h-100"><small class="text-uppercase text-muted fw-bold">Corporate Net Contribution</small><h4 class="fw-bold mt-2">PKR {v_prof:,.2f}</h4><p class="text-muted small mb-0">Company Contracted Rent - Fixed Investor Payment</p></div></div><div class="col-md-6"><div class="p-3 formula-card h-100" style="border-left-color: #10b981;"><small class="text-uppercase text-muted fw-bold">Short-Term Net Contribution</small><h4 class="fw-bold mt-2">PKR {s_prof - s_comm:,.2f}</h4><p class="text-muted small mb-0">Rental Income - (Fixed Costs + 20% Agent Cut)</p></div></div></div><div class="mt-4 p-4 text-center rounded-4" style="background: #f0fdf4; border: 1px dashed #22c55e;"><h3 class="fw-bold text-success mb-1">Final Bottom Line: PKR {net_profit:,.2f}</h3><p class="text-muted mb-0 fw-medium italic">"Profitability is the result of efficiency in every mile driven."</p></div></div></div></div></div>'''
    return render_with_base("Profit & Loss Report", report_content)

# ========== CONTRACTS ==========
@app.route('/contracts')
def contracts_page():
    if not logged(): return redirect('/')
    conn = get_db_connection()
    companies = conn.execute('SELECT * FROM companies WHERE status = "Active" ORDER BY name').fetchall()
    investors = conn.execute('SELECT * FROM investors WHERE status = "Active" ORDER BY name').fetchall()
    conn.close()
    return render_template_string(CONTRACTS_PAGE, companies=companies, investors=investors, session=session, request=request)

@app.route('/contracts/company-agreement')
def company_agreement():
    if not logged(): return redirect('/')
    company_id = request.args.get('company_id')
    if not company_id: return redirect('/contracts')
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    company = conn.execute('SELECT * FROM companies WHERE id = ?', (company_id,)).fetchone()
    vehicle = None
    if company:
        try:
            vehicle = conn.execute('SELECT * FROM vehicles WHERE assigned_to = ?', (company['name'],)).fetchone()
        except: vehicle = None
    conn.close()
    if not company: return "Company not found", 404
    today = datetime.now()
    day = today.day
    if 11 <= day <= 13: suffix = 'th'
    else: suffix = {1: 'st', 2: 'nd', 3: 'rd'}.get(day % 10, 'th')
    day_str = f"{day}{suffix}"
    month_str = today.strftime("%B")
    year_str = today.strftime("%Y")
    agreement_no = str(int(datetime.now().timestamp()))[-6:]
    return render_template_string(COMPANY_AGREEMENT_TEMPLATE, company=company, vehicle=vehicle, day_str=day_str, month_str=month_str, year_str=year_str, agreement_no=agreement_no)

@app.route('/contracts/vendor-agreement')
def vendor_agreement():
    if not logged(): return redirect('/')
    investor_id = request.args.get('investor_id')
    if not investor_id: return redirect('/contracts')
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    investor = conn.execute('SELECT * FROM investors WHERE id = ?', (investor_id,)).fetchone()
    conn.close()
    if not investor: return "Investor not found", 404
    today = datetime.now()
    day = today.day
    if 11 <= day <= 13: suffix = 'th'
    else: suffix = {1: 'st', 2: 'nd', 3: 'rd'}.get(day % 10, 'th')
    day_str = f"{day}{suffix}"
    month_str = today.strftime("%B")
    year_str = today.strftime("%Y")
    return render_template_string(VENDOR_AGREEMENT_TEMPLATE, investor=investor, day_str=day_str, month_str=month_str, year_str=year_str)

# ========== INVOICES ==========
@app.route('/generate_investor_invoice_redirect', methods=['POST'])
def generate_investor_invoice_redirect():
    investor_id = request.form.get('investor_id')
    return redirect(f'/generate_investor_invoice/{investor_id}')

@app.route('/generate_company_invoice_redirect', methods=['POST'])
def generate_company_invoice_redirect():
    company_id = request.form.get('company_id')
    return redirect(f'/generate_company_invoice/{company_id}')

@app.route('/generate_investor_invoice/<int:investor_id>')
def generate_investor_invoice(investor_id):
    if not logged(): return redirect('/')
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    investor = conn.execute("SELECT * FROM investors WHERE id=?", (investor_id,)).fetchone()
    if not investor: return "Investor not found!", 404
    vehicles_rows = conn.execute("SELECT * FROM vehicles WHERE investor_id=?", (investor_id,)).fetchall()
    conn.close()
    total_rent = 0
    formatted_vehicles = []
    for v in vehicles_rows:
        v_rent = v['monthly_pay_to_investor'] or 0
        total_rent += v_rent
        formatted_vehicles.append({'company_name': v.get('make', 'Vehicle'), 'car_model': v.get('variant', ''), 'reg_no': v.get('reg', 'N/A'), 'monthly_rent': v_rent})
    today = datetime.now()
    current_date = today.strftime("%d-%b-%y")
    start_date = today.replace(day=1).strftime("%b 1, %Y")
    next_month = today.replace(day=28) + timedelta(days=4)
    last_day = next_month - timedelta(days=next_month.day)
    end_date = last_day.strftime("%b %d, %Y")
    return render_template_string(INVESTOR_INVOICE_TEMPLATE, investor=investor, vehicles=formatted_vehicles, total_rent=total_rent, current_date=current_date, start_date=start_date, end_date=end_date)

@app.route('/generate_company_invoice/<int:company_id>')
def generate_company_invoice(company_id):
    if not logged(): return redirect('/')
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    company = conn.execute("SELECT * FROM companies WHERE id=?", (company_id,)).fetchone()
    vehicles = conn.execute("SELECT * FROM vehicles WHERE company_id=?", (company_id,)).fetchall()
    total_revenue = sum(v['monthly_rent_from_company'] or 0 for v in vehicles)
    conn.close()
    today = datetime.now()
    current_date = today.strftime("%d-%b-%y")
    start_date = today.replace(day=1).strftime("%b 1, %Y")
    next_month = today.replace(day=28) + timedelta(days=4)
    last_day = next_month - timedelta(days=next_month.day)
    end_date = last_day.strftime("%b %d, %Y")
    return render_template_string(COMPANY_INVOICE_TEMPLATE, company=company, vehicles=vehicles, total_revenue=total_revenue, current_date=current_date, start_date=start_date, end_date=end_date)

# ========== RUN ==========
if __name__ == '__main__':
    print("\n" + "="*70)
    print("ELITE VEHICLE SOLUTION - UPDATED with Proposal Features")
    print("Monthly Status (Running/Workshop/Idle Days)")
    print("Deductions against Vendor or Investor")
    print("Vehicle Ledger, Vendor Summary, Investor Summary, Monthly Profit")
    print("All existing features preserved")
    print("http://localhost:5000  |  Login: admin/admin")
    print("="*70 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)