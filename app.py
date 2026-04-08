"""
Smart Village Development System - Main Application
====================================================
Flask web application for managing village development activities.
Provides role-based access for admins and citizens with modules for
complaint management, scheme tracking, resource monitoring, and analytics.

Author: Final Year Project
Version: 1.0.0
"""

import os

from datetime import datetime, date
from functools import wraps

from flask import (  # pyre-ignore
    Flask, render_template, redirect, url_for, flash,
    request, jsonify, session
)
from flask_login import (  # pyre-ignore
    LoginManager, login_user, logout_user,
    login_required, current_user
)

from config import config  # pyre-ignore
from models import db, User, Complaint, Scheme, Application, Resource, Announcement, Budget, Population  # pyre-ignore
import models_advanced  # pyre-ignore  # noqa - import so SQLAlchemy discovers all advanced models
import models_population  # pyre-ignore  # noqa - import so SQLAlchemy discovers population models
import models_dashboard  # pyre-ignore  # noqa - import so SQLAlchemy discovers dashboard models


# ─────────────────────────────────────────────
# Application Factory
# ─────────────────────────────────────────────

def create_app(config_name='default'):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    
    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Register Blueprints
    from routes_modules import modules  # pyre-ignore
    app.register_blueprint(modules)
    
    from routes_population import pop_mgmt  # pyre-ignore
    app.register_blueprint(pop_mgmt)
    
    from routes_admin_dashboard import admin_ext  # pyre-ignore
    app.register_blueprint(admin_ext)
    
    from routes_analytics import analytics_bp  # pyre-ignore
    app.register_blueprint(analytics_bp)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app


# Create application instance
app = create_app()


# ─────────────────────────────────────────────
# Custom Decorators
# ─────────────────────────────────────────────

def admin_required(f):
    """Decorator to restrict access to admin users only."""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('user_dashboard'))
        return f(*args, **kwargs)
    return decorated_function


def citizen_required(f):
    """Decorator to restrict access to citizen users only."""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if current_user.role != 'citizen':
            flash('Access denied.', 'danger')
            return redirect(url_for('admin_dashboard'))
        return f(*args, **kwargs)
    return decorated_function


# ─────────────────────────────────────────────
# Context Processors
# ─────────────────────────────────────────────

@app.context_processor
def inject_now():
    """Inject current datetime into all templates."""
    return {'now': datetime.utcnow()}


# ═══════════════════════════════════════════════
#  PUBLIC ROUTES
# ═══════════════════════════════════════════════

@app.route('/')
def index():
    """Landing page - public homepage."""
    announcements = Announcement.query.filter_by(is_active=True)\
        .order_by(Announcement.created_at.desc()).limit(5).all()
    schemes = Scheme.query.filter_by(is_active=True)\
        .order_by(Scheme.created_at.desc()).limit(6).all()
    
    # Statistics for the landing page
    stats = {
        'total_users': User.query.filter_by(role='citizen').count(),
        'total_complaints': Complaint.query.count(),
        'resolved_complaints': Complaint.query.filter_by(status='resolved').count(),
        'active_schemes': Scheme.query.filter_by(is_active=True).count()
    }
    return render_template('index.html', announcements=announcements,
                           schemes=schemes, stats=stats)


@app.route('/about')
def about():
    """About page with village information."""
    return render_template('about.html')


# ═══════════════════════════════════════════════
#  AUTHENTICATION ROUTES
# ═══════════════════════════════════════════════

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page and authentication handler."""
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('user_dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        # Input validation
        if not email or not password:
            flash('Please fill in all fields.', 'warning')
            return render_template('auth/login.html')
        
        # Find user by email
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            if not user.is_active:
                flash('Your account has been deactivated. Contact admin.', 'danger')
                return render_template('auth/login.html')
            
            login_user(user)
            flash(f'Welcome back, {user.name}!', 'success')
            
            # Redirect based on role
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
    
    return render_template('auth/login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page for new citizens."""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        errors = []
        if not name or not email or not password:
            errors.append('Name, email, and password are required.')
        if password != confirm_password:
            errors.append('Passwords do not match.')
        if len(password) < 6:
            errors.append('Password must be at least 6 characters long.')
        if User.query.filter_by(email=email).first():
            errors.append('This email is already registered.')
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('auth/register.html')
        
        # Create new user
        user = User(
            name=name,
            email=email,
            phone=phone,
            address=address,
            role='citizen'
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('auth/register.html')


@app.route('/logout')
@login_required
def logout():
    """Logout the current user."""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


# ═══════════════════════════════════════════════
#  ADMIN ROUTES
# ═══════════════════════════════════════════════

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    """Admin dashboard with overview statistics and charts."""
    # Population stats
    population_records = Population.query.filter_by(survey_year=2026).all()
    total_population = sum(p.total_population for p in population_records)
    
    stats = {
        'total_users': User.query.filter_by(role='citizen').count(),
        'total_complaints': Complaint.query.count(),
        'pending_complaints': Complaint.query.filter_by(status='pending').count(),
        'resolved_complaints': Complaint.query.filter_by(status='resolved').count(),
        'in_progress_complaints': Complaint.query.filter_by(status='in_progress').count(),
        'total_schemes': Scheme.query.count(),
        'active_schemes': Scheme.query.filter_by(is_active=True).count(),
        'total_applications': Application.query.count(),
        'pending_applications': Application.query.filter_by(status='pending').count(),
        'total_announcements': Announcement.query.count(),
        'total_population': total_population,
    }
    
    # Recent complaints
    recent_complaints = Complaint.query.order_by(
        Complaint.created_at.desc()).limit(5).all()
    
    # Recent applications
    recent_applications = Application.query.order_by(
        Application.applied_at.desc()).limit(5).all()
    
    # Budget data
    budgets = Budget.query.filter_by(financial_year='2025-26').all()
    
    return render_template('admin/dashboard.html', stats=stats,
                           recent_complaints=recent_complaints,
                           recent_applications=recent_applications,
                           budgets=budgets)


@app.route('/admin/complaints')
@admin_required
def admin_complaints():
    """Admin view for all complaints with filtering."""
    status_filter = request.args.get('status', 'all')
    category_filter = request.args.get('category', 'all')
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)
    
    query = Complaint.query
    
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    if category_filter != 'all':
        query = query.filter_by(category=category_filter)
    if search:
        query = query.filter(Complaint.title.ilike(f'%{search}%'))
    
    complaints = query.order_by(Complaint.created_at.desc())\
        .paginate(page=page, per_page=10, error_out=False)
    
    return render_template('admin/complaints.html', complaints=complaints,
                           status_filter=status_filter,
                           category_filter=category_filter, search=search)


@app.route('/admin/complaint/<int:complaint_id>/update', methods=['POST'])
@admin_required
def update_complaint(complaint_id):
    """Update complaint status and remarks (admin action)."""
    complaint = Complaint.query.get_or_404(complaint_id)
    new_status = request.form.get('status')
    remarks = request.form.get('remarks', '')
    
    if new_status in ['pending', 'in_progress', 'resolved', 'rejected']:
        complaint.status = new_status
        complaint.admin_remarks = remarks
        complaint.updated_at = datetime.utcnow()
        db.session.commit()
        flash(f'Complaint #{complaint_id} updated to {new_status}.', 'success')
    else:
        flash('Invalid status.', 'danger')
    
    return redirect(url_for('admin_complaints'))


@app.route('/admin/schemes')
@admin_required
def admin_schemes():
    """Admin view for managing government schemes."""
    page = request.args.get('page', 1, type=int)
    schemes = Scheme.query.order_by(Scheme.created_at.desc())\
        .paginate(page=page, per_page=10, error_out=False)
    return render_template('admin/schemes.html', schemes=schemes)


@app.route('/admin/scheme/add', methods=['GET', 'POST'])
@admin_required
def add_scheme():
    """Add a new government scheme."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        eligibility = request.form.get('eligibility', '').strip()
        benefits = request.form.get('benefits', '').strip()
        department = request.form.get('department', '').strip()
        last_date_str = request.form.get('last_date', '')
        
        if not name or not description or not eligibility:
            flash('Please fill in all required fields.', 'danger')
            return render_template('admin/scheme_form.html', scheme=None)
        
        last_date = None
        if last_date_str:
            try:
                last_date = datetime.strptime(last_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format.', 'danger')
                return render_template('admin/scheme_form.html', scheme=None)
        
        scheme = Scheme(
            name=name,
            description=description,
            eligibility=eligibility,
            benefits=benefits,
            department=department,
            last_date=last_date
        )
        db.session.add(scheme)
        db.session.commit()
        
        flash('Scheme added successfully!', 'success')
        return redirect(url_for('admin_schemes'))
    
    return render_template('admin/scheme_form.html', scheme=None)


@app.route('/admin/scheme/<int:scheme_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_scheme(scheme_id):
    """Edit an existing government scheme."""
    scheme = Scheme.query.get_or_404(scheme_id)
    
    if request.method == 'POST':
        scheme.name = request.form.get('name', '').strip()
        scheme.description = request.form.get('description', '').strip()
        scheme.eligibility = request.form.get('eligibility', '').strip()
        scheme.benefits = request.form.get('benefits', '').strip()
        scheme.department = request.form.get('department', '').strip()
        last_date_str = request.form.get('last_date', '')
        
        if last_date_str:
            try:
                scheme.last_date = datetime.strptime(last_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        is_active = request.form.get('is_active')
        scheme.is_active = is_active == 'on'
        
        db.session.commit()
        flash('Scheme updated successfully!', 'success')
        return redirect(url_for('admin_schemes'))
    
    return render_template('admin/scheme_form.html', scheme=scheme)


@app.route('/admin/scheme/<int:scheme_id>/delete', methods=['POST'])
@admin_required
def delete_scheme(scheme_id):
    """Delete a government scheme."""
    scheme = Scheme.query.get_or_404(scheme_id)
    db.session.delete(scheme)
    db.session.commit()
    flash('Scheme deleted successfully!', 'success')
    return redirect(url_for('admin_schemes'))


@app.route('/admin/applications')
@admin_required
def admin_applications():
    """Admin view for scheme applications."""
    status_filter = request.args.get('status', 'all')
    page = request.args.get('page', 1, type=int)
    
    query = Application.query
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    applications = query.order_by(Application.applied_at.desc())\
        .paginate(page=page, per_page=10, error_out=False)
    
    return render_template('admin/applications.html',
                           applications=applications,
                           status_filter=status_filter)


@app.route('/admin/application/<int:app_id>/update', methods=['POST'])
@admin_required
def update_application(app_id):
    """Update application status (approve/reject)."""
    application = Application.query.get_or_404(app_id)
    new_status = request.form.get('status')
    remarks = request.form.get('remarks', '')
    
    if new_status in ['approved', 'rejected', 'pending']:
        application.status = new_status
        application.remarks = remarks
        application.updated_at = datetime.utcnow()
        db.session.commit()
        flash(f'Application #{app_id} {new_status}.', 'success')
    
    return redirect(url_for('admin_applications'))


@app.route('/admin/resources')
@admin_required
def admin_resources():
    """Admin view for resource monitoring."""
    resource_type = request.args.get('type', 'all')
    
    query = Resource.query
    if resource_type != 'all':
        query = query.filter_by(resource_type=resource_type)
    
    resources = query.order_by(Resource.recorded_at.desc()).all()
    
    return render_template('admin/resources.html', resources=resources,
                           resource_type=resource_type)


@app.route('/admin/resource/add', methods=['GET', 'POST'])
@admin_required
def add_resource():
    """Add a new resource record."""
    if request.method == 'POST':
        resource_type = request.form.get('resource_type')
        area = request.form.get('area', '').strip()
        usage_value = request.form.get('usage_value', type=float)
        unit = request.form.get('unit', '').strip()
        month = request.form.get('month', '').strip()
        year = request.form.get('year', type=int)
        
        if not resource_type or not usage_value or not month or not year:
            flash('Please fill in all required fields.', 'danger')
            return render_template('admin/resource_form.html')
        
        resource = Resource(
            resource_type=resource_type,
            area=area,
            usage_value=usage_value,
            unit=unit,
            month=month,
            year=year
        )
        db.session.add(resource)
        db.session.commit()
        
        flash('Resource record added!', 'success')
        return redirect(url_for('admin_resources'))
    
    return render_template('admin/resource_form.html')


@app.route('/admin/announcements')
@admin_required
def admin_announcements():
    """Admin view for managing announcements."""
    announcements = Announcement.query.order_by(
        Announcement.created_at.desc()).all()
    return render_template('admin/announcements.html',
                           announcements=announcements)


@app.route('/admin/announcement/add', methods=['GET', 'POST'])
@admin_required
def add_announcement():
    """Add a new announcement."""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        category = request.form.get('category', 'general')
        
        if not title or not content:
            flash('Title and content are required.', 'danger')
            return render_template('admin/announcement_form.html', announcement=None)
        
        announcement = Announcement(
            title=title,
            content=content,
            category=category
        )
        db.session.add(announcement)
        db.session.commit()
        
        flash('Announcement published!', 'success')
        return redirect(url_for('admin_announcements'))
    
    return render_template('admin/announcement_form.html', announcement=None)


@app.route('/admin/announcement/<int:ann_id>/delete', methods=['POST'])
@admin_required
def delete_announcement(ann_id):
    """Delete an announcement."""
    announcement = Announcement.query.get_or_404(ann_id)
    db.session.delete(announcement)
    db.session.commit()
    flash('Announcement deleted.', 'success')
    return redirect(url_for('admin_announcements'))


@app.route('/admin/users')
@admin_required
def admin_users():
    """Admin view for user management."""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = User.query
    if search:
        query = query.filter(
            (User.name.ilike(f'%{search}%')) |
            (User.email.ilike(f'%{search}%'))
        )
    
    users = query.order_by(User.created_at.desc())\
        .paginate(page=page, per_page=10, error_out=False)
    
    return render_template('admin/users.html', users=users, search=search)


@app.route('/admin/reports')
@admin_required
def admin_reports():
    """Admin analytics and reports page with charts."""
    # Complaint statistics
    complaint_stats = {
        'pending': Complaint.query.filter_by(status='pending').count(),
        'in_progress': Complaint.query.filter_by(status='in_progress').count(),
        'resolved': Complaint.query.filter_by(status='resolved').count(),
        'rejected': Complaint.query.filter_by(status='rejected').count(),
    }
    
    # Complaint category distribution
    categories = ['water', 'electricity', 'road', 'sanitation', 'other']
    category_stats = {}
    for cat in categories:
        category_stats[cat] = Complaint.query.filter_by(category=cat).count()
    
    # Budget utilization
    budgets = Budget.query.filter_by(financial_year='2025-26').all()
    
    # Resource data for charts
    water_data = Resource.query.filter_by(
        resource_type='water', year=2025
    ).order_by(Resource.month).all()
    
    electricity_data = Resource.query.filter_by(
        resource_type='electricity', year=2025
    ).order_by(Resource.month).all()
    
    waste_data = Resource.query.filter_by(
        resource_type='waste', year=2025
    ).order_by(Resource.month).all()
    
    # Application statistics
    app_stats = {
        'pending': Application.query.filter_by(status='pending').count(),
        'approved': Application.query.filter_by(status='approved').count(),
        'rejected': Application.query.filter_by(status='rejected').count(),
    }
    
    # Population summary for reports
    pop_records = Population.query.filter_by(survey_year=2026).all()
    pop_summary = {
        'total': sum(p.total_population for p in pop_records),
        'male': sum(p.male_count for p in pop_records),
        'female': sum(p.female_count for p in pop_records),
        'children': sum(p.children_0_14 for p in pop_records),
        'youth': sum(p.youth_15_29 for p in pop_records),
        'adults': sum(p.adults_30_59 for p in pop_records),
        'seniors': sum(p.seniors_60_plus for p in pop_records),
        'households': sum(p.households for p in pop_records),
    }
    
    return render_template('admin/reports.html',
                           complaint_stats=complaint_stats,
                           category_stats=category_stats,
                           pop_summary=pop_summary,
                           budgets=budgets,
                           water_data=water_data,
                           electricity_data=electricity_data,
                           waste_data=waste_data,
                           app_stats=app_stats)


# ═══════════════════════════════════════════════
#  CITIZEN / USER ROUTES
# ═══════════════════════════════════════════════

@app.route('/user/dashboard')
@citizen_required
def user_dashboard():
    """Citizen dashboard with personal activity summary."""
    my_complaints = Complaint.query.filter_by(user_id=current_user.id)\
        .order_by(Complaint.created_at.desc()).limit(5).all()
    my_applications = Application.query.filter_by(user_id=current_user.id)\
        .order_by(Application.applied_at.desc()).limit(5).all()
    
    stats = {
        'my_complaints': Complaint.query.filter_by(user_id=current_user.id).count(),
        'my_pending': Complaint.query.filter_by(
            user_id=current_user.id, status='pending').count(),
        'my_resolved': Complaint.query.filter_by(
            user_id=current_user.id, status='resolved').count(),
        'my_applications': Application.query.filter_by(
            user_id=current_user.id).count(),
    }
    
    announcements = Announcement.query.filter_by(is_active=True)\
        .order_by(Announcement.created_at.desc()).limit(3).all()
    
    return render_template('user/dashboard.html', stats=stats,
                           my_complaints=my_complaints,
                           my_applications=my_applications,
                           announcements=announcements)


@app.route('/user/complaints')
@citizen_required
def user_complaints():
    """View user's own complaints."""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', 'all')
    
    query = Complaint.query.filter_by(user_id=current_user.id)
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    complaints = query.order_by(Complaint.created_at.desc())\
        .paginate(page=page, per_page=10, error_out=False)
    
    return render_template('user/complaints.html', complaints=complaints,
                           status_filter=status_filter)


@app.route('/user/complaint/new', methods=['GET', 'POST'])
@citizen_required
def new_complaint():
    """Submit a new complaint."""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', 'other')
        priority = request.form.get('priority', 'medium')
        
        if not title or not description:
            flash('Title and description are required.', 'danger')
            return render_template('user/complaint_form.html')
        
        complaint = Complaint(
            user_id=current_user.id,
            title=title,
            description=description,
            category=category,
            priority=priority
        )
        db.session.add(complaint)
        db.session.commit()
        
        flash('Complaint submitted successfully!', 'success')
        return redirect(url_for('user_complaints'))
    
    return render_template('user/complaint_form.html')


@app.route('/user/schemes')
@citizen_required
def user_schemes():
    """View available government schemes."""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = Scheme.query.filter_by(is_active=True)
    if search:
        query = query.filter(Scheme.name.ilike(f'%{search}%'))
    
    schemes = query.order_by(Scheme.created_at.desc())\
        .paginate(page=page, per_page=9, error_out=False)
    
    # Get user's existing applications
    applied_scheme_ids = [a.scheme_id for a in
        Application.query.filter_by(user_id=current_user.id).all()]
    
    return render_template('user/schemes.html', schemes=schemes,
                           applied_scheme_ids=applied_scheme_ids, search=search)


@app.route('/user/scheme/<int:scheme_id>/apply', methods=['POST'])
@citizen_required
def apply_scheme(scheme_id):
    """Apply for a government scheme."""
    scheme = Scheme.query.get_or_404(scheme_id)
    
    # Check if already applied
    existing = Application.query.filter_by(
        scheme_id=scheme_id, user_id=current_user.id).first()
    if existing:
        flash('You have already applied for this scheme.', 'warning')
        return redirect(url_for('user_schemes'))
    
    application = Application(
        scheme_id=scheme_id,
        user_id=current_user.id
    )
    db.session.add(application)
    db.session.commit()
    
    flash(f'Application submitted for "{scheme.name}"!', 'success')
    return redirect(url_for('user_schemes'))


@app.route('/user/applications')
@citizen_required
def user_applications():
    """View user's scheme applications."""
    page = request.args.get('page', 1, type=int)
    applications = Application.query.filter_by(user_id=current_user.id)\
        .order_by(Application.applied_at.desc())\
        .paginate(page=page, per_page=10, error_out=False)
    
    return render_template('user/applications.html', applications=applications)


@app.route('/user/profile', methods=['GET', 'POST'])
@citizen_required
def user_profile():
    """View and update user profile."""
    if request.method == 'POST':
        current_user.name = request.form.get('name', '').strip()
        current_user.phone = request.form.get('phone', '').strip()
        current_user.address = request.form.get('address', '').strip()
        
        new_password = request.form.get('new_password', '')
        if new_password:
            if len(new_password) < 6:
                flash('Password must be at least 6 characters.', 'danger')
                return render_template('user/profile.html')
            current_user.set_password(new_password)
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
    
    return render_template('user/profile.html')


# ═══════════════════════════════════════════════
#  POPULATION / PEOPLE CALCULATION ROUTES
# ═══════════════════════════════════════════════

@app.route('/admin/population')
@admin_required
def admin_population():
    """Admin view for managing population records."""
    year_filter = request.args.get('year', '2026', type=str)
    ward_filter = request.args.get('ward', 'all')
    
    query = Population.query
    if year_filter != 'all':
        query = query.filter_by(survey_year=int(year_filter))
    if ward_filter != 'all':
        query = query.filter_by(ward=ward_filter)
    
    records = query.order_by(Population.ward).all()
    
    # Calculate aggregates
    totals = {
        'population': sum(r.total_population for r in records),
        'male': sum(r.male_count for r in records),
        'female': sum(r.female_count for r in records),
        'households': sum(r.households for r in records),
        'children': sum(r.children_0_14 for r in records),
        'youth': sum(r.youth_15_29 for r in records),
        'adults': sum(r.adults_30_59 for r in records),
        'seniors': sum(r.seniors_60_plus for r in records),
    }
    if totals['male'] > 0:
        totals['gender_ratio'] = round((totals['female'] / totals['male']) * 1000)
    else:
        totals['gender_ratio'] = 0
    if totals['households'] > 0:
        totals['avg_household'] = round(totals['population'] / totals['households'], 1)  # pyre-ignore
    else:
        totals['avg_household'] = 0
    
    # Get distinct wards for filter
    all_wards = db.session.query(Population.ward).distinct().order_by(Population.ward).all()
    wards = [w[0] for w in all_wards]
    
    return render_template('admin/population.html', records=records,
                           totals=totals, year_filter=year_filter,
                           ward_filter=ward_filter, wards=wards)


@app.route('/admin/population/add', methods=['GET', 'POST'])
@admin_required
def add_population():
    """Add a new population record for a ward."""
    if request.method == 'POST':
        ward = request.form.get('ward', '').strip()
        area_name = request.form.get('area_name', '').strip()
        male_count = request.form.get('male_count', 0, type=int)
        female_count = request.form.get('female_count', 0, type=int)
        children_0_14 = request.form.get('children_0_14', 0, type=int)
        youth_15_29 = request.form.get('youth_15_29', 0, type=int)
        adults_30_59 = request.form.get('adults_30_59', 0, type=int)
        seniors_60_plus = request.form.get('seniors_60_plus', 0, type=int)
        households = request.form.get('households', 0, type=int)
        literacy_rate = request.form.get('literacy_rate', 0.0, type=float)
        survey_year = request.form.get('survey_year', 2026, type=int)
        
        if not ward:
            flash('Ward name is required.', 'danger')
            return render_template('admin/population_form.html', record=None)
        
        # Validate age group totals match gender totals
        total_by_gender = male_count + female_count
        total_by_age = children_0_14 + youth_15_29 + adults_30_59 + seniors_60_plus
        if total_by_age != total_by_gender:
            flash(f'Age group total ({total_by_age}) must match gender total ({total_by_gender}).', 'warning')
            return render_template('admin/population_form.html', record=None)
        
        record = Population(
            ward=ward,
            area_name=area_name,
            male_count=male_count,
            female_count=female_count,
            children_0_14=children_0_14,
            youth_15_29=youth_15_29,
            adults_30_59=adults_30_59,
            seniors_60_plus=seniors_60_plus,
            households=households,
            literacy_rate=literacy_rate,
            survey_year=survey_year,
            # Advanced fields
            area_sq_km=request.form.get('area_sq_km', 0.0, type=float),
            growth_rate=request.form.get('growth_rate', 0.0, type=float),
            birth_rate=request.form.get('birth_rate', 0.0, type=float),
            death_rate=request.form.get('death_rate', 0.0, type=float),
            infant_mortality_rate=request.form.get('infant_mortality_rate', 0.0, type=float),
            migration_in=request.form.get('migration_in', 0, type=int),
            migration_out=request.form.get('migration_out', 0, type=int),
            employed_count=request.form.get('employed_count', 0, type=int),
            unemployed_count=request.form.get('unemployed_count', 0, type=int),
            bpl_households=request.form.get('bpl_households', 0, type=int),
            apl_households=request.form.get('apl_households', 0, type=int),
            sc_population=request.form.get('sc_population', 0, type=int),
            st_population=request.form.get('st_population', 0, type=int),
            obc_population=request.form.get('obc_population', 0, type=int),
            general_population=request.form.get('general_population', 0, type=int),
            disabled_count=request.form.get('disabled_count', 0, type=int),
            voters_count=request.form.get('voters_count', 0, type=int),
            avg_annual_income=request.form.get('avg_annual_income', 0.0, type=float),
        )
        db.session.add(record)
        db.session.commit()
        
        flash(f'Population record for {ward} added successfully!', 'success')
        return redirect(url_for('admin_population'))
    
    return render_template('admin/population_form.html', record=None)


@app.route('/admin/population/<int:record_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_population(record_id):
    """Edit an existing population record."""
    record = Population.query.get_or_404(record_id)
    
    if request.method == 'POST':
        record.ward = request.form.get('ward', '').strip()
        record.area_name = request.form.get('area_name', '').strip()
        record.male_count = request.form.get('male_count', 0, type=int)
        record.female_count = request.form.get('female_count', 0, type=int)
        record.children_0_14 = request.form.get('children_0_14', 0, type=int)
        record.youth_15_29 = request.form.get('youth_15_29', 0, type=int)
        record.adults_30_59 = request.form.get('adults_30_59', 0, type=int)
        record.seniors_60_plus = request.form.get('seniors_60_plus', 0, type=int)
        record.households = request.form.get('households', 0, type=int)
        record.literacy_rate = request.form.get('literacy_rate', 0.0, type=float)
        record.survey_year = request.form.get('survey_year', 2026, type=int)
        # Advanced fields
        record.area_sq_km = request.form.get('area_sq_km', 0.0, type=float)
        record.growth_rate = request.form.get('growth_rate', 0.0, type=float)
        record.birth_rate = request.form.get('birth_rate', 0.0, type=float)
        record.death_rate = request.form.get('death_rate', 0.0, type=float)
        record.infant_mortality_rate = request.form.get('infant_mortality_rate', 0.0, type=float)
        record.migration_in = request.form.get('migration_in', 0, type=int)
        record.migration_out = request.form.get('migration_out', 0, type=int)
        record.employed_count = request.form.get('employed_count', 0, type=int)
        record.unemployed_count = request.form.get('unemployed_count', 0, type=int)
        record.bpl_households = request.form.get('bpl_households', 0, type=int)
        record.apl_households = request.form.get('apl_households', 0, type=int)
        record.sc_population = request.form.get('sc_population', 0, type=int)
        record.st_population = request.form.get('st_population', 0, type=int)
        record.obc_population = request.form.get('obc_population', 0, type=int)
        record.general_population = request.form.get('general_population', 0, type=int)
        record.disabled_count = request.form.get('disabled_count', 0, type=int)
        record.voters_count = request.form.get('voters_count', 0, type=int)
        record.avg_annual_income = request.form.get('avg_annual_income', 0.0, type=float)
        
        db.session.commit()
        flash('Population record updated successfully!', 'success')
        return redirect(url_for('admin_population'))
    
    return render_template('admin/population_form.html', record=record)


@app.route('/admin/population/<int:record_id>/delete', methods=['POST'])
@admin_required
def delete_population(record_id):
    """Delete a population record."""
    record = Population.query.get_or_404(record_id)
    db.session.delete(record)
    db.session.commit()
    flash('Population record deleted.', 'success')
    return redirect(url_for('admin_population'))


@app.route('/population')
def population_overview():
    """Public page showing village population statistics and charts."""
    records = Population.query.filter_by(survey_year=2026).order_by(Population.ward).all()
    
    totals = {
        'population': sum(r.total_population for r in records),
        'male': sum(r.male_count for r in records),
        'female': sum(r.female_count for r in records),
        'households': sum(r.households for r in records),
        'children': sum(r.children_0_14 for r in records),
        'youth': sum(r.youth_15_29 for r in records),
        'adults': sum(r.adults_30_59 for r in records),
        'seniors': sum(r.seniors_60_plus for r in records),
        'wards': len(records),
    }
    if totals['male'] > 0:
        totals['gender_ratio'] = round((totals['female'] / totals['male']) * 1000)
    else:
        totals['gender_ratio'] = 0
    if totals['households'] > 0:
        totals['avg_household'] = round(totals['population'] / totals['households'], 1)  # pyre-ignore
    else:
        totals['avg_household'] = 0
    
    # Average literacy rate
    if records:
        totals['avg_literacy'] = round(sum(r.literacy_rate for r in records) / len(records), 1)  # pyre-ignore
    else:
        totals['avg_literacy'] = 0
    
    return render_template('population.html', records=records, totals=totals)


@app.route('/population/analytics')
def population_analytics():
    """Advanced population analytics dashboard with growth projections,
    density, dependency ratios, employment, BPL, caste, migration."""
    records = Population.query.filter_by(survey_year=2026).order_by(Population.ward).all()

    # ── Basic Totals ──
    totals = {
        'population': sum(r.total_population for r in records),
        'male': sum(r.male_count for r in records),
        'female': sum(r.female_count for r in records),
        'households': sum(r.households for r in records),
        'children': sum(r.children_0_14 for r in records),
        'youth': sum(r.youth_15_29 for r in records),
        'adults': sum(r.adults_30_59 for r in records),
        'seniors': sum(r.seniors_60_plus for r in records),
        'wards': len(records),
    }

    # ── Gender Ratio ──
    totals['gender_ratio'] = round((totals['female'] / totals['male']) * 1000) if totals['male'] > 0 else 0
    totals['avg_household'] = round(totals['population'] / totals['households'], 1) if totals['households'] > 0 else 0  # pyre-ignore

    # ── Literacy ──
    totals['avg_literacy'] = round(sum(r.literacy_rate for r in records) / len(records), 1) if records else 0  # pyre-ignore

    # ── Area & Density ──
    total_area = sum(r.area_sq_km or 0 for r in records)
    totals['total_area'] = round(total_area, 2)  # pyre-ignore
    totals['density'] = round(totals['population'] / total_area, 1) if total_area > 0 else 0  # pyre-ignore

    # ── Vital Statistics ──
    totals['avg_birth_rate'] = round(sum(r.birth_rate or 0 for r in records) / len(records), 1) if records else 0  # pyre-ignore
    totals['avg_death_rate'] = round(sum(r.death_rate or 0 for r in records) / len(records), 1) if records else 0  # pyre-ignore
    totals['avg_imr'] = round(sum(r.infant_mortality_rate or 0 for r in records) / len(records), 1) if records else 0  # pyre-ignore
    totals['avg_growth_rate'] = round(sum(r.growth_rate or 0 for r in records) / len(records), 2) if records else 0  # pyre-ignore

    # ── Migration ──
    totals['migration_in'] = sum(r.migration_in or 0 for r in records)
    totals['migration_out'] = sum(r.migration_out or 0 for r in records)
    totals['net_migration'] = totals['migration_in'] - totals['migration_out']

    # ── Employment ──
    totals['employed'] = sum(r.employed_count or 0 for r in records)
    totals['unemployed'] = sum(r.unemployed_count or 0 for r in records)
    working_age = totals['youth'] + totals['adults']
    totals['workforce_participation'] = round((totals['employed'] / working_age) * 100, 1) if working_age > 0 else 0  # pyre-ignore
    total_labor = totals['employed'] + totals['unemployed']
    totals['unemployment_rate'] = round((totals['unemployed'] / total_labor) * 100, 1) if total_labor > 0 else 0  # pyre-ignore

    # ── Dependency Ratio ──
    dependents = totals['children'] + totals['seniors']
    totals['dependency_ratio'] = round((dependents / working_age) * 100, 1) if working_age > 0 else 0  # pyre-ignore
    totals['child_dep_ratio'] = round((totals['children'] / working_age) * 100, 1) if working_age > 0 else 0  # pyre-ignore
    totals['old_dep_ratio'] = round((totals['seniors'] / working_age) * 100, 1) if working_age > 0 else 0  # pyre-ignore

    # ── BPL / APL ──
    totals['bpl_households'] = sum(r.bpl_households or 0 for r in records)
    totals['apl_households'] = sum(r.apl_households or 0 for r in records)
    totals['bpl_pct'] = round((totals['bpl_households'] / totals['households']) * 100, 1) if totals['households'] > 0 else 0  # pyre-ignore

    # ── Caste Distribution ──
    totals['sc'] = sum(r.sc_population or 0 for r in records)
    totals['st'] = sum(r.st_population or 0 for r in records)
    totals['obc'] = sum(r.obc_population or 0 for r in records)
    totals['general'] = sum(r.general_population or 0 for r in records)

    # ── Disability & Voters ──
    totals['disabled'] = sum(r.disabled_count or 0 for r in records)
    totals['voters'] = sum(r.voters_count or 0 for r in records)
    totals['disability_pct'] = round((totals['disabled'] / totals['population']) * 100, 2) if totals['population'] > 0 else 0  # pyre-ignore
    eligible_voters = totals['youth'] + totals['adults'] + totals['seniors']
    totals['voter_registration_pct'] = round((totals['voters'] / eligible_voters) * 100, 1) if eligible_voters > 0 else 0  # pyre-ignore

    # ── Average Income ──
    totals['avg_income'] = round(sum(r.avg_annual_income or 0 for r in records) / len(records), 0) if records else 0  # pyre-ignore

    # ── Population Growth Forecast (5 years) ──
    forecast_years = list(range(2027, 2032))
    forecast_data = []
    avg_rate = totals['avg_growth_rate'] / 100
    current_pop = totals['population']
    for i, yr in enumerate(forecast_years, 1):
        projected = int(current_pop * ((1 + avg_rate) ** i))
        forecast_data.append({'year': yr, 'population': projected})

    return render_template('population_analytics.html',
                           records=records, totals=totals,
                           forecast_data=forecast_data, forecast_years=forecast_years)


@app.route('/api/population/advanced')
def api_population_advanced():
    """REST API: Advanced population statistics for charts."""
    year = request.args.get('year', 2026, type=int)
    records = Population.query.filter_by(survey_year=year).order_by(Population.ward).all()

    data = {
        'wards': [r.ward for r in records],
        'density': [r.population_density for r in records],
        'dependency_ratio': [r.dependency_ratio for r in records],
        'workforce_participation': [r.workforce_participation for r in records],
        'unemployment_rate': [r.unemployment_rate for r in records],
        'bpl_percentage': [r.bpl_percentage for r in records],
        'birth_rate': [r.birth_rate or 0 for r in records],
        'death_rate': [r.death_rate or 0 for r in records],
        'growth_rate': [r.growth_rate or 0 for r in records],
        'net_migration': [r.net_migration for r in records],
        'literacy': [r.literacy_rate for r in records],
        'avg_income': [r.avg_annual_income or 0 for r in records],
        'caste': {
            'sc': sum(r.sc_population or 0 for r in records),
            'st': sum(r.st_population or 0 for r in records),
            'obc': sum(r.obc_population or 0 for r in records),
            'general': sum(r.general_population or 0 for r in records),
        },
        'forecast': [],
    }

    # Build 5-year forecast
    total_pop = sum(r.total_population for r in records)
    avg_rate = (sum(r.growth_rate or 0 for r in records) / len(records) / 100) if records else 0
    forecast_list = []
    for i in range(1, 6):
        forecast_list.append({
            'year': year + i,
            'population': int(total_pop * ((1 + avg_rate) ** i))
        })
    data['forecast'] = forecast_list

    return jsonify(data)


# ═══════════════════════════════════════════════
#  REST API ENDPOINTS
# ═══════════════════════════════════════════════

@app.route('/api/stats')
def api_stats():
    """REST API: Get system statistics (JSON)."""
    stats = {
        'total_users': User.query.filter_by(role='citizen').count(),
        'total_complaints': Complaint.query.count(),
        'resolved_complaints': Complaint.query.filter_by(status='resolved').count(),
        'pending_complaints': Complaint.query.filter_by(status='pending').count(),
        'active_schemes': Scheme.query.filter_by(is_active=True).count(),
        'total_applications': Application.query.count(),
    }
    return jsonify(stats)


@app.route('/api/complaints/stats')
def api_complaint_stats():
    """REST API: Get complaint statistics for charts."""
    stats = {
        'by_status': {
            'pending': Complaint.query.filter_by(status='pending').count(),
            'in_progress': Complaint.query.filter_by(status='in_progress').count(),
            'resolved': Complaint.query.filter_by(status='resolved').count(),
            'rejected': Complaint.query.filter_by(status='rejected').count(),
        },
        'by_category': {
            'water': Complaint.query.filter_by(category='water').count(),
            'electricity': Complaint.query.filter_by(category='electricity').count(),
            'road': Complaint.query.filter_by(category='road').count(),
            'sanitation': Complaint.query.filter_by(category='sanitation').count(),
            'other': Complaint.query.filter_by(category='other').count(),
        }
    }
    return jsonify(stats)


@app.route('/api/resources/<resource_type>')
def api_resource_data(resource_type):
    """REST API: Get resource usage data for charts."""
    if resource_type not in ['water', 'electricity', 'waste']:
        return jsonify({'error': 'Invalid resource type'}), 400
    
    resources = Resource.query.filter_by(
        resource_type=resource_type, year=2025
    ).order_by(Resource.month).all()
    
    data = {
        'labels': [r.month for r in resources],
        'values': [r.usage_value for r in resources],
        'unit': resources[0].unit if resources else ''
    }
    return jsonify(data)


@app.route('/api/budget')
def api_budget():
    """REST API: Get budget allocation data."""
    budgets = Budget.query.filter_by(financial_year='2025-26').all()
    data = {
        'categories': [b.category for b in budgets],
        'allocated': [b.allocated_amount for b in budgets],
        'spent': [b.spent_amount for b in budgets],
        'utilization': [b.utilization_percentage for b in budgets]
    }
    return jsonify(data)


@app.route('/api/population')
def api_population():
    """REST API: Get population statistics for charts."""
    year = request.args.get('year', 2026, type=int)
    records = Population.query.filter_by(survey_year=year).order_by(Population.ward).all()
    
    data = {
        'wards': [r.ward for r in records],
        'male': [r.male_count for r in records],
        'female': [r.female_count for r in records],
        'total': [r.total_population for r in records],
        'children': [r.children_0_14 for r in records],
        'youth': [r.youth_15_29 for r in records],
        'adults': [r.adults_30_59 for r in records],
        'seniors': [r.seniors_60_plus for r in records],
        'households': [r.households for r in records],
        'literacy': [r.literacy_rate for r in records],
        'summary': {
            'total_population': sum(r.total_population for r in records),
            'total_male': sum(r.male_count for r in records),
            'total_female': sum(r.female_count for r in records),
            'total_households': sum(r.households for r in records),
        }
    }
    return jsonify(data)


# ─────────────────────────────────────────────
# Error Handlers
# ─────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors."""
    return render_template('errors/404.html'), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors."""
    db.session.rollback()
    return render_template('errors/500.html'), 500


@app.errorhandler(403)
def forbidden(e):
    """Handle 403 errors."""
    return render_template('errors/403.html'), 403


# ─────────────────────────────────────────────
# Run Application
# ─────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
