"""
AI & Data Analytics Dashboard Routes
======================================
Blueprint providing advanced AI analytics and dashboard visualization features.
"""

import json
from datetime import datetime, date, timedelta
from functools import wraps

from flask import Blueprint, render_template, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user

from models import db, User, Complaint, Scheme, Resource, Population
from models_dashboard import DevelopmentProject

analytics_bp = Blueprint('analytics', __name__)

def admin_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('user_dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@analytics_bp.route('/admin/ai-analytics')
@admin_required
def ai_dashboard():
    """Main AI Data Analytics Dashboard"""
    
    # 1. Gather Some Real Data where possible
    total_citizens = User.query.filter_by(role='citizen').count()
    real_complaints = Complaint.query.count()
    projects = DevelopmentProject.query.all()
    pop_records = Population.query.filter_by(survey_year=2026).all()
    total_population = sum(p.total_population for p in pop_records) if pop_records else 5430
    
    # Generate predictive/AI data for charts (mix of real + simulated AI models)
    
    # Real-Time Monitoring Values
    realtime_data = {
        'population': total_population,
        'water_level': '68%',
        'air_quality': '42 AQI (Good)',
        'electricity': '1240 kWh/day',
        'waste_collected': '85%',
        'emergency_status': 'Normal'
    }
    
    # Smart Recommendations 
    recommendations = [
        "Infrastructure Upgrade: Suggest allocating 15% more budget to road repairs in North Ward based on recent complaint surge.",
        "Resource Allocation: Water levels in Tank B dropping faster than predicted. Divert supply from Tank A.",
        "Environmental Action: Suggest organizing a tree planting drive to reduce CO2 emission spikes in the industrial sector.",
        "Health Alert: Minor uptick in water-borne diseases predicted due to upcoming monsoon season. Pre-emptive health camp advised."
    ]

    return render_template(
        'admin/ai_analytics.html',
        realtime=realtime_data,
        recommendations=recommendations,
        total_projects=len(projects),
        complaint_count=real_complaints
    )

@analytics_bp.route('/api/ai-analytics/data')
@admin_required
def api_ai_data():
    """Returns JSON data for all Chart.js visualizations on the AI dashboard"""
    
    # 1. Population Analytics
    population_growth = [5100, 5250, 5320, 5430, 5580, 5700]  # Past 4 yrs + 2 AI predicted
    migration_in = [120, 150, 90, 80, 110]
    migration_out = [80, 70, 100, 120, 90]
    
    # 2. Agriculture Analytics
    crop_yield_prediction = {
        'labels': ['Wheat', 'Rice', 'Sugarcane', 'Cotton', 'Maize'],
        'values': [85, 92, 78, 65, 88] # AI Confidence score or yield ton/hectare
    }
    
    # 3. Water Management Analytics
    water_usage = [12000, 15000, 18000, 14000, 13000, 16000] # Monthly usage in Liters
    groundwater_levels = [45, 43, 40, 38, 41, 44] # ft below ground level
    
    # 4. Energy Consumption
    energy_usage = [3200, 3500, 3800, 4100, 3900, 3600] # kWh
    solar_production = [800, 950, 1100, 1250, 1400, 1100]
    
    # 5. CO2 Emissions
    co2_emissions = [450, 480, 510, 490, 460, 440] # kg CO2
    
    # 6. Health & Disease Prediction
    disease_outbreak_risk = {
        'labels': ['Dengue', 'Malaria', 'Typhoid', 'Flu', 'Cholera'],
        'values': [65, 40, 20, 85, 10] # Risk percentage
    }
    
    # 7. Waste Management
    waste_types = {
        'labels': ['Organic', 'Plastic', 'Recyclable', 'Hazardous'],
        'values': [55, 25, 15, 5] # percentages
    }
    
    # 8. Transportation & Traffic
    vehicle_distribution = {
        'labels': ['Two-Wheelers', 'Cars', 'Tractors', 'Public Transport', 'Commercial'],
        'values': [450, 120, 85, 15, 40]
    }
    
    # 10. Development Projects Completion
    project_progress = {
        'labels': ['Road Upgrades', 'New School', 'Hospital Exp', 'Solar Install'],
        'values': [85, 40, 15, 95]
    }
    
    # 11. Citizen Feedback Sentiment
    sentiment_analysis = {
        'labels': ['Positive', 'Neutral', 'Negative'],
        'values': [60, 25, 15]
    }
    
    return jsonify({
        'population': {
            'labels': ['2021', '2022', '2023', '2024', '2025 (AI)', '2026 (AI)'],
            'growth': population_growth,
            'migration': {'in': migration_in, 'out': migration_out}
        },
        'agriculture': crop_yield_prediction,
        'water': {
            'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            'usage': water_usage,
            'groundwater': groundwater_levels
        },
        'energy': {
            'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            'usage': energy_usage,
            'solar': solar_production
        },
        'environment': {
            'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            'co2': co2_emissions
        },
        'health': disease_outbreak_risk,
        'waste': waste_types,
        'transportation': vehicle_distribution,
        'projects': project_progress,
        'sentiment': sentiment_analysis
    })
