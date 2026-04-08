"""
Advanced Module Routes - Smart Village Development System
==========================================================
Flask Blueprint containing all routes for advanced modules:
E-Governance, Agriculture, Healthcare, Education,
Employment, Waste Management, Water/Electricity, Security, Analytics.
"""

import random
import string
from datetime import datetime, date, timedelta
from functools import wraps

from flask import (
    Blueprint, render_template, redirect, url_for, flash,
    request, jsonify
)
from flask_login import login_required, current_user
from models import db, User, Complaint, Scheme, Application, Resource, Budget, Population
from models_advanced import (
    ServiceApplication, PanchayatMeeting, EVote, VoteRecord,
    CropRecommendation, MarketPrice, SoilSensorData,
    Doctor, Appointment, HealthRecord, VaccinationAlert,
    StudyMaterial, ScholarshipApp, SkillCourse,
    WaterLevel, ElectricityUsage, PowerCutNotice,
    JobVacancy, SelfHelpGroup, VillageProduct,
    GarbageSchedule, WasteComplaint,
    EmergencyAlert, CCTVCamera
)

# Create Blueprint
modules = Blueprint('modules', __name__)


# ─── Decorators ───
def admin_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('user_dashboard'))
        return f(*args, **kwargs)
    return decorated_function


def citizen_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if current_user.role != 'citizen':
            flash('Access denied.', 'danger')
            return redirect(url_for('admin_dashboard'))
        return f(*args, **kwargs)
    return decorated_function


def generate_tracking_id():
    """Generate a unique tracking ID for service applications."""
    prefix = 'SV'
    year = datetime.now().strftime('%y')
    rand = ''.join(random.choices(string.digits, k=6))
    return f'{prefix}{year}{rand}'


# ═══════════════════════════════════════════════════════════════
#  MODULES HUB - Landing page for all modules
# ═══════════════════════════════════════════════════════════════

@modules.route('/modules')
def modules_hub():
    """Central hub listing all available modules."""
    return render_template('modules/hub.html')


# ═══════════════════════════════════════════════════════════════
#  1. E-GOVERNANCE MODULE
# ═══════════════════════════════════════════════════════════════

@modules.route('/egovernance')
def egovernance():
    """E-Governance module landing page."""
    services_count = ServiceApplication.query.count()
    meetings_count = PanchayatMeeting.query.count()
    active_polls = EVote.query.filter_by(is_active=True).count()
    recent_meetings = PanchayatMeeting.query.order_by(PanchayatMeeting.meeting_date.desc()).limit(3).all()
    return render_template('modules/egovernance.html',
                           services_count=services_count,
                           meetings_count=meetings_count,
                           active_polls=active_polls,
                           recent_meetings=recent_meetings)


@modules.route('/egovernance/apply', methods=['GET', 'POST'])
@login_required
def service_apply():
    """Apply for government services."""
    if request.method == 'POST':
        service_type = request.form.get('service_type', '')
        applicant_name = request.form.get('applicant_name', '').strip()
        document_details = request.form.get('document_details', '').strip()
        priority = request.form.get('priority', 'normal')
        
        if not service_type or not applicant_name:
            flash('Service type and applicant name are required.', 'danger')
            return render_template('modules/service_apply.html')
        
        app_record = ServiceApplication(
            user_id=current_user.id,
            service_type=service_type,
            applicant_name=applicant_name,
            document_details=document_details,
            priority=priority,
            tracking_id=generate_tracking_id()
        )
        db.session.add(app_record)
        db.session.commit()
        
        flash(f'Application submitted! Tracking ID: {app_record.tracking_id}', 'success')
        return redirect(url_for('modules.service_track'))
    
    return render_template('modules/service_apply.html')


@modules.route('/egovernance/track')
@login_required
def service_track():
    """Track service applications."""
    apps = ServiceApplication.query.filter_by(user_id=current_user.id)\
        .order_by(ServiceApplication.applied_at.desc()).all()
    return render_template('modules/service_track.html', applications=apps)


@modules.route('/egovernance/meetings')
def panchayat_meetings():
    """View panchayat meetings."""
    meetings = PanchayatMeeting.query.order_by(PanchayatMeeting.meeting_date.desc()).all()
    return render_template('modules/meetings.html', meetings=meetings)


@modules.route('/egovernance/evoting')
@login_required
def evoting():
    """E-Voting system for local polls."""
    active_polls = EVote.query.filter_by(is_active=True).all()
    # Check which polls user has already voted in
    voted_ids = [v.evote_id for v in VoteRecord.query.filter_by(user_id=current_user.id).all()]
    return render_template('modules/evoting.html', polls=active_polls, voted_ids=voted_ids)


@modules.route('/egovernance/vote/<int:poll_id>', methods=['POST'])
@login_required
def cast_vote(poll_id):
    """Cast a vote in a poll."""
    poll = EVote.query.get_or_404(poll_id)
    
    existing = VoteRecord.query.filter_by(evote_id=poll_id, user_id=current_user.id).first()
    if existing:
        flash('You have already voted in this poll.', 'warning')
        return redirect(url_for('modules.evoting'))
    
    choice = request.form.get('choice')
    if choice == 'a':
        poll.votes_a += 1
    elif choice == 'b':
        poll.votes_b += 1
    elif choice == 'c' and poll.option_c:
        poll.votes_c += 1
    else:
        flash('Invalid vote.', 'danger')
        return redirect(url_for('modules.evoting'))
    
    vote_record = VoteRecord(evote_id=poll_id, user_id=current_user.id)
    db.session.add(vote_record)
    db.session.commit()
    
    flash('Vote cast successfully!', 'success')
    return redirect(url_for('modules.evoting'))


# Admin: Manage service applications
@modules.route('/admin/services')
@admin_required
def admin_services():
    """Admin view for service applications."""
    status_filter = request.args.get('status', 'all')
    query = ServiceApplication.query
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    apps = query.order_by(ServiceApplication.applied_at.desc()).all()
    return render_template('modules/admin_services.html', applications=apps, status_filter=status_filter)


@modules.route('/admin/service/<int:app_id>/update', methods=['POST'])
@admin_required
def update_service(app_id):
    """Update service application status."""
    app_record = ServiceApplication.query.get_or_404(app_id)
    new_status = request.form.get('status')
    remarks = request.form.get('remarks', '')
    if new_status in ['submitted', 'processing', 'approved', 'rejected', 'delivered']:
        app_record.status = new_status
        app_record.admin_remarks = remarks
        db.session.commit()
        flash(f'Application {app_record.tracking_id} updated.', 'success')
    return redirect(url_for('modules.admin_services'))


# ═══════════════════════════════════════════════════════════════
#  2. SMART AGRICULTURE MODULE
# ═══════════════════════════════════════════════════════════════

@modules.route('/agriculture')
def agriculture():
    """Smart Agriculture module landing page."""
    crops = CropRecommendation.query.order_by(CropRecommendation.suitability_score.desc()).all()
    prices = MarketPrice.query.order_by(MarketPrice.recorded_date.desc()).limit(10).all()
    sensors = SoilSensorData.query.order_by(SoilSensorData.recorded_at.desc()).limit(5).all()
    return render_template('modules/agriculture.html', crops=crops, prices=prices, sensors=sensors)


@modules.route('/agriculture/crop-recommend')
def crop_recommend():
    """AI Crop recommendation page."""
    soil_type = request.args.get('soil', 'all')
    season = request.args.get('season', 'all')
    
    query = CropRecommendation.query
    if soil_type != 'all':
        query = query.filter_by(soil_type=soil_type)
    if season != 'all':
        query = query.filter_by(season=season)
    
    crops = query.order_by(CropRecommendation.suitability_score.desc()).all()
    return render_template('modules/crop_recommend.html', crops=crops, soil_type=soil_type, season=season)


@modules.route('/agriculture/market-prices')
def market_prices():
    """Market price updates."""
    prices = MarketPrice.query.order_by(MarketPrice.recorded_date.desc()).all()
    return render_template('modules/market_prices.html', prices=prices)


@modules.route('/agriculture/weather')
def weather_info():
    """Weather information page (simulated)."""
    return render_template('modules/weather.html')


@modules.route('/agriculture/soil-data')
def soil_data():
    """Soil sensor data dashboard."""
    sensors = SoilSensorData.query.order_by(SoilSensorData.recorded_at.desc()).all()
    return render_template('modules/soil_data.html', sensors=sensors)


# ═══════════════════════════════════════════════════════════════
#  3. SMART HEALTHCARE MODULE
# ═══════════════════════════════════════════════════════════════

@modules.route('/healthcare')
def healthcare():
    """Smart Healthcare module landing page."""
    doctors = Doctor.query.filter_by(is_available=True).all()
    vaccinations = VaccinationAlert.query.filter_by(is_active=True)\
        .order_by(VaccinationAlert.camp_date).all()
    return render_template('modules/healthcare.html', doctors=doctors, vaccinations=vaccinations)


@modules.route('/healthcare/book', methods=['GET', 'POST'])
@login_required
def book_appointment():
    """Book a doctor appointment."""
    if request.method == 'POST':
        doctor_id = request.form.get('doctor_id', type=int)
        appointment_date = request.form.get('appointment_date')
        appointment_time = request.form.get('appointment_time')
        reason = request.form.get('reason', '').strip()
        booking_type = request.form.get('booking_type', 'in_person')
        
        if not doctor_id or not appointment_date or not appointment_time:
            flash('Please fill in all required fields.', 'danger')
            doctors = Doctor.query.filter_by(is_available=True).all()
            return render_template('modules/book_appointment.html', doctors=doctors)
        
        appt = Appointment(
            user_id=current_user.id,
            doctor_id=doctor_id,
            appointment_date=datetime.strptime(appointment_date, '%Y-%m-%d').date(),
            appointment_time=appointment_time,
            reason=reason,
            booking_type=booking_type
        )
        db.session.add(appt)
        db.session.commit()
        
        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('modules.my_appointments'))
    
    doctors = Doctor.query.filter_by(is_available=True).all()
    return render_template('modules/book_appointment.html', doctors=doctors)


@modules.route('/healthcare/my-appointments')
@login_required
def my_appointments():
    """View user's appointments."""
    appointments = Appointment.query.filter_by(user_id=current_user.id)\
        .order_by(Appointment.appointment_date.desc()).all()
    return render_template('modules/my_appointments.html', appointments=appointments)


@modules.route('/healthcare/records')
@login_required
def health_records():
    """View health records."""
    records = HealthRecord.query.filter_by(user_id=current_user.id)\
        .order_by(HealthRecord.record_date.desc()).all()
    return render_template('modules/health_records.html', records=records)


@modules.route('/healthcare/vaccinations')
def vaccination_schedule():
    """Vaccination schedule and alerts."""
    alerts = VaccinationAlert.query.filter_by(is_active=True)\
        .order_by(VaccinationAlert.camp_date).all()
    return render_template('modules/vaccinations.html', alerts=alerts)


# ═══════════════════════════════════════════════════════════════
#  4. SMART EDUCATION MODULE
# ═══════════════════════════════════════════════════════════════

@modules.route('/education')
def education():
    """Smart Education module landing page."""
    materials = StudyMaterial.query.filter_by(is_active=True)\
        .order_by(StudyMaterial.created_at.desc()).limit(6).all()
    courses = SkillCourse.query.filter_by(is_active=True)\
        .order_by(SkillCourse.start_date).all()
    return render_template('modules/education.html', materials=materials, courses=courses)


@modules.route('/education/materials')
def study_materials():
    """Browse study materials."""
    subject = request.args.get('subject', 'all')
    grade = request.args.get('grade', 'all')
    
    query = StudyMaterial.query.filter_by(is_active=True)
    if subject != 'all':
        query = query.filter_by(subject=subject)
    if grade != 'all':
        query = query.filter_by(grade=grade)
    
    materials = query.order_by(StudyMaterial.created_at.desc()).all()
    return render_template('modules/study_materials.html', materials=materials,
                           subject=subject, grade=grade)


@modules.route('/education/scholarships', methods=['GET', 'POST'])
@login_required
def scholarships():
    """Scholarship application portal."""
    if request.method == 'POST':
        scholarship = ScholarshipApp(
            user_id=current_user.id,
            scholarship_name=request.form.get('scholarship_name', ''),
            institution=request.form.get('institution', ''),
            grade_class=request.form.get('grade_class', ''),
            annual_income=request.form.get('annual_income', 0, type=float),
            marks_percentage=request.form.get('marks_percentage', 0, type=float),
            category=request.form.get('category', 'General')
        )
        db.session.add(scholarship)
        db.session.commit()
        flash('Scholarship application submitted!', 'success')
        return redirect(url_for('modules.scholarships'))
    
    my_apps = ScholarshipApp.query.filter_by(user_id=current_user.id)\
        .order_by(ScholarshipApp.applied_at.desc()).all()
    return render_template('modules/scholarships.html', applications=my_apps)


@modules.route('/education/courses')
def skill_courses():
    """Skill development courses."""
    category = request.args.get('category', 'all')
    query = SkillCourse.query.filter_by(is_active=True)
    if category != 'all':
        query = query.filter_by(category=category)
    courses = query.order_by(SkillCourse.start_date).all()
    return render_template('modules/skill_courses.html', courses=courses, category=category)


# ═══════════════════════════════════════════════════════════════
#  5. WATER & ELECTRICITY MANAGEMENT
# ═══════════════════════════════════════════════════════════════

@modules.route('/utilities')
def utilities():
    """Water & Electricity management dashboard."""
    water_tanks = WaterLevel.query.order_by(WaterLevel.recorded_at.desc()).all()
    power_cuts = PowerCutNotice.query.filter_by(is_active=True)\
        .order_by(PowerCutNotice.start_time).all()
    
    # Group unique tanks by latest reading
    seen = set()
    unique_tanks = []
    for t in water_tanks:
        if t.tank_name not in seen:
            seen.add(t.tank_name)
            unique_tanks.append(t)
    
    return render_template('modules/utilities.html', tanks=unique_tanks, power_cuts=power_cuts)


@modules.route('/utilities/water')
def water_monitoring():
    """Detailed water level monitoring."""
    tanks = WaterLevel.query.order_by(WaterLevel.recorded_at.desc()).all()
    return render_template('modules/water_monitoring.html', tanks=tanks)


@modules.route('/utilities/electricity')
def electricity_tracking():
    """Electricity consumption tracking."""
    usage = ElectricityUsage.query.order_by(ElectricityUsage.billing_month).all()
    power_cuts = PowerCutNotice.query.filter_by(is_active=True).all()
    return render_template('modules/electricity.html', usage=usage, power_cuts=power_cuts)


# ═══════════════════════════════════════════════════════════════
#  6. EMPLOYMENT & BUSINESS PORTAL
# ═══════════════════════════════════════════════════════════════

@modules.route('/employment')
def employment():
    """Employment portal landing page."""
    jobs = JobVacancy.query.filter_by(is_active=True)\
        .order_by(JobVacancy.created_at.desc()).all()
    shgs = SelfHelpGroup.query.filter_by(is_active=True).all()
    products = VillageProduct.query.filter_by(in_stock=True)\
        .order_by(VillageProduct.created_at.desc()).limit(8).all()
    return render_template('modules/employment.html', jobs=jobs, shgs=shgs, products=products)


@modules.route('/employment/jobs')
def job_listings():
    """Browse job vacancies."""
    job_type = request.args.get('type', 'all')
    query = JobVacancy.query.filter_by(is_active=True)
    if job_type != 'all':
        query = query.filter_by(job_type=job_type)
    jobs = query.order_by(JobVacancy.created_at.desc()).all()
    return render_template('modules/jobs.html', jobs=jobs, job_type=job_type)


@modules.route('/employment/shg')
def shg_management():
    """Self-Help Group management."""
    shgs = SelfHelpGroup.query.filter_by(is_active=True).all()
    total_savings = sum(s.total_savings for s in shgs)
    total_members = sum(s.members_count for s in shgs)
    return render_template('modules/shg.html', shgs=shgs,
                           total_savings=total_savings, total_members=total_members)


@modules.route('/employment/marketplace')
def marketplace():
    """Village products marketplace."""
    category = request.args.get('category', 'all')
    query = VillageProduct.query.filter_by(in_stock=True)
    if category != 'all':
        query = query.filter_by(category=category)
    products = query.order_by(VillageProduct.created_at.desc()).all()
    return render_template('modules/marketplace.html', products=products, category=category)


# ═══════════════════════════════════════════════════════════════
#  7. WASTE MANAGEMENT MODULE
# ═══════════════════════════════════════════════════════════════

@modules.route('/waste')
def waste_management():
    """Waste management module page."""
    schedules = GarbageSchedule.query.filter_by(is_active=True).order_by(GarbageSchedule.ward).all()
    complaints = WasteComplaint.query.order_by(WasteComplaint.created_at.desc()).limit(5).all()
    
    stats = {
        'total_schedules': len(schedules),
        'total_complaints': WasteComplaint.query.count(),
        'resolved': WasteComplaint.query.filter_by(status='resolved').count(),
        'pending': WasteComplaint.query.filter_by(status='reported').count(),
    }
    return render_template('modules/waste.html', schedules=schedules,
                           complaints=complaints, stats=stats)


@modules.route('/waste/report', methods=['GET', 'POST'])
@login_required
def report_waste():
    """Report waste management issue."""
    if request.method == 'POST':
        complaint = WasteComplaint(
            user_id=current_user.id,
            complaint_type=request.form.get('complaint_type'),
            location=request.form.get('location', ''),
            description=request.form.get('description', '')
        )
        db.session.add(complaint)
        db.session.commit()
        flash('Waste complaint registered successfully!', 'success')
        return redirect(url_for('modules.waste_management'))
    
    return render_template('modules/waste_report.html')


# ═══════════════════════════════════════════════════════════════
#  8. SECURITY & SURVEILLANCE MODULE
# ═══════════════════════════════════════════════════════════════

@modules.route('/security')
def security():
    """Security & surveillance module."""
    cameras = CCTVCamera.query.filter_by(is_active=True).all()
    alerts = EmergencyAlert.query.order_by(EmergencyAlert.created_at.desc()).limit(10).all()
    
    stats = {
        'total_cameras': len(cameras),
        'online_cameras': CCTVCamera.query.filter_by(status='online', is_active=True).count(),
        'active_alerts': EmergencyAlert.query.filter_by(status='active').count(),
        'resolved_alerts': EmergencyAlert.query.filter_by(status='resolved').count(),
    }
    return render_template('modules/security.html', cameras=cameras, alerts=alerts, stats=stats)


@modules.route('/security/emergency', methods=['GET', 'POST'])
@login_required
def report_emergency():
    """Report an emergency."""
    if request.method == 'POST':
        alert = EmergencyAlert(
            alert_type=request.form.get('alert_type'),
            title=request.form.get('title', ''),
            description=request.form.get('description', ''),
            location=request.form.get('location', ''),
            severity=request.form.get('severity', 'medium'),
            reported_by=current_user.id
        )
        db.session.add(alert)
        db.session.commit()
        flash('Emergency alert sent! Response team notified.', 'danger')
        return redirect(url_for('modules.security'))
    
    return render_template('modules/emergency_report.html')


# ═══════════════════════════════════════════════════════════════
#  9. AI & ANALYTICS DASHBOARD
# ═══════════════════════════════════════════════════════════════

@modules.route('/analytics')
def analytics_dashboard():
    """Advanced AI & Data Analytics dashboard."""
    # Population data
    pop_records = Population.query.filter_by(survey_year=2026).all()
    pop_total = sum(p.total_population for p in pop_records)
    
    # Complaint stats
    complaint_stats = {
        'total': Complaint.query.count(),
        'pending': Complaint.query.filter_by(status='pending').count(),
        'resolved': Complaint.query.filter_by(status='resolved').count(),
        'in_progress': Complaint.query.filter_by(status='in_progress').count(),
    }
    
    # Budget stats
    budgets = Budget.query.filter_by(financial_year='2025-26').all()
    total_allocated = sum(b.allocated_amount for b in budgets)
    total_spent = sum(b.spent_amount for b in budgets)
    
    # Module stats
    module_stats = {
        'services': ServiceApplication.query.count(),
        'appointments': Appointment.query.count(),
        'jobs': JobVacancy.query.filter_by(is_active=True).count(),
        'products': VillageProduct.query.count(),
        'emergencies': EmergencyAlert.query.count(),
    }
    
    # Resource data
    water_data = Resource.query.filter_by(resource_type='water', year=2025).order_by(Resource.month).all()
    electricity_data = Resource.query.filter_by(resource_type='electricity', year=2025).order_by(Resource.month).all()
    
    return render_template('modules/analytics.html',
                           pop_total=pop_total, pop_records=pop_records,
                           complaint_stats=complaint_stats,
                           budgets=budgets, total_allocated=total_allocated,
                           total_spent=total_spent,
                           module_stats=module_stats,
                           water_data=water_data, electricity_data=electricity_data)


# ═══════════════════════════════════════════════════════════════
#  API ENDPOINTS FOR CHARTS
# ═══════════════════════════════════════════════════════════════

@modules.route('/api/market-prices')
def api_market_prices():
    """API: Market prices for chart."""
    prices = MarketPrice.query.order_by(MarketPrice.commodity).all()
    data = {
        'commodities': [p.commodity for p in prices],
        'prices': [p.price_per_quintal for p in prices],
        'changes': [p.price_change for p in prices],
    }
    return jsonify(data)


@modules.route('/api/water-levels')
def api_water_levels():
    """API: Water tank levels."""
    tanks = WaterLevel.query.order_by(WaterLevel.tank_name).all()
    seen = set()
    unique = []
    for t in tanks:
        if t.tank_name not in seen:
            seen.add(t.tank_name)
            unique.append(t)
    data = {
        'tanks': [t.tank_name for t in unique],
        'levels': [t.current_level for t in unique],
        'statuses': [t.status for t in unique],
    }
    return jsonify(data)


@modules.route('/api/soil-sensors')
def api_soil_sensors():
    """API: Soil sensor data."""
    sensors = SoilSensorData.query.order_by(SoilSensorData.recorded_at.desc()).limit(10).all()
    data = {
        'locations': [s.location for s in sensors],
        'moisture': [s.moisture_level for s in sensors],
        'temperature': [s.temperature for s in sensors],
        'ph': [s.ph_level for s in sensors],
    }
    return jsonify(data)


@modules.route('/api/weather')
def api_weather():
    """API: Simulated weather data for village."""
    # Simulated weather data
    data = {
        'current': {
            'temperature': 28,
            'humidity': 65,
            'wind_speed': 12,
            'condition': 'Partly Cloudy',
            'icon': 'cloud-sun',
            'rain_chance': 20,
            'uv_index': 6,
        },
        'forecast': [
            {'day': 'Today', 'high': 32, 'low': 22, 'icon': 'cloud-sun', 'rain': 20},
            {'day': 'Tomorrow', 'high': 30, 'low': 21, 'icon': 'sun', 'rain': 5},
            {'day': 'Day 3', 'high': 29, 'low': 20, 'icon': 'cloud', 'rain': 35},
            {'day': 'Day 4', 'high': 27, 'low': 19, 'icon': 'cloud-rain', 'rain': 70},
            {'day': 'Day 5', 'high': 31, 'low': 22, 'icon': 'sun', 'rain': 10},
        ],
        'advisory': 'Good conditions for sowing Rabi crops. Moderate rainfall expected in 3 days — prepare fields for water harvesting.'
    }
    return jsonify(data)
