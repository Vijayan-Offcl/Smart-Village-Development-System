import re

with open(r'c:\Users\NEW\Desktop\village project\VD 1\templates\admin\projects.html', 'r', encoding='utf-8') as f:
    content = f.read()

new_css = """{% block extra_css %}
<style>
    /* Premium Animations & Styling */
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .dashboard-header {
        background: linear-gradient(135deg, #0f172a, #1e293b, #0ea5e9);
        color: white;
        padding: 50px 0;
        margin-top: 60px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        position: relative;
        overflow: hidden;
        border-bottom: 4px solid #38bdf8;
    }
    .dashboard-header::before {
        content: '';
        position: absolute;
        top: -50%; left: -50%;
        width: 200%; height: 200%;
        background: radial-gradient(circle, rgba(56,189,248,0.15) 0%, transparent 60%);
        animation: rotate 30s linear infinite;
    }
    @keyframes rotate { 100% { transform: rotate(360deg); } }
    
    .dashboard-header h2 {
        font-weight: 800;
        letter-spacing: -0.5px;
        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }
    
    .dashboard-header p {
        color: #cbd5e1;
        font-size: 1.1rem;
        margin-top: 5px;
        font-weight: 300;
    }

    .stat-card {
        background: white;
        border-radius: 20px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
        border: 1px solid rgba(226, 232, 240, 0.8);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        animation: fadeInUp 0.6s ease-out forwards;
        opacity: 0;
        position: relative;
        overflow: hidden;
    }
    .stat-card:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 20px 40px -5px rgba(14, 165, 233, 0.15);
        border-color: rgba(56, 189, 248, 0.4);
        z-index: 2;
    }
    
    /* Animation Delays */
    .row.g-3.mb-4 > div:nth-child(1) .stat-card { animation-delay: 0.1s; border-top: 4px solid #3b82f6; }
    .row.g-3.mb-4 > div:nth-child(2) .stat-card { animation-delay: 0.2s; border-top: 4px solid #f59e0b; }
    .row.g-3.mb-4 > div:nth-child(3) .stat-card { animation-delay: 0.3s; border-top: 4px solid #10b981; }
    .row.g-3.mb-4 > div:nth-child(4) .stat-card { animation-delay: 0.4s; border-top: 4px solid #ef4444; }

    .card-modern {
        background: white;
        border-radius: 20px;
        box-shadow: 0 10px 30px -5px rgba(0,0,0,0.08);
        border: 1px solid #e2e8f0;
        transition: all 0.3s ease;
        animation: fadeInUp 0.7s ease-out 0.5s forwards;
        opacity: 0;
    }
    .card-modern:hover {
        box-shadow: 0 15px 35px -5px rgba(0,0,0,0.12);
    }
    
    .table-container {
        border-radius: 20px;
        box-shadow: 0 10px 30px -5px rgba(0,0,0,0.1);
        background: white;
        overflow: hidden;
        animation: fadeInUp 0.7s ease-out 0.6s forwards;
        opacity: 0;
        border: 1px solid #e2e8f0;
    }
    .table-modern {
        width: 100%;
        margin-bottom: 0;
    }
    .table-modern thead th {
        background: #f8fafc;
        color: #475569;
        font-weight: 700;
        text-transform: uppercase;
        font-size: 0.8rem;
        letter-spacing: 1px;
        padding: 20px;
        border-bottom: 2px solid #e2e8f0;
    }
    .table-modern tbody td {
        padding: 20px;
        vertical-align: middle;
        color: #334155;
        font-weight: 500;
        border-bottom: 1px solid #f1f5f9;
        transition: all 0.3s ease;
    }
    .table-modern tbody tr {
        transition: transform 0.2s ease, box-shadow 0.2s ease, background-color 0.2s;
    }
    .table-modern tbody tr:hover {
        transform: scale(1.005);
        background: #fdfdfd;
        box-shadow: 0 5px 15px rgba(0,0,0,0.05);
        position: relative;
        z-index: 10;
    }
    .table-modern tbody tr:hover td {
        color: #0f172a;
    }
    
    /* Custom Progress bar */
    .progress {
        background: #e2e8f0;
        border-radius: 20px;
        overflow: hidden;
        box-shadow: inset 0 1px 3px rgba(0,0,0,0.1);
    }
    .progress-bar {
        border-radius: 20px;
        position: relative;
    }
    .progress-bar::after {
        content: '';
        position: absolute;
        top: 0; left: 0; bottom: 0; right: 0;
        background: linear-gradient(45deg, rgba(255,255,255,0.15) 25%, transparent 25%, transparent 50%, rgba(255,255,255,0.15) 50%, rgba(255,255,255,0.15) 75%, transparent 75%, transparent);
        background-size: 1rem 1rem;
        animation: progress-stripes 1s linear infinite;
    }
    @keyframes progress-stripes {
        from { background-position: 1rem 0; }
        to { background-position: 0 0; }
    }

    /* Badges */
    .badge-status {
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 0.5px;
    }
    
    .btn-outline-custom, .btn-primary-custom {
        backdrop-filter: blur(5px);
        transition: transform 0.2s, box-shadow 0.2s;
        border-radius: 8px;
    }
    .btn-outline-custom { background: rgba(255,255,255,0.1); color: white; border-color: rgba(255,255,255,0.3); }
    .btn-outline-custom:hover { background: white; color: #0f172a; transform: translateY(-2px); box-shadow: 0 4px 12px rgba(255,255,255,0.2); }
</style>
{% endblock %}
"""

# Replace content
if "{% block extra_css %}" not in content:
    content = content.replace('{% block content %}', new_css + '\n{% block content %}')

content = content.replace('<div class="container dashboard-section">', '<div class="dashboard-section" style="background-color: #f8fafc; min-height: 100vh; padding-bottom: 60px;">\n<div class="container">')
# Close the new div correctly before {% endblock %}
content = content.replace('{% endblock %}', '</div>\n</div>\n{% endblock %}', 1)

with open(r'c:\Users\NEW\Desktop\village project\VD 1\templates\admin\projects.html', 'w', encoding='utf-8') as f:
    f.write(content)

