"""
Advanced Module Models for Smart Village Development System
============================================================
Models for E-Governance, Agriculture, Healthcare, Education,
Employment, Waste Management, Water/Electricity, Security modules.
"""

from datetime import datetime, date
from models import db


# ═══════════════════════════════════════════════
#  1. E-GOVERNANCE MODULE
# ═══════════════════════════════════════════════

class ServiceApplication(db.Model):
    """E-Governance service applications (Ration Card, Income Cert, etc.)"""
    __tablename__ = 'service_applications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    service_type = db.Column(db.String(50), nullable=False)  # ration_card, income_cert, birth_cert, death_cert, caste_cert, land_record
    applicant_name = db.Column(db.String(100), nullable=False)
    document_details = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='submitted')  # submitted, processing, approved, rejected, delivered
    priority = db.Column(db.String(20), default='normal')  # normal, urgent
    admin_remarks = db.Column(db.Text, nullable=True)
    tracking_id = db.Column(db.String(20), unique=True, nullable=False)
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    applicant = db.relationship('User', backref='service_applications')
    
    def __repr__(self):
        return f'<ServiceApp {self.tracking_id}: {self.service_type}>'


class PanchayatMeeting(db.Model):
    """Panchayat meeting records and minutes."""
    __tablename__ = 'panchayat_meetings'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    meeting_date = db.Column(db.Date, nullable=False)
    meeting_time = db.Column(db.String(20), nullable=True)
    venue = db.Column(db.String(100), default='Panchayat Hall')
    agenda = db.Column(db.Text, nullable=False)
    minutes = db.Column(db.Text, nullable=True)
    decisions = db.Column(db.Text, nullable=True)
    attendees_count = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='scheduled')  # scheduled, completed, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Meeting {self.title}>'


class EVote(db.Model):
    """E-Voting polls for local decisions."""
    __tablename__ = 'evotes'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    option_a = db.Column(db.String(100), nullable=False)
    option_b = db.Column(db.String(100), nullable=False)
    option_c = db.Column(db.String(100), nullable=True)
    votes_a = db.Column(db.Integer, default=0)
    votes_b = db.Column(db.Integer, default=0)
    votes_c = db.Column(db.Integer, default=0)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    @property
    def total_votes(self):
        return self.votes_a + self.votes_b + self.votes_c
    
    def __repr__(self):
        return f'<EVote {self.title}>'


class VoteRecord(db.Model):
    """Track which users have voted (prevents double voting)."""
    __tablename__ = 'vote_records'
    
    id = db.Column(db.Integer, primary_key=True)
    evote_id = db.Column(db.Integer, db.ForeignKey('evotes.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    voted_at = db.Column(db.DateTime, default=datetime.utcnow)


# ═══════════════════════════════════════════════
#  2. SMART AGRICULTURE MODULE
# ═══════════════════════════════════════════════

class CropRecommendation(db.Model):
    """AI-based crop recommendations."""
    __tablename__ = 'crop_recommendations'
    
    id = db.Column(db.Integer, primary_key=True)
    crop_name = db.Column(db.String(100), nullable=False)
    crop_name_tamil = db.Column(db.String(100), nullable=True)
    season = db.Column(db.String(30), nullable=False)  # kharif, rabi, zaid
    soil_type = db.Column(db.String(50), nullable=False)
    water_requirement = db.Column(db.String(30), nullable=False)  # low, medium, high
    expected_yield = db.Column(db.String(50), nullable=True)
    duration_days = db.Column(db.Integer, nullable=True)
    best_practices = db.Column(db.Text, nullable=True)
    fertilizer_info = db.Column(db.Text, nullable=True)
    suitability_score = db.Column(db.Float, default=0.0)  # AI score 0-100
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Crop {self.crop_name}>'


class MarketPrice(db.Model):
    """Live market prices for agricultural products."""
    __tablename__ = 'market_prices'
    
    id = db.Column(db.Integer, primary_key=True)
    commodity = db.Column(db.String(100), nullable=False)
    market_name = db.Column(db.String(100), nullable=False)
    price_per_quintal = db.Column(db.Float, nullable=False)
    min_price = db.Column(db.Float, nullable=True)
    max_price = db.Column(db.Float, nullable=True)
    price_change = db.Column(db.Float, default=0.0)  # % change
    unit = db.Column(db.String(20), default='₹/Quintal')
    recorded_date = db.Column(db.Date, default=date.today)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Price {self.commodity}: ₹{self.price_per_quintal}>'


class SoilSensorData(db.Model):
    """IoT soil moisture sensor data."""
    __tablename__ = 'soil_sensor_data'
    
    id = db.Column(db.Integer, primary_key=True)
    sensor_id = db.Column(db.String(20), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    moisture_level = db.Column(db.Float, nullable=False)  # percentage
    temperature = db.Column(db.Float, nullable=True)
    ph_level = db.Column(db.Float, nullable=True)
    nitrogen = db.Column(db.Float, nullable=True)  # ppm
    phosphorus = db.Column(db.Float, nullable=True)
    potassium = db.Column(db.Float, nullable=True)
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Soil {self.sensor_id}: {self.moisture_level}%>'


# ═══════════════════════════════════════════════
#  3. SMART HEALTHCARE MODULE
# ═══════════════════════════════════════════════

class Doctor(db.Model):
    """Doctor profiles for appointments."""
    __tablename__ = 'doctors'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    qualification = db.Column(db.String(100), nullable=True)
    phone = db.Column(db.String(15), nullable=True)
    email = db.Column(db.String(100), nullable=True)
    available_days = db.Column(db.String(100), nullable=True)  # Mon,Tue,Wed
    consultation_fee = db.Column(db.Float, default=0.0)
    is_available = db.Column(db.Boolean, default=True)
    hospital = db.Column(db.String(100), default='Village Health Center')
    
    appointments = db.relationship('Appointment', backref='doctor', lazy='dynamic')
    
    def __repr__(self):
        return f'<Doctor {self.name}>'


class Appointment(db.Model):
    """Doctor appointment bookings."""
    __tablename__ = 'appointments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    appointment_date = db.Column(db.Date, nullable=False)
    appointment_time = db.Column(db.String(20), nullable=False)
    reason = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='booked')  # booked, confirmed, completed, cancelled
    notes = db.Column(db.Text, nullable=True)
    booking_type = db.Column(db.String(20), default='in_person')  # in_person, telemedicine
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    patient = db.relationship('User', backref='appointments')
    
    def __repr__(self):
        return f'<Appointment {self.id}>'


class HealthRecord(db.Model):
    """Patient health records."""
    __tablename__ = 'health_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    record_type = db.Column(db.String(50), nullable=False)  # checkup, vaccination, prescription, lab_report
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    doctor_name = db.Column(db.String(100), nullable=True)
    diagnosis = db.Column(db.Text, nullable=True)
    prescription = db.Column(db.Text, nullable=True)
    record_date = db.Column(db.Date, default=date.today)
    next_visit = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    patient = db.relationship('User', backref='health_records')
    
    def __repr__(self):
        return f'<HealthRecord {self.title}>'


class VaccinationAlert(db.Model):
    """Vaccination schedule and alerts."""
    __tablename__ = 'vaccination_alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    vaccine_name = db.Column(db.String(100), nullable=False)
    target_group = db.Column(db.String(100), nullable=False)  # children, adults, elderly, pregnant_women
    camp_date = db.Column(db.Date, nullable=False)
    venue = db.Column(db.String(100), nullable=False)
    time_slot = db.Column(db.String(50), nullable=True)
    available_doses = db.Column(db.Integer, default=0)
    registered_count = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Vaccination {self.vaccine_name}>'


# ═══════════════════════════════════════════════
#  4. SMART EDUCATION MODULE
# ═══════════════════════════════════════════════

class StudyMaterial(db.Model):
    """Online study materials and resources."""
    __tablename__ = 'study_materials'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(50), nullable=False)
    grade = db.Column(db.String(20), nullable=False)  # 1-12, diploma, degree
    material_type = db.Column(db.String(30), nullable=False)  # video, pdf, notes, quiz
    description = db.Column(db.Text, nullable=True)
    content_url = db.Column(db.String(500), nullable=True)
    instructor = db.Column(db.String(100), nullable=True)
    duration = db.Column(db.String(30), nullable=True)
    views_count = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Material {self.title}>'


class ScholarshipApp(db.Model):
    """Scholarship applications from students."""
    __tablename__ = 'scholarship_apps'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    scholarship_name = db.Column(db.String(200), nullable=False)
    institution = db.Column(db.String(200), nullable=True)
    grade_class = db.Column(db.String(30), nullable=True)
    annual_income = db.Column(db.Float, nullable=True)
    marks_percentage = db.Column(db.Float, nullable=True)
    category = db.Column(db.String(30), nullable=True)  # SC, ST, OBC, General
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    amount = db.Column(db.Float, default=0.0)
    remarks = db.Column(db.Text, nullable=True)
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    applicant = db.relationship('User', backref='scholarship_apps')
    
    def __repr__(self):
        return f'<Scholarship {self.scholarship_name}>'


class SkillCourse(db.Model):
    """Skill development courses."""
    __tablename__ = 'skill_courses'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # computer, agriculture, tailoring, electrician, plumbing
    instructor = db.Column(db.String(100), nullable=True)
    duration = db.Column(db.String(50), nullable=True)
    start_date = db.Column(db.Date, nullable=True)
    max_seats = db.Column(db.Integer, default=30)
    enrolled_count = db.Column(db.Integer, default=0)
    venue = db.Column(db.String(100), nullable=True)
    description = db.Column(db.Text, nullable=True)
    is_free = db.Column(db.Boolean, default=True)
    fee = db.Column(db.Float, default=0.0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Course {self.title}>'


# ═══════════════════════════════════════════════
#  5. WATER & ELECTRICITY MANAGEMENT
# ═══════════════════════════════════════════════

class WaterLevel(db.Model):
    """IoT water level sensor monitoring data."""
    __tablename__ = 'water_levels'
    
    id = db.Column(db.Integer, primary_key=True)
    tank_name = db.Column(db.String(100), nullable=False)
    capacity_liters = db.Column(db.Float, nullable=False)
    current_level = db.Column(db.Float, nullable=False)  # percentage
    flow_rate = db.Column(db.Float, nullable=True)  # liters/min
    status = db.Column(db.String(20), default='normal')  # normal, low, critical, overflow
    last_refill = db.Column(db.DateTime, nullable=True)
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<WaterTank {self.tank_name}: {self.current_level}%>'


class ElectricityUsage(db.Model):
    """Household electricity consumption tracking."""
    __tablename__ = 'electricity_usage'
    
    id = db.Column(db.Integer, primary_key=True)
    meter_id = db.Column(db.String(20), nullable=False)
    ward = db.Column(db.String(30), nullable=False)
    consumer_name = db.Column(db.String(100), nullable=True)
    units_consumed = db.Column(db.Float, nullable=False)
    bill_amount = db.Column(db.Float, nullable=False)
    billing_month = db.Column(db.String(20), nullable=False)
    billing_year = db.Column(db.Integer, nullable=False)
    payment_status = db.Column(db.String(20), default='unpaid')  # paid, unpaid, overdue
    due_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Electricity {self.meter_id}: {self.units_consumed} kWh>'


class PowerCutNotice(db.Model):
    """Power cut notifications."""
    __tablename__ = 'power_cut_notices'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    affected_areas = db.Column(db.String(200), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    reason = db.Column(db.String(200), nullable=True)
    notice_type = db.Column(db.String(20), default='scheduled')  # scheduled, emergency
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<PowerCut {self.title}>'


# ═══════════════════════════════════════════════
#  6. EMPLOYMENT & BUSINESS PORTAL
# ═══════════════════════════════════════════════

class JobVacancy(db.Model):
    """Local job vacancy listings."""
    __tablename__ = 'job_vacancies'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    job_type = db.Column(db.String(30), nullable=False)  # full_time, part_time, contract, daily_wage
    salary_range = db.Column(db.String(50), nullable=True)
    description = db.Column(db.Text, nullable=True)
    requirements = db.Column(db.Text, nullable=True)
    contact_info = db.Column(db.String(200), nullable=True)
    vacancies = db.Column(db.Integer, default=1)
    last_date = db.Column(db.Date, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Job {self.title}>'


class SelfHelpGroup(db.Model):
    """Self-Help Group (SHG) management."""
    __tablename__ = 'self_help_groups'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    group_type = db.Column(db.String(50), nullable=False)  # women, youth, farmers, artisans
    leader_name = db.Column(db.String(100), nullable=True)
    members_count = db.Column(db.Integer, default=0)
    monthly_saving = db.Column(db.Float, default=0.0)
    total_savings = db.Column(db.Float, default=0.0)
    loan_amount = db.Column(db.Float, default=0.0)
    activity = db.Column(db.Text, nullable=True)
    ward = db.Column(db.String(30), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    formed_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SHG {self.name}>'


class VillageProduct(db.Model):
    """Village products marketplace."""
    __tablename__ = 'village_products'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # handicraft, food, agriculture, textile
    seller_name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), default='per piece')
    description = db.Column(db.Text, nullable=True)
    contact = db.Column(db.String(100), nullable=True)
    ward = db.Column(db.String(30), nullable=True)
    in_stock = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Product {self.name}: ₹{self.price}>'


# ═══════════════════════════════════════════════
#  7. WASTE MANAGEMENT
# ═══════════════════════════════════════════════

class GarbageSchedule(db.Model):
    """Garbage collection schedule."""
    __tablename__ = 'garbage_schedules'
    
    id = db.Column(db.Integer, primary_key=True)
    ward = db.Column(db.String(30), nullable=False)
    area = db.Column(db.String(100), nullable=True)
    collection_day = db.Column(db.String(20), nullable=False)  # Monday, Tuesday, etc.
    collection_time = db.Column(db.String(30), nullable=True)
    waste_type = db.Column(db.String(30), nullable=False)  # wet, dry, hazardous, mixed
    collector_name = db.Column(db.String(100), nullable=True)
    vehicle_number = db.Column(db.String(20), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<Schedule {self.ward}: {self.collection_day}>'


class WasteComplaint(db.Model):
    """Waste management specific complaints."""
    __tablename__ = 'waste_complaints'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    complaint_type = db.Column(db.String(50), nullable=False)  # missed_collection, illegal_dump, overflow, odor
    location = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='reported')  # reported, assigned, resolved
    assigned_to = db.Column(db.String(100), nullable=True)
    resolved_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    reporter = db.relationship('User', backref='waste_complaints')
    
    def __repr__(self):
        return f'<WasteComplaint {self.complaint_type}>'


# ═══════════════════════════════════════════════
#  8. SECURITY & EMERGENCY
# ═══════════════════════════════════════════════

class EmergencyAlert(db.Model):
    """Emergency alert system."""
    __tablename__ = 'emergency_alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    alert_type = db.Column(db.String(50), nullable=False)  # fire, flood, accident, medical, crime, natural_disaster
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    location = db.Column(db.String(200), nullable=True)
    severity = db.Column(db.String(20), default='medium')  # low, medium, high, critical
    reported_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    status = db.Column(db.String(20), default='active')  # active, responding, resolved
    response_team = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime, nullable=True)
    
    reporter = db.relationship('User', backref='emergency_alerts')
    
    def __repr__(self):
        return f'<Emergency {self.alert_type}: {self.severity}>'


class CCTVCamera(db.Model):
    """CCTV camera registry for surveillance."""
    __tablename__ = 'cctv_cameras'
    
    id = db.Column(db.Integer, primary_key=True)
    camera_id = db.Column(db.String(20), unique=True, nullable=False)
    location = db.Column(db.String(100), nullable=False)
    camera_type = db.Column(db.String(30), nullable=False)  # dome, bullet, ptz
    status = db.Column(db.String(20), default='online')  # online, offline, maintenance
    resolution = db.Column(db.String(20), default='1080p')
    installed_date = db.Column(db.Date, nullable=True)
    ward = db.Column(db.String(30), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<CCTV {self.camera_id}: {self.location}>'
