# Rewrite script for reports.html
import sys

with open(r'c:\Users\NEW\Desktop\village project\VD 1\templates\admin\reports.html', 'r', encoding='utf-8') as f:
    content = f.read()

new_css = """{% block extra_css %}
<style>
    /* Premium Animations & Styling */
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(30px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .dashboard-header {
        background: linear-gradient(135deg, #0f172a, #1e293b, #312e81);
        color: white;
        padding: 50px 0;
        margin-top: 60px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        position: relative;
        overflow: hidden;
        border-bottom: 4px solid #4f46e5;
    }
    .dashboard-header::before {
        content: '';
        position: absolute;
        top: -50%; left: -50%;
        width: 200%; height: 200%;
        background: radial-gradient(circle, rgba(99,102,241,0.15) 0%, transparent 60%);
        animation: rotate 25s linear infinite;
    }
    @keyframes rotate { 100% { transform: rotate(360deg); } }
    
    .dashboard-header h2 {
        font-weight: 800;
        letter-spacing: -0.5px;
        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }
    
    .dashboard-header p {
        color: #94a3b8;
        font-size: 1.1rem;
        margin-top: 5px;
        font-weight: 300;
    }

    .export-btn {
        background: rgba(255,255,255,0.1);
        border: 1px solid rgba(255,255,255,0.2);
        color: white;
        font-weight: 600;
        border-radius: 8px;
        backdrop-filter: blur(5px);
        transition: all 0.3s ease;
    }
    .export-btn:hover {
        background: white;
        color: #0f172a;
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(255,255,255,0.2);
    }

    .dashboard-section {
        background-color: #f8fafc;
        padding: 40px 0 60px;
        min-height: 100vh;
    }

    .chart-container {
        background: white;
        border-radius: 20px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05), 0 2px 4px -1px rgba(0,0,0,0.03);
        border: 1px solid rgba(226, 232, 240, 0.8);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        animation: fadeInUp 0.7s ease-out forwards;
        opacity: 0;
        position: relative;
        z-index: 1;
    }
    .chart-container:hover {
        transform: translateY(-8px);
        box-shadow: 0 20px 40px -5px rgba(79, 70, 229, 0.15);
        border-color: rgba(99, 102, 241, 0.4);
        z-index: 2;
    }
    
    /* Staggered animation delays */
    .row:nth-of-type(1) > div:nth-child(1) .chart-container { animation-delay: 0.1s; }
    .row:nth-of-type(1) > div:nth-child(2) .chart-container { animation-delay: 0.2s; }
    .row:nth-of-type(2) > div:nth-child(1) .chart-container { animation-delay: 0.3s; }
    .row:nth-of-type(2) > div:nth-child(2) .chart-container { animation-delay: 0.4s; }
    .row:nth-of-type(3) > div:nth-child(1) .chart-container { animation-delay: 0.5s; }
    .row:nth-of-type(3) > div:nth-child(2) .chart-container { animation-delay: 0.6s; }
    
    .chart-container h6 {
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 1.1rem;
        padding-bottom: 15px;
        border-bottom: 1px dashed #cbd5e1;
    }
    .chart-container h6 i {
        color: #4f46e5;
        background: #eef2ff;
        padding: 10px;
        border-radius: 10px;
        box-shadow: inset 0 2px 4px rgba(0,0,0,0.05);
    }

    /* Table Enhancements */
    .section-header {
        margin-top: 50px;
        animation: fadeInUp 0.7s ease-out 0.7s forwards;
        opacity: 0;
    }
    .section-header h5 {
        font-weight: 800;
        color: #0f172a;
        font-size: 1.5rem;
        position: relative;
        display: inline-block;
        padding-bottom: 10px;
    }
    .section-header h5::after {
        content: '';
        position: absolute;
        bottom: 0; left: 0;
        width: 60px; height: 4px;
        background: linear-gradient(90deg, #4f46e5, #ec4899);
        border-radius: 2px;
    }

    .table-container {
        border-radius: 20px;
        box-shadow: 0 10px 30px -5px rgba(0,0,0,0.1);
        background: white;
        overflow: hidden;
        animation: fadeInUp 0.7s ease-out 0.8s forwards;
        opacity: 0;
        border: 1px solid #e2e8f0;
    }
    .table-modern {
        width: 100%;
        margin-bottom: 0;
        border-collapse: separate;
        border-spacing: 0;
    }
    .table-modern thead th {
        background: #f8fafc;
        color: #64748b;
        font-weight: 700;
        text-transform: uppercase;
        font-size: 0.8rem;
        letter-spacing: 1px;
        padding: 20px;
        border-bottom: 2px solid #e2e8f0;
        border-top: none;
    }
    .table-modern tbody td {
        padding: 20px;
        vertical-align: middle;
        color: #334155;
        font-weight: 600;
        border-bottom: 1px solid #f1f5f9;
        transition: all 0.2s ease;
    }
    .table-modern tbody tr:last-child td {
        border-bottom: none;
    }
    .table-modern tbody tr {
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .table-modern tbody tr:hover {
        transform: scale(1.01);
        background: #fff;
        box-shadow: 0 10px 20px rgba(0,0,0,0.05);
        position: relative;
        z-index: 10;
        border-radius: 8px;
    }
    .table-modern tbody tr:hover td {
        color: #0f172a;
        border-bottom-color: transparent;
    }
    
    /* Progress Bars */
    .budget-progress {
        background: #e2e8f0;
        border-radius: 20px;
        height: 12px;
        overflow: hidden;
        box-shadow: inset 0 1px 3px rgba(0,0,0,0.1);
        width: 100%;
        position: relative;
    }
    .budget-progress-bar {
        height: 100%;
        border-radius: 20px;
        transition: width 1.5s cubic-bezier(0.34, 1.56, 0.64, 1);
        position: absolute;
        left: 0; top: 0;
    }
    .budget-progress-bar::after {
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
    
    .budget-progress-bar.low { background: linear-gradient(90deg, #10b981, #34d399); box-shadow: 0 0 10px rgba(16,185,129,0.4); }
    .budget-progress-bar.medium { background: linear-gradient(90deg, #f59e0b, #fbbf24); box-shadow: 0 0 10px rgba(245,158,11,0.4); }
    .budget-progress-bar.high { background: linear-gradient(90deg, #ef4444, #f87171); box-shadow: 0 0 10px rgba(239,68,68,0.4); }

    /* Badges */
    .badge-status {
        padding: 8px 14px;
        border-radius: 30px;
        font-size: 0.8rem;
        font-weight: 800;
        letter-spacing: 0.5px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-width: 60px;
    }
    .badge-resolved { background: #dcfce7; color: #166534; border: 1px solid #bbf7d0; box-shadow: 0 2px 5px rgba(22,101,52,0.1); }
    .badge-pending { background: #fef3c7; color: #92400e; border: 1px solid #fde68a; box-shadow: 0 2px 5px rgba(146,64,14,0.1); }
    .badge-rejected { background: #fee2e2; color: #991b1b; border: 1px solid #fecaca; box-shadow: 0 2px 5px rgba(153,27,27,0.1); }
</style>
{% endblock %}
"""

# Replace content
if "{% block extra_css %}" not in content:
    content = content.replace('{% block content %}', new_css + '\n{% block content %}')

content = content.replace('button class="btn btn-outline-custom btn-sm dropdown-toggle"', 'button class="btn export-btn dropdown-toggle"')

with open(r'c:\Users\NEW\Desktop\village project\VD 1\templates\admin\reports.html', 'w', encoding='utf-8') as f:
    f.write(content)

