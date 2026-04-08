"""
Admin Dashboard Extended Routes
=================================
Blueprint providing routes for:
  - Village Development Project Management
  - Emergency / Disaster Management
  - Smart Village GIS Map
  - Citizen Verification
  - Report PDF/Excel Export
"""

import io
import csv
from datetime import datetime, date
from functools import wraps

from flask import (
    Blueprint, render_template, redirect, url_for, flash,
    request, jsonify, make_response, send_file
)
from flask_login import login_required, current_user

from models import db, User, Complaint, Scheme, Application, Resource, Announcement, Budget, Population
from models_advanced import EmergencyAlert
from models_dashboard import DevelopmentProject, EmergencyResource, VillageLocation, DisasterIncident

admin_ext = Blueprint('admin_ext', __name__)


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


# ═══════════════════════════════════════════════
#  DEVELOPMENT PROJECT MANAGEMENT
# ═══════════════════════════════════════════════

@admin_ext.route('/admin/projects')
@admin_required
def admin_projects():
    """View all village development projects."""
    status_filter = request.args.get('status', 'all')
    category_filter = request.args.get('category', 'all')
    page = request.args.get('page', 1, type=int)

    query = DevelopmentProject.query

    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    if category_filter != 'all':
        query = query.filter_by(category=category_filter)

    projects = query.order_by(DevelopmentProject.created_at.desc()) \
        .paginate(page=page, per_page=10, error_out=False)

    # Summary stats
    all_projects = DevelopmentProject.query.all()
    project_stats = {
        'total': len(all_projects),
        'planned': sum(1 for p in all_projects if p.status == 'planned'),
        'in_progress': sum(1 for p in all_projects if p.status == 'in_progress'),
        'completed': sum(1 for p in all_projects if p.status == 'completed'),
        'on_hold': sum(1 for p in all_projects if p.status == 'on_hold'),
        'total_budget': sum(p.budget_allocated or 0 for p in all_projects),
        'total_spent': sum(p.budget_spent or 0 for p in all_projects),
        'overdue': sum(1 for p in all_projects if p.is_overdue),
    }

    return render_template('admin/projects.html', projects=projects,
                           project_stats=project_stats,
                           status_filter=status_filter,
                           category_filter=category_filter)


@admin_ext.route('/admin/project/add', methods=['GET', 'POST'])
@admin_required
def add_project():
    """Add a new development project."""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', 'road')
        description = request.form.get('description', '').strip()
        location = request.form.get('location', '').strip()
        ward = request.form.get('ward', '').strip()
        contractor = request.form.get('contractor', '').strip()
        budget_allocated = request.form.get('budget_allocated', 0, type=float)
        budget_spent = request.form.get('budget_spent', 0, type=float)
        start_date_str = request.form.get('start_date', '')
        end_date_str = request.form.get('expected_end_date', '')
        progress_percent = request.form.get('progress_percent', 0, type=int)
        status = request.form.get('status', 'planned')
        priority = request.form.get('priority', 'medium')
        funding_source = request.form.get('funding_source', '').strip()
        remarks = request.form.get('remarks', '').strip()

        if not title:
            flash('Project title is required.', 'danger')
            return render_template('admin/project_form.html', project=None)

        start_date = None
        if start_date_str:
            try:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass

        expected_end_date = None
        if end_date_str:
            try:
                expected_end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass

        project = DevelopmentProject(
            title=title, category=category, description=description,
            location=location, ward=ward, contractor=contractor,
            budget_allocated=budget_allocated, budget_spent=budget_spent,
            start_date=start_date, expected_end_date=expected_end_date,
            progress_percent=progress_percent, status=status,
            priority=priority, funding_source=funding_source, remarks=remarks
        )
        db.session.add(project)
        db.session.commit()
        flash('Development project added successfully!', 'success')
        return redirect(url_for('admin_ext.admin_projects'))

    return render_template('admin/project_form.html', project=None)


@admin_ext.route('/admin/project/<int:project_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_project(project_id):
    """Edit an existing development project."""
    project = DevelopmentProject.query.get_or_404(project_id)

    if request.method == 'POST':
        project.title = request.form.get('title', '').strip()
        project.category = request.form.get('category', 'road')
        project.description = request.form.get('description', '').strip()
        project.location = request.form.get('location', '').strip()
        project.ward = request.form.get('ward', '').strip()
        project.contractor = request.form.get('contractor', '').strip()
        project.budget_allocated = request.form.get('budget_allocated', 0, type=float)
        project.budget_spent = request.form.get('budget_spent', 0, type=float)
        project.progress_percent = request.form.get('progress_percent', 0, type=int)
        project.status = request.form.get('status', 'planned')
        project.priority = request.form.get('priority', 'medium')
        project.funding_source = request.form.get('funding_source', '').strip()
        project.remarks = request.form.get('remarks', '').strip()

        start_date_str = request.form.get('start_date', '')
        if start_date_str:
            try:
                project.start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass

        end_date_str = request.form.get('expected_end_date', '')
        if end_date_str:
            try:
                project.expected_end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass

        actual_end_str = request.form.get('actual_end_date', '')
        if actual_end_str:
            try:
                project.actual_end_date = datetime.strptime(actual_end_str, '%Y-%m-%d').date()
            except ValueError:
                pass

        db.session.commit()
        flash('Project updated successfully!', 'success')
        return redirect(url_for('admin_ext.admin_projects'))

    return render_template('admin/project_form.html', project=project)


@admin_ext.route('/admin/project/<int:project_id>/delete', methods=['POST'])
@admin_required
def delete_project(project_id):
    """Delete a development project."""
    project = DevelopmentProject.query.get_or_404(project_id)
    db.session.delete(project)
    db.session.commit()
    flash('Project deleted successfully!', 'success')
    return redirect(url_for('admin_ext.admin_projects'))


# ═══════════════════════════════════════════════
#  EMERGENCY MANAGEMENT SYSTEM
# ═══════════════════════════════════════════════

@admin_ext.route('/admin/emergency')
@admin_required
def admin_emergency():
    """Emergency management dashboard."""
    # Active alerts
    active_alerts = EmergencyAlert.query.filter(
        EmergencyAlert.status.in_(['active', 'responding'])
    ).order_by(EmergencyAlert.created_at.desc()).all()

    # All alerts
    all_alerts = EmergencyAlert.query.order_by(EmergencyAlert.created_at.desc()).limit(20).all()

    # Disaster incidents
    incidents = DisasterIncident.query.order_by(DisasterIncident.created_at.desc()).limit(10).all()

    # Relief resources
    resources = EmergencyResource.query.order_by(EmergencyResource.resource_name).all()

    # Stats
    emergency_stats = {
        'active_alerts': EmergencyAlert.query.filter_by(status='active').count(),
        'responding': EmergencyAlert.query.filter_by(status='responding').count(),
        'resolved': EmergencyAlert.query.filter_by(status='resolved').count(),
        'total_incidents': DisasterIncident.query.count(),
        'ongoing_incidents': DisasterIncident.query.filter_by(status='ongoing').count(),
        'total_resources': len(resources),
        'low_stock_resources': sum(1 for r in resources if r.is_low_stock),
        'total_affected': sum(i.affected_population or 0 for i in incidents),
    }

    return render_template('admin/emergency.html',
                           active_alerts=active_alerts,
                           all_alerts=all_alerts,
                           incidents=incidents,
                           resources=resources,
                           emergency_stats=emergency_stats)


@admin_ext.route('/admin/emergency/alert/add', methods=['GET', 'POST'])
@admin_required
def add_emergency_alert():
    """Send a new emergency alert."""
    if request.method == 'POST':
        alert_type = request.form.get('alert_type', 'medical')
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        location = request.form.get('location', '').strip()
        severity = request.form.get('severity', 'medium')
        response_team = request.form.get('response_team', '').strip()

        if not title:
            flash('Alert title is required.', 'danger')
            return render_template('admin/emergency_form.html', alert=None, form_type='alert')

        alert = EmergencyAlert(
            alert_type=alert_type, title=title, description=description,
            location=location, severity=severity, response_team=response_team,
            reported_by=current_user.id
        )
        db.session.add(alert)
        db.session.commit()
        flash('Emergency alert sent successfully!', 'success')
        return redirect(url_for('admin_ext.admin_emergency'))

    return render_template('admin/emergency_form.html', alert=None, form_type='alert')


@admin_ext.route('/admin/emergency/alert/<int:alert_id>/update', methods=['POST'])
@admin_required
def update_emergency_alert(alert_id):
    """Update emergency alert status."""
    alert = EmergencyAlert.query.get_or_404(alert_id)
    new_status = request.form.get('status')
    response_team = request.form.get('response_team', '')

    if new_status in ['active', 'responding', 'resolved']:
        alert.status = new_status
        if response_team:
            alert.response_team = response_team
        if new_status == 'resolved':
            alert.resolved_at = datetime.utcnow()
        db.session.commit()
        flash(f'Alert #{alert_id} updated to {new_status}.', 'success')

    return redirect(url_for('admin_ext.admin_emergency'))


@admin_ext.route('/admin/emergency/incident/add', methods=['GET', 'POST'])
@admin_required
def add_disaster_incident():
    """Log a new disaster incident."""
    if request.method == 'POST':
        incident = DisasterIncident(
            incident_type=request.form.get('incident_type', 'flood'),
            title=request.form.get('title', '').strip(),
            description=request.form.get('description', '').strip(),
            location=request.form.get('location', '').strip(),
            affected_population=request.form.get('affected_population', 0, type=int),
            casualties=request.form.get('casualties', 0, type=int),
            injuries=request.form.get('injuries', 0, type=int),
            property_damage_estimate=request.form.get('property_damage_estimate', 0, type=float),
            status=request.form.get('status', 'ongoing'),
            response_teams=request.form.get('response_teams', '').strip(),
        )
        db.session.add(incident)
        db.session.commit()
        flash('Disaster incident logged successfully!', 'success')
        return redirect(url_for('admin_ext.admin_emergency'))

    return render_template('admin/emergency_form.html', alert=None, form_type='incident')


@admin_ext.route('/admin/emergency/resource/add', methods=['GET', 'POST'])
@admin_required
def add_emergency_resource():
    """Add emergency relief resource."""
    if request.method == 'POST':
        resource = EmergencyResource(
            resource_name=request.form.get('resource_name', '').strip(),
            category=request.form.get('category', 'food'),
            quantity=request.form.get('quantity', 0, type=int),
            unit=request.form.get('unit', 'units').strip(),
            location=request.form.get('location', '').strip(),
            status=request.form.get('status', 'available'),
            remarks=request.form.get('remarks', '').strip(),
        )
        expiry_str = request.form.get('expiry_date', '')
        if expiry_str:
            try:
                resource.expiry_date = datetime.strptime(expiry_str, '%Y-%m-%d').date()
            except ValueError:
                pass

        db.session.add(resource)
        db.session.commit()
        flash('Emergency resource added!', 'success')
        return redirect(url_for('admin_ext.admin_emergency'))

    return render_template('admin/emergency_form.html', alert=None, form_type='resource')


# ═══════════════════════════════════════════════
#  SMART VILLAGE MAP (GIS)
# ═══════════════════════════════════════════════

@admin_ext.route('/admin/village-map')
@admin_required
def admin_village_map():
    """Smart Village GIS Map view."""
    locations = VillageLocation.query.filter_by(is_active=True).all()
    categories = db.session.query(VillageLocation.category).distinct().all()
    categories = [c[0] for c in categories]

    # Population density by ward
    pop_records = Population.query.filter_by(survey_year=2026).all()
    ward_density = {}
    for r in pop_records:
        ward_density[r.ward] = {
            'population': r.total_population,
            'density': r.population_density,
            'households': r.households,
        }

    return render_template('admin/village_map.html',
                           locations=locations,
                           categories=categories,
                           ward_density=ward_density)


@admin_ext.route('/admin/village-map/location/add', methods=['POST'])
@admin_required
def add_map_location():
    """Add a new location to the village map."""
    loc = VillageLocation(
        name=request.form.get('name', '').strip(),
        category=request.form.get('category', 'house'),
        latitude=request.form.get('latitude', 0, type=float),
        longitude=request.form.get('longitude', 0, type=float),
        ward=request.form.get('ward', '').strip(),
        description=request.form.get('description', '').strip(),
        address=request.form.get('address', '').strip(),
        population_count=request.form.get('population_count', 0, type=int),
    )
    db.session.add(loc)
    db.session.commit()
    flash('Location added to map!', 'success')
    return redirect(url_for('admin_ext.admin_village_map'))


@admin_ext.route('/admin/village-map/location/<int:loc_id>/delete', methods=['POST'])
@admin_required
def delete_map_location(loc_id):
    """Delete a map location."""
    loc = VillageLocation.query.get_or_404(loc_id)
    db.session.delete(loc)
    db.session.commit()
    flash('Location removed from map.', 'success')
    return redirect(url_for('admin_ext.admin_village_map'))


# ═══════════════════════════════════════════════
#  CITIZEN VERIFICATION
# ═══════════════════════════════════════════════

@admin_ext.route('/admin/citizens/verify')
@admin_required
def citizen_verify():
    """Citizen identity verification management."""
    search = request.args.get('search', '')
    status_filter = request.args.get('verified', 'all')
    page = request.args.get('page', 1, type=int)

    query = User.query.filter_by(role='citizen')

    if search:
        query = query.filter(
            (User.name.ilike(f'%{search}%')) |
            (User.email.ilike(f'%{search}%'))
        )
    if status_filter == 'verified':
        query = query.filter_by(is_verified=True)
    elif status_filter == 'unverified':
        query = query.filter_by(is_verified=False)

    citizens = query.order_by(User.created_at.desc()) \
        .paginate(page=page, per_page=15, error_out=False)

    verify_stats = {
        'total': User.query.filter_by(role='citizen').count(),
        'verified': User.query.filter_by(role='citizen', is_verified=True).count(),
        'unverified': User.query.filter_by(role='citizen', is_verified=False).count(),
    }

    return render_template('admin/citizen_verify.html',
                           citizens=citizens,
                           verify_stats=verify_stats,
                           search=search,
                           status_filter=status_filter)


@admin_ext.route('/admin/citizen/<int:user_id>/verify', methods=['POST'])
@admin_required
def verify_citizen(user_id):
    """Toggle citizen verification status."""
    user = User.query.get_or_404(user_id)
    user.is_verified = not user.is_verified
    db.session.commit()
    status = 'verified' if user.is_verified else 'unverified'
    flash(f'{user.name} has been {status}.', 'success')
    return redirect(url_for('admin_ext.citizen_verify'))


@admin_ext.route('/admin/citizen/<int:user_id>/toggle-active', methods=['POST'])
@admin_required
def toggle_citizen_active(user_id):
    """Toggle citizen active status."""
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    status = 'activated' if user.is_active else 'deactivated'
    flash(f'{user.name} account has been {status}.', 'success')
    return redirect(url_for('admin_ext.citizen_verify'))


# ═══════════════════════════════════════════════
#  REPORT EXPORT (CSV)
# ═══════════════════════════════════════════════

@admin_ext.route('/admin/reports/export/<report_type>')
@admin_required
def export_report(report_type):
    """Export reports as CSV (downloadable)."""
    output = io.StringIO()
    writer = csv.writer(output)

    if report_type == 'population':
        writer.writerow(['Ward', 'Area Name', 'Male', 'Female', 'Total', 'Households',
                         'Children (0-14)', 'Youth (15-29)', 'Adults (30-59)', 'Seniors (60+)',
                         'Literacy Rate', 'Gender Ratio'])
        records = Population.query.filter_by(survey_year=2026).order_by(Population.ward).all()
        for r in records:
            writer.writerow([r.ward, r.area_name, r.male_count, r.female_count,
                             r.total_population, r.households, r.children_0_14,
                             r.youth_15_29, r.adults_30_59, r.seniors_60_plus,
                             r.literacy_rate, r.gender_ratio])

    elif report_type == 'complaints':
        writer.writerow(['ID', 'Title', 'Category', 'Priority', 'Status', 'Created', 'Author'])
        complaints = Complaint.query.order_by(Complaint.created_at.desc()).all()
        for c in complaints:
            writer.writerow([c.id, c.title, c.category, c.priority, c.status,
                             c.created_at.strftime('%Y-%m-%d'), c.author.name])

    elif report_type == 'schemes':
        writer.writerow(['ID', 'Name', 'Department', 'Active', 'Applications', 'Approved', 'Rejected'])
        schemes = Scheme.query.all()
        for s in schemes:
            total_apps = s.applications.count()
            approved = s.applications.filter_by(status='approved').count()
            rejected = s.applications.filter_by(status='rejected').count()
            writer.writerow([s.id, s.name, s.department, s.is_active,
                             total_apps, approved, rejected])

    elif report_type == 'projects':
        writer.writerow(['ID', 'Title', 'Category', 'Status', 'Progress %', 'Budget Allocated',
                         'Budget Spent', 'Start Date', 'Expected End', 'Ward', 'Contractor'])
        projects = DevelopmentProject.query.order_by(DevelopmentProject.created_at.desc()).all()
        for p in projects:
            writer.writerow([p.id, p.title, p.category, p.status, p.progress_percent,
                             p.budget_allocated, p.budget_spent,
                             p.start_date.strftime('%Y-%m-%d') if p.start_date else '',
                             p.expected_end_date.strftime('%Y-%m-%d') if p.expected_end_date else '',
                             p.ward, p.contractor])

    elif report_type == 'resources':
        writer.writerow(['Type', 'Area', 'Value', 'Unit', 'Month', 'Year'])
        resources = Resource.query.order_by(Resource.recorded_at.desc()).all()
        for r in resources:
            writer.writerow([r.resource_type, r.area, r.usage_value, r.unit, r.month, r.year])

    elif report_type == 'users':
        writer.writerow(['ID', 'Name', 'Email', 'Phone', 'Role', 'Active', 'Verified', 'Registered'])
        users = User.query.order_by(User.created_at.desc()).all()
        for u in users:
            verified = getattr(u, 'is_verified', False)
            writer.writerow([u.id, u.name, u.email, u.phone, u.role,
                             u.is_active, verified,
                             u.created_at.strftime('%Y-%m-%d')])
    else:
        flash('Invalid report type.', 'danger')
        return redirect(url_for('admin_reports'))

    output.seek(0)
    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = f'attachment; filename={report_type}_report.csv'
    response.headers['Content-Type'] = 'text/csv'
    return response


# ═══════════════════════════════════════════════
#  API ENDPOINTS
# ═══════════════════════════════════════════════

@admin_ext.route('/api/projects/stats')
def api_project_stats():
    """API: Project statistics for charts."""
    projects = DevelopmentProject.query.all()
    data = {
        'by_status': {
            'planned': sum(1 for p in projects if p.status == 'planned'),
            'in_progress': sum(1 for p in projects if p.status == 'in_progress'),
            'completed': sum(1 for p in projects if p.status == 'completed'),
            'on_hold': sum(1 for p in projects if p.status == 'on_hold'),
        },
        'by_category': {},
        'budget': {
            'allocated': sum(p.budget_allocated or 0 for p in projects),
            'spent': sum(p.budget_spent or 0 for p in projects),
        }
    }
    for p in projects:
        data['by_category'][p.category] = data['by_category'].get(p.category, 0) + 1
    return jsonify(data)


@admin_ext.route('/api/map/locations')
def api_map_locations():
    """API: GIS map locations data."""
    locations = VillageLocation.query.filter_by(is_active=True).all()
    data = [{
        'id': l.id,
        'name': l.name,
        'category': l.category,
        'lat': l.latitude,
        'lng': l.longitude,
        'ward': l.ward,
        'description': l.description,
        'population': l.population_count,
    } for l in locations]
    return jsonify(data)


@admin_ext.route('/api/emergency/stats')
def api_emergency_stats():
    """API: Emergency statistics."""
    alerts = EmergencyAlert.query.all()
    data = {
        'active': sum(1 for a in alerts if a.status == 'active'),
        'responding': sum(1 for a in alerts if a.status == 'responding'),
        'resolved': sum(1 for a in alerts if a.status == 'resolved'),
        'by_type': {},
    }
    for a in alerts:
        data['by_type'][a.alert_type] = data['by_type'].get(a.alert_type, 0) + 1
    return jsonify(data)
