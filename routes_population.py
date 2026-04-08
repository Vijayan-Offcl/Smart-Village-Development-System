"""
Population Management Routes
==============================
Blueprint containing all routes for the comprehensive population
management system including citizen management, family tracking,
birth/death registration, migration, health monitoring, scheme
eligibility, reports, disaster data, and Digital ID/QR system.
"""

import json
from datetime import datetime, date, timedelta
from functools import wraps
from collections import Counter

from flask import (
    Blueprint, render_template, redirect, url_for, flash,
    request, jsonify
)
from flask_login import login_required, current_user
from sqlalchemy import func, extract

from models import db, Population
from models_population import (
    Citizen, Family, BirthRecord, DeathRecord,
    MigrationRecord, VaccinationRecord,
    SchemeEligibility, PopulationReport, DisasterPopulationData
)

pop_mgmt = Blueprint('pop_mgmt', __name__, url_prefix='/population-management')


# ─── Decorators ───
def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('user_dashboard'))
        return f(*args, **kwargs)
    return decorated


# ═══════════════════════════════════════════════════════════════
#  MAIN DASHBOARD - Real-Time Population Dashboard
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/')
def dashboard():
    """Real-time population dashboard with live stats."""
    citizens = Citizen.query.filter_by(is_alive=True, is_active=True).all()
    families = Family.query.all()

    total = len(citizens)
    male = sum(1 for c in citizens if c.gender == 'Male')
    female = sum(1 for c in citizens if c.gender == 'Female')
    other_gender = total - male - female

    # Age groups (new categories)
    infants = sum(1 for c in citizens if c.age <= 5)
    students = sum(1 for c in citizens if 6 <= c.age <= 18)
    working = sum(1 for c in citizens if 19 <= c.age <= 60)
    seniors = sum(1 for c in citizens if c.age > 60)

    # Education stats
    edu_counts = Counter(c.education_level for c in citizens)

    # Occupation stats
    occ_counts = Counter(c.occupation for c in citizens)

    # Health stats
    pregnant = sum(1 for c in citizens if c.is_pregnant)
    disabled = sum(1 for c in citizens if c.is_disabled)

    # Economic
    bpl = sum(1 for f in families if f.economic_status == 'BPL')
    apl = sum(1 for f in families if f.economic_status == 'APL')

    # Recent births/deaths
    recent_births = BirthRecord.query.order_by(BirthRecord.registered_at.desc()).limit(5).all()
    recent_deaths = DeathRecord.query.order_by(DeathRecord.registered_at.desc()).limit(5).all()

    # Migration
    migration_in = MigrationRecord.query.filter_by(migration_type='in').count()
    migration_out = MigrationRecord.query.filter_by(migration_type='out').count()

    # Monthly birth/death stats for growth graph (last 12 months)
    monthly_stats = []
    for i in range(11, -1, -1):
        m_date = date.today().replace(day=1) - timedelta(days=i * 30)
        m_year = m_date.year
        m_month = m_date.month
        births = BirthRecord.query.filter(
            extract('year', BirthRecord.date_of_birth) == m_year,
            extract('month', BirthRecord.date_of_birth) == m_month
        ).count()
        deaths = DeathRecord.query.filter(
            extract('year', DeathRecord.date_of_death) == m_year,
            extract('month', DeathRecord.date_of_death) == m_month
        ).count()
        monthly_stats.append({
            'month': m_date.strftime('%b %Y'),
            'births': births,
            'deaths': deaths,
            'net': births - deaths
        })

    stats = {
        'total': total, 'male': male, 'female': female, 'other_gender': other_gender,
        'infants': infants, 'students': students, 'working': working, 'seniors': seniors,
        'families': len(families), 'bpl': bpl, 'apl': apl,
        'pregnant': pregnant, 'disabled': disabled,
        'migration_in': migration_in, 'migration_out': migration_out,
        'total_births': BirthRecord.query.count(),
        'total_deaths': DeathRecord.query.count(),
        'edu_counts': dict(edu_counts),
        'occ_counts': dict(occ_counts),
        'gender_ratio': round((female / male) * 1000) if male > 0 else 0,
    }

    return render_template('population_mgmt/dashboard.html',
                           stats=stats, monthly_stats=monthly_stats,
                           recent_births=recent_births, recent_deaths=recent_deaths)


# ═══════════════════════════════════════════════════════════════
#  CITIZEN MANAGEMENT
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/citizens')
@admin_required
def citizen_list():
    """List all citizens with filters."""
    ward = request.args.get('ward', 'all')
    gender = request.args.get('gender', 'all')
    age_group = request.args.get('age_group', 'all')
    education = request.args.get('education', 'all')
    occupation = request.args.get('occupation', 'all')
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)

    query = Citizen.query.filter_by(is_alive=True, is_active=True)

    if ward != 'all':
        query = query.filter_by(ward=ward)
    if gender != 'all':
        query = query.filter_by(gender=gender)
    if education != 'all':
        query = query.filter_by(education_level=education)
    if occupation != 'all':
        query = query.filter_by(occupation=occupation)
    if search:
        query = query.filter(
            (Citizen.first_name.ilike(f'%{search}%')) |
            (Citizen.last_name.ilike(f'%{search}%')) |
            (Citizen.citizen_uid.ilike(f'%{search}%'))
        )

    citizens = query.order_by(Citizen.registered_at.desc())\
        .paginate(page=page, per_page=20, error_out=False)

    # Filter options
    wards = [w[0] for w in db.session.query(Citizen.ward).distinct().all() if w[0]]

    return render_template('population_mgmt/citizens.html',
                           citizens=citizens, wards=wards,
                           ward=ward, gender=gender, age_group=age_group,
                           education=education, occupation=occupation, search=search)


@pop_mgmt.route('/citizen/add', methods=['GET', 'POST'])
@admin_required
def add_citizen():
    """Register a new citizen."""
    if request.method == 'POST':
        citizen = Citizen(
            citizen_uid=Citizen.generate_uid(),
            first_name=request.form.get('first_name', '').strip(),
            last_name=request.form.get('last_name', '').strip(),
            date_of_birth=datetime.strptime(request.form.get('date_of_birth'), '%Y-%m-%d').date(),
            gender=request.form.get('gender', 'Male'),
            aadhaar_number=request.form.get('aadhaar_number', '').strip(),
            phone=request.form.get('phone', '').strip(),
            email=request.form.get('email', '').strip(),
            house_number=request.form.get('house_number', '').strip(),
            street=request.form.get('street', '').strip(),
            ward=request.form.get('ward', '').strip(),
            gps_latitude=request.form.get('gps_latitude', 0.0, type=float),
            gps_longitude=request.form.get('gps_longitude', 0.0, type=float),
            marital_status=request.form.get('marital_status', 'Single'),
            blood_group=request.form.get('blood_group', '').strip(),
            religion=request.form.get('religion', '').strip(),
            caste_category=request.form.get('caste_category', '').strip(),
            education_level=request.form.get('education_level', 'Illiterate'),
            occupation=request.form.get('occupation', 'Unemployed'),
            annual_income=request.form.get('annual_income', 0.0, type=float),
            resident_type=request.form.get('resident_type', 'permanent'),
            is_pregnant=request.form.get('is_pregnant') == 'on',
            is_disabled=request.form.get('is_disabled') == 'on',
            disability_type=request.form.get('disability_type', '').strip(),
            chronic_illness=request.form.get('chronic_illness', '').strip(),
        )

        # Link to family if specified
        family_id = request.form.get('family_id', type=int)
        if family_id:
            citizen.family_id = family_id
            citizen.is_family_head = request.form.get('is_family_head') == 'on'

        citizen.generate_qr_data()
        db.session.add(citizen)
        db.session.commit()

        flash(f'Citizen {citizen.full_name} registered! ID: {citizen.citizen_uid}', 'success')
        return redirect(url_for('pop_mgmt.citizen_list'))

    families = Family.query.order_by(Family.family_name).all()
    return render_template('population_mgmt/citizen_form.html', citizen=None, families=families)


@pop_mgmt.route('/citizen/<int:cid>')
def citizen_detail(cid):
    """View citizen details with QR code."""
    citizen = Citizen.query.get_or_404(cid)
    vaccinations = VaccinationRecord.query.filter_by(citizen_id=cid)\
        .order_by(VaccinationRecord.vaccination_date.desc()).all()
    scheme_matches = SchemeEligibility.query.filter_by(citizen_id=cid).all()
    return render_template('population_mgmt/citizen_detail.html',
                           citizen=citizen, vaccinations=vaccinations,
                           scheme_matches=scheme_matches)


@pop_mgmt.route('/citizen/<int:cid>/edit', methods=['GET', 'POST'])
@admin_required
def edit_citizen(cid):
    """Edit citizen details."""
    citizen = Citizen.query.get_or_404(cid)
    if request.method == 'POST':
        citizen.first_name = request.form.get('first_name', '').strip()
        citizen.last_name = request.form.get('last_name', '').strip()
        citizen.date_of_birth = datetime.strptime(request.form.get('date_of_birth'), '%Y-%m-%d').date()
        citizen.gender = request.form.get('gender', 'Male')
        citizen.aadhaar_number = request.form.get('aadhaar_number', '').strip()
        citizen.phone = request.form.get('phone', '').strip()
        citizen.email = request.form.get('email', '').strip()
        citizen.house_number = request.form.get('house_number', '').strip()
        citizen.street = request.form.get('street', '').strip()
        citizen.ward = request.form.get('ward', '').strip()
        citizen.gps_latitude = request.form.get('gps_latitude', 0.0, type=float)
        citizen.gps_longitude = request.form.get('gps_longitude', 0.0, type=float)
        citizen.marital_status = request.form.get('marital_status', 'Single')
        citizen.blood_group = request.form.get('blood_group', '').strip()
        citizen.religion = request.form.get('religion', '').strip()
        citizen.caste_category = request.form.get('caste_category', '').strip()
        citizen.education_level = request.form.get('education_level', 'Illiterate')
        citizen.occupation = request.form.get('occupation', 'Unemployed')
        citizen.annual_income = request.form.get('annual_income', 0.0, type=float)
        citizen.resident_type = request.form.get('resident_type', 'permanent')
        citizen.is_pregnant = request.form.get('is_pregnant') == 'on'
        citizen.is_disabled = request.form.get('is_disabled') == 'on'
        citizen.disability_type = request.form.get('disability_type', '').strip()
        citizen.chronic_illness = request.form.get('chronic_illness', '').strip()

        family_id = request.form.get('family_id', type=int)
        if family_id:
            citizen.family_id = family_id
            citizen.is_family_head = request.form.get('is_family_head') == 'on'

        citizen.generate_qr_data()
        db.session.commit()
        flash('Citizen record updated!', 'success')
        return redirect(url_for('pop_mgmt.citizen_detail', cid=cid))

    families = Family.query.order_by(Family.family_name).all()
    return render_template('population_mgmt/citizen_form.html', citizen=citizen, families=families)


# ═══════════════════════════════════════════════════════════════
#  FAMILY MANAGEMENT
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/families')
@admin_required
def family_list():
    """List all families."""
    ward = request.args.get('ward', 'all')
    status = request.args.get('status', 'all')
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)

    query = Family.query
    if ward != 'all':
        query = query.filter_by(ward=ward)
    if status != 'all':
        query = query.filter_by(economic_status=status)
    if search:
        query = query.filter(
            (Family.family_name.ilike(f'%{search}%')) |
            (Family.head_name.ilike(f'%{search}%')) |
            (Family.family_id_code.ilike(f'%{search}%'))
        )

    families = query.order_by(Family.created_at.desc())\
        .paginate(page=page, per_page=15, error_out=False)

    wards = [w[0] for w in db.session.query(Family.ward).distinct().all() if w[0]]

    return render_template('population_mgmt/families.html',
                           families=families, wards=wards,
                           ward=ward, status=status, search=search)


@pop_mgmt.route('/family/add', methods=['GET', 'POST'])
@admin_required
def add_family():
    """Add a new family."""
    if request.method == 'POST':
        family = Family(
            family_id_code=Family.generate_family_id(),
            family_name=request.form.get('family_name', '').strip(),
            head_name=request.form.get('head_name', '').strip(),
            head_phone=request.form.get('head_phone', '').strip(),
            head_aadhaar=request.form.get('head_aadhaar', '').strip(),
            house_number=request.form.get('house_number', '').strip(),
            street=request.form.get('street', '').strip(),
            ward=request.form.get('ward', '').strip(),
            gps_latitude=request.form.get('gps_latitude', 0.0, type=float),
            gps_longitude=request.form.get('gps_longitude', 0.0, type=float),
            economic_status=request.form.get('economic_status', 'BPL'),
            ration_card_type=request.form.get('ration_card_type', '').strip(),
            annual_income=request.form.get('annual_income', 0.0, type=float),
            owns_house=request.form.get('owns_house') == 'on',
            owns_land=request.form.get('owns_land') == 'on',
            land_area_acres=request.form.get('land_area_acres', 0.0, type=float),
            has_toilet=request.form.get('has_toilet') == 'on',
            has_electricity=request.form.get('has_electricity') == 'on',
            has_water_supply=request.form.get('has_water_supply') == 'on',
            has_gas_connection=request.form.get('has_gas_connection') == 'on',
        )
        db.session.add(family)
        db.session.commit()
        flash(f'Family "{family.family_name}" added! ID: {family.family_id_code}', 'success')
        return redirect(url_for('pop_mgmt.family_list'))

    return render_template('population_mgmt/family_form.html', family=None)


@pop_mgmt.route('/family/<int:fid>')
def family_detail(fid):
    """View family details with members."""
    family = Family.query.get_or_404(fid)
    members = Citizen.query.filter_by(family_id=fid, is_alive=True).all()
    return render_template('population_mgmt/family_detail.html',
                           family=family, members=members)


# ═══════════════════════════════════════════════════════════════
#  BIRTH & DEATH REGISTRATION
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/births')
@admin_required
def birth_list():
    """List birth records."""
    page = request.args.get('page', 1, type=int)
    births = BirthRecord.query.order_by(BirthRecord.date_of_birth.desc())\
        .paginate(page=page, per_page=15, error_out=False)
    return render_template('population_mgmt/births.html', births=births)


@pop_mgmt.route('/birth/register', methods=['GET', 'POST'])
@admin_required
def register_birth():
    """Register a new birth - auto creates citizen record."""
    if request.method == 'POST':
        dob = datetime.strptime(request.form.get('date_of_birth'), '%Y-%m-%d').date()
        child_name = request.form.get('child_name', '').strip()
        gender = request.form.get('gender', 'Male')
        ward = request.form.get('ward', '').strip()
        family_id = request.form.get('family_id', type=int)

        # Create citizen record for the newborn
        name_parts = child_name.split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''

        citizen = Citizen(
            citizen_uid=Citizen.generate_uid(),
            first_name=first_name,
            last_name=last_name,
            date_of_birth=dob,
            gender=gender,
            ward=ward,
            family_id=family_id,
            education_level='Illiterate',
            occupation='Student' if (date.today() - dob).days > 2190 else 'Unemployed',
            resident_type='permanent',
        )
        citizen.generate_qr_data()
        db.session.add(citizen)
        db.session.flush()

        # Create birth record
        birth = BirthRecord(
            certificate_no=BirthRecord.generate_certificate_no(),
            child_name=child_name,
            gender=gender,
            date_of_birth=dob,
            place_of_birth=request.form.get('place_of_birth', 'Village Health Center'),
            weight_kg=request.form.get('weight_kg', 0.0, type=float),
            father_name=request.form.get('father_name', '').strip(),
            mother_name=request.form.get('mother_name', '').strip(),
            family_id=family_id,
            citizen_id=citizen.id,
            ward=ward,
            registered_by=current_user.name,
            remarks=request.form.get('remarks', '').strip(),
        )
        db.session.add(birth)
        db.session.commit()

        flash(f'Birth registered! Certificate: {birth.certificate_no}. Population +1', 'success')
        return redirect(url_for('pop_mgmt.birth_list'))

    families = Family.query.order_by(Family.family_name).all()
    return render_template('population_mgmt/birth_form.html', families=families)


@pop_mgmt.route('/deaths')
@admin_required
def death_list():
    """List death records."""
    page = request.args.get('page', 1, type=int)
    deaths = DeathRecord.query.order_by(DeathRecord.date_of_death.desc())\
        .paginate(page=page, per_page=15, error_out=False)
    return render_template('population_mgmt/deaths.html', deaths=deaths)


@pop_mgmt.route('/death/register', methods=['GET', 'POST'])
@admin_required
def register_death():
    """Register a death - auto marks citizen as deceased."""
    if request.method == 'POST':
        dod = datetime.strptime(request.form.get('date_of_death'), '%Y-%m-%d').date()
        citizen_id = request.form.get('citizen_id', type=int)

        death = DeathRecord(
            certificate_no=DeathRecord.generate_certificate_no(),
            deceased_name=request.form.get('deceased_name', '').strip(),
            gender=request.form.get('gender', 'Male'),
            date_of_death=dod,
            date_of_birth=datetime.strptime(request.form.get('date_of_birth'), '%Y-%m-%d').date() if request.form.get('date_of_birth') else None,
            age_at_death=request.form.get('age_at_death', type=int),
            cause_of_death=request.form.get('cause_of_death', '').strip(),
            place_of_death=request.form.get('place_of_death', '').strip(),
            citizen_id=citizen_id,
            family_id=request.form.get('family_id', type=int),
            ward=request.form.get('ward', '').strip(),
            informant_name=request.form.get('informant_name', '').strip(),
            informant_relation=request.form.get('informant_relation', '').strip(),
            registered_by=current_user.name,
            remarks=request.form.get('remarks', '').strip(),
        )

        # Mark citizen as deceased
        if citizen_id:
            citizen = Citizen.query.get(citizen_id)
            if citizen:
                citizen.is_alive = False

        db.session.add(death)
        db.session.commit()

        flash(f'Death registered. Certificate: {death.certificate_no}. Population -1', 'success')
        return redirect(url_for('pop_mgmt.death_list'))

    citizens = Citizen.query.filter_by(is_alive=True).order_by(Citizen.first_name).all()
    families = Family.query.order_by(Family.family_name).all()
    return render_template('population_mgmt/death_form.html', citizens=citizens, families=families)


# ═══════════════════════════════════════════════════════════════
#  MIGRATION TRACKING
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/migration')
@admin_required
def migration_list():
    """List migration records."""
    m_type = request.args.get('type', 'all')
    page = request.args.get('page', 1, type=int)

    query = MigrationRecord.query
    if m_type != 'all':
        query = query.filter_by(migration_type=m_type)

    records = query.order_by(MigrationRecord.migration_date.desc())\
        .paginate(page=page, per_page=15, error_out=False)

    stats = {
        'total_in': MigrationRecord.query.filter_by(migration_type='in').count(),
        'total_out': MigrationRecord.query.filter_by(migration_type='out').count(),
    }
    stats['net'] = stats['total_in'] - stats['total_out']

    return render_template('population_mgmt/migration.html',
                           records=records, stats=stats, m_type=m_type)


@pop_mgmt.route('/migration/add', methods=['GET', 'POST'])
@admin_required
def add_migration():
    """Record a migration event."""
    if request.method == 'POST':
        migration = MigrationRecord(
            person_name=request.form.get('person_name', '').strip(),
            gender=request.form.get('gender', 'Male'),
            age=request.form.get('age', type=int),
            migration_type=request.form.get('migration_type', 'in'),
            migration_date=datetime.strptime(request.form.get('migration_date'), '%Y-%m-%d').date(),
            from_location=request.form.get('from_location', '').strip(),
            to_location=request.form.get('to_location', '').strip(),
            reason=request.form.get('reason', '').strip(),
            resident_type=request.form.get('resident_type', 'permanent'),
            ward=request.form.get('ward', '').strip(),
            registered_by=current_user.name,
            remarks=request.form.get('remarks', '').strip(),
        )

        citizen_id = request.form.get('citizen_id', type=int)
        if citizen_id:
            migration.citizen_id = citizen_id
            citizen = Citizen.query.get(citizen_id)
            if citizen and migration.migration_type == 'out':
                citizen.is_active = False
            elif citizen and migration.migration_type == 'in':
                citizen.is_active = True

        db.session.add(migration)
        db.session.commit()

        flash(f'Migration ({migration.migration_type}) recorded for {migration.person_name}', 'success')
        return redirect(url_for('pop_mgmt.migration_list'))

    citizens = Citizen.query.filter_by(is_alive=True).order_by(Citizen.first_name).all()
    return render_template('population_mgmt/migration_form.html', citizens=citizens)


# ═══════════════════════════════════════════════════════════════
#  AGE GROUP ANALYSIS
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/age-analysis')
def age_analysis():
    """Age group analysis dashboard."""
    citizens = Citizen.query.filter_by(is_alive=True, is_active=True).all()

    groups = {
        'infant': {'label': 'Infants (0-5)', 'icon': 'emoji-smile', 'color': '#f59e0b', 'count': 0, 'male': 0, 'female': 0},
        'student': {'label': 'Students (6-18)', 'icon': 'book', 'color': '#3b82f6', 'count': 0, 'male': 0, 'female': 0},
        'working': {'label': 'Working (19-60)', 'icon': 'briefcase', 'color': '#10b981', 'count': 0, 'male': 0, 'female': 0},
        'senior': {'label': 'Senior (60+)', 'icon': 'person-walking', 'color': '#ef4444', 'count': 0, 'male': 0, 'female': 0},
    }

    for c in citizens:
        key = c.age_group_key
        if key in groups:
            groups[key]['count'] += 1
            if c.gender == 'Male':
                groups[key]['male'] += 1
            else:
                groups[key]['female'] += 1

    total = len(citizens)
    for g in groups.values():
        g['percentage'] = round((g['count'] / total) * 100, 1) if total > 0 else 0

    return render_template('population_mgmt/age_analysis.html',
                           groups=groups, total=total)


# ═══════════════════════════════════════════════════════════════
#  OCCUPATION & EMPLOYMENT DATA
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/employment-stats')
def employment_stats():
    """Occupation and employment statistics."""
    citizens = Citizen.query.filter_by(is_alive=True, is_active=True).all()
    working_age = [c for c in citizens if 19 <= c.age <= 60]

    occ_labels = ['Farmer', 'Government Employee', 'Private Employee', 'Business', 'Unemployed', 'Student', 'Homemaker', 'Other']
    occ_data = {label: 0 for label in occ_labels}
    for c in citizens:
        if c.occupation in occ_data:
            occ_data[c.occupation] += 1
        else:
            occ_data['Other'] += 1

    employed = sum(1 for c in working_age if c.occupation not in ['Unemployed', 'Student', 'Homemaker'])
    unemployed = sum(1 for c in working_age if c.occupation == 'Unemployed')

    return render_template('population_mgmt/employment_stats.html',
                           occ_data=occ_data, total=len(citizens),
                           working_age=len(working_age),
                           employed=employed, unemployed=unemployed)


# ═══════════════════════════════════════════════════════════════
#  EDUCATION LEVEL STATISTICS
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/education-stats')
def education_stats():
    """Education level statistics and literacy report."""
    citizens = Citizen.query.filter_by(is_alive=True, is_active=True).all()

    edu_labels = ['Illiterate', 'Primary', 'High School', 'Graduate', 'Postgraduate']
    edu_data = {label: 0 for label in edu_labels}
    for c in citizens:
        if c.education_level in edu_data:
            edu_data[c.education_level] += 1
        else:
            edu_data['Illiterate'] += 1

    total = len(citizens)
    literate = total - edu_data.get('Illiterate', 0)
    literacy_rate = round((literate / total) * 100, 1) if total > 0 else 0

    return render_template('population_mgmt/education_stats.html',
                           edu_data=edu_data, total=total,
                           literate=literate, literacy_rate=literacy_rate)


# ═══════════════════════════════════════════════════════════════
#  HEALTH MONITORING
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/health')
def health_monitoring():
    """Health monitoring dashboard."""
    citizens = Citizen.query.filter_by(is_alive=True, is_active=True).all()

    pregnant_women = [c for c in citizens if c.is_pregnant]
    disabled_persons = [c for c in citizens if c.is_disabled]
    children = [c for c in citizens if c.age <= 5]

    # Vaccination stats for children
    child_ids = [c.id for c in children]
    vaccinated_children = VaccinationRecord.query.filter(
        VaccinationRecord.citizen_id.in_(child_ids)
    ).distinct(VaccinationRecord.citizen_id).count() if child_ids else 0

    # Chronic illness
    chronic = [c for c in citizens if c.chronic_illness]

    health_alerts = []
    if len(pregnant_women) > 0:
        health_alerts.append(f'{len(pregnant_women)} pregnant women need regular checkups')
    unvaccinated = len(children) - vaccinated_children
    if unvaccinated > 0:
        health_alerts.append(f'{unvaccinated} children pending vaccination')
    if len(chronic) > 0:
        health_alerts.append(f'{len(chronic)} persons with chronic illness need monitoring')

    return render_template('population_mgmt/health.html',
                           pregnant_women=pregnant_women,
                           disabled_persons=disabled_persons,
                           children=children,
                           vaccinated_children=vaccinated_children,
                           chronic=chronic,
                           health_alerts=health_alerts)


# ═══════════════════════════════════════════════════════════════
#  SMART POPULATION PREDICTION
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/prediction')
def population_prediction():
    """AI-based population prediction dashboard."""
    citizens = Citizen.query.filter_by(is_alive=True, is_active=True).all()
    families = Family.query.all()
    total_pop = len(citizens)

    # Calculate growth rate from birth/death data
    one_year_ago = date.today() - timedelta(days=365)
    births_year = BirthRecord.query.filter(BirthRecord.date_of_birth >= one_year_ago).count()
    deaths_year = DeathRecord.query.filter(DeathRecord.date_of_death >= one_year_ago).count()
    mig_in = MigrationRecord.query.filter(
        MigrationRecord.migration_date >= one_year_ago,
        MigrationRecord.migration_type == 'in'
    ).count()
    mig_out = MigrationRecord.query.filter(
        MigrationRecord.migration_date >= one_year_ago,
        MigrationRecord.migration_type == 'out'
    ).count()

    net_change = births_year - deaths_year + mig_in - mig_out
    growth_rate = round((net_change / total_pop) * 100, 2) if total_pop > 0 else 1.5

    # Forecast 10 years
    predictions = []
    r = growth_rate / 100
    for y in range(1, 11):
        projected = int(total_pop * ((1 + r) ** y))
        predictions.append({
            'year': date.today().year + y,
            'population': projected,
            'households': int(len(families) * ((1 + r * 0.7) ** y)),
            'schools_needed': max(1, projected // 500),
            'hospitals_needed': max(1, projected // 2000),
        })

    return render_template('population_mgmt/prediction.html',
                           total_pop=total_pop, growth_rate=growth_rate,
                           births_year=births_year, deaths_year=deaths_year,
                           predictions=predictions)


# ═══════════════════════════════════════════════════════════════
#  SCHEME ELIGIBILITY FINDER
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/schemes')
@admin_required
def scheme_eligibility():
    """Auto-find citizens eligible for government schemes."""
    citizens = Citizen.query.filter_by(is_alive=True, is_active=True).all()
    families = Family.query.all()
    family_map = {f.id: f for f in families}

    eligible = {
        'pension': [],
        'housing': [],
        'scholarship': [],
        'farmer_subsidy': [],
        'disability': [],
        'maternity': [],
    }

    for c in citizens:
        fam = family_map.get(c.family_id)
        # Pension: age > 60
        if c.age > 60:
            eligible['pension'].append(c)
        # Scholarship: student age and below graduate
        if 6 <= c.age <= 25 and c.education_level in ['Primary', 'High School']:
            eligible['scholarship'].append(c)
        # Housing: BPL
        if fam and fam.economic_status == 'BPL' and not fam.owns_house:
            eligible['housing'].append(c)
        # Farmer subsidy
        if c.occupation == 'Farmer':
            eligible['farmer_subsidy'].append(c)
        # Disability
        if c.is_disabled:
            eligible['disability'].append(c)
        # Maternity
        if c.is_pregnant:
            eligible['maternity'].append(c)

    return render_template('population_mgmt/scheme_eligibility.html', eligible=eligible)


# ═══════════════════════════════════════════════════════════════
#  GIS MAP POPULATION SYSTEM
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/map')
def population_map():
    """GIS map-based population system."""
    families = Family.query.filter(
        Family.gps_latitude != 0.0, Family.gps_longitude != 0.0
    ).all()

    citizens = Citizen.query.filter_by(is_alive=True, is_active=True).all()
    ward_density = {}
    for c in citizens:
        if c.ward:
            ward_density[c.ward] = ward_density.get(c.ward, 0) + 1

    map_data = []
    for f in families:
        member_count = Citizen.query.filter_by(family_id=f.id, is_alive=True).count()
        map_data.append({
            'lat': f.gps_latitude,
            'lng': f.gps_longitude,
            'family': f.family_name,
            'head': f.head_name,
            'members': member_count,
            'ward': f.ward,
            'status': f.economic_status,
        })

    return render_template('population_mgmt/map.html',
                           map_data=json.dumps(map_data),
                           ward_density=ward_density)


# ═══════════════════════════════════════════════════════════════
#  REPORTS GENERATOR
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/reports')
@admin_required
def reports():
    """Population reports generator."""
    citizens = Citizen.query.filter_by(is_alive=True, is_active=True).all()
    families = Family.query.all()

    total = len(citizens)
    male = sum(1 for c in citizens if c.gender == 'Male')
    female = total - male

    # Age distribution
    age_dist = Counter(c.age_group for c in citizens)
    edu_dist = Counter(c.education_level for c in citizens)
    occ_dist = Counter(c.occupation for c in citizens)

    # Family size distribution
    fam_sizes = Counter()
    for f in families:
        size = Citizen.query.filter_by(family_id=f.id, is_alive=True).count()
        if size <= 2:
            fam_sizes['Small (1-2)'] += 1
        elif size <= 4:
            fam_sizes['Medium (3-4)'] += 1
        elif size <= 6:
            fam_sizes['Large (5-6)'] += 1
        else:
            fam_sizes['Very Large (7+)'] += 1

    past_reports = PopulationReport.query.order_by(PopulationReport.generated_at.desc()).limit(10).all()

    return render_template('population_mgmt/reports.html',
                           total=total, male=male, female=female,
                           age_dist=dict(age_dist), edu_dist=dict(edu_dist),
                           occ_dist=dict(occ_dist), fam_sizes=dict(fam_sizes),
                           families_count=len(families),
                           past_reports=past_reports)


# ═══════════════════════════════════════════════════════════════
#  DISASTER & EMERGENCY DATA
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/disaster')
def disaster_data():
    """Disaster & emergency population data."""
    citizens = Citizen.query.filter_by(is_alive=True, is_active=True).all()
    families = Family.query.all()

    data = {
        'total': len(citizens),
        'children': sum(1 for c in citizens if c.age <= 14),
        'elderly': sum(1 for c in citizens if c.age > 60),
        'disabled': sum(1 for c in citizens if c.is_disabled),
        'pregnant': sum(1 for c in citizens if c.is_pregnant),
        'infants': sum(1 for c in citizens if c.age <= 5),
        'families': len(families),
        'bpl_families': sum(1 for f in families if f.economic_status == 'BPL'),
    }

    # Ward-wise breakdown
    ward_data = {}
    for c in citizens:
        w = c.ward or 'Unknown'
        if w not in ward_data:
            ward_data[w] = {'total': 0, 'children': 0, 'elderly': 0, 'disabled': 0}
        ward_data[w]['total'] += 1
        if c.age <= 14:
            ward_data[w]['children'] += 1
        if c.age > 60:
            ward_data[w]['elderly'] += 1
        if c.is_disabled:
            ward_data[w]['disabled'] += 1

    snapshots = DisasterPopulationData.query.order_by(
        DisasterPopulationData.snapshot_date.desc()).limit(5).all()

    return render_template('population_mgmt/disaster.html',
                           data=data, ward_data=ward_data, snapshots=snapshots)


@pop_mgmt.route('/disaster/snapshot', methods=['POST'])
@admin_required
def create_disaster_snapshot():
    """Create a disaster population snapshot."""
    citizens = Citizen.query.filter_by(is_alive=True, is_active=True).all()
    families = Family.query.all()

    snapshot = DisasterPopulationData(
        snapshot_name=request.form.get('snapshot_name', 'Emergency Snapshot'),
        total_population=len(citizens),
        total_children=sum(1 for c in citizens if c.age <= 14),
        total_elderly=sum(1 for c in citizens if c.age > 60),
        total_disabled=sum(1 for c in citizens if c.is_disabled),
        total_pregnant=sum(1 for c in citizens if c.is_pregnant),
        total_infants=sum(1 for c in citizens if c.age <= 5),
        total_families=len(families),
        total_bpl=sum(1 for f in families if f.economic_status == 'BPL'),
        emergency_type=request.form.get('emergency_type', ''),
        prepared_by=current_user.name,
        remarks=request.form.get('remarks', ''),
    )
    db.session.add(snapshot)
    db.session.commit()
    flash('Disaster population snapshot created!', 'success')
    return redirect(url_for('pop_mgmt.disaster_data'))


# ═══════════════════════════════════════════════════════════════
#  DIGITAL ID / QR CODE SYSTEM
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/digital-id/<int:cid>')
def digital_id(cid):
    """View citizen digital ID card with QR code."""
    citizen = Citizen.query.get_or_404(cid)
    family = Family.query.get(citizen.family_id) if citizen.family_id else None
    return render_template('population_mgmt/digital_id.html',
                           citizen=citizen, family=family)


# ═══════════════════════════════════════════════════════════════
#  REST API ENDPOINTS
# ═══════════════════════════════════════════════════════════════



# ═══════════════════════════════════════════════════════════════
#  QUICK DATA ENTRY API (No auth required for dev/demo)
# ═══════════════════════════════════════════════════════════════

@pop_mgmt.route('/api/quick-add/family', methods=['POST'])
def api_quick_add_family():
    """Quick API: Add a family without admin login (demo mode)."""
    try:
        data = request.get_json() or {}
        family = Family(
            family_id_code=Family.generate_family_id(),
            family_name=data.get('family_name', 'Unknown Family').strip(),
            head_name=data.get('head_name', 'Unknown').strip(),
            head_phone=data.get('head_phone', '').strip(),
            ward=data.get('ward', 'Ward 1').strip(),
            house_number=data.get('house_number', '').strip(),
            street=data.get('street', '').strip(),
            economic_status=data.get('economic_status', 'BPL'),
            ration_card_type=data.get('ration_card_type', ''),
            annual_income=float(data.get('annual_income', 0)),
            owns_house=data.get('owns_house', True),
            owns_land=data.get('owns_land', False),
            has_toilet=data.get('has_toilet', True),
            has_electricity=data.get('has_electricity', True),
            has_water_supply=data.get('has_water_supply', True),
            has_gas_connection=data.get('has_gas_connection', False),
        )
        db.session.add(family)
        db.session.commit()
        return jsonify({'success': True, 'id': family.id, 'code': family.family_id_code, 'message': f'Family "{family.family_name}" added successfully!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400


@pop_mgmt.route('/api/quick-add/citizen', methods=['POST'])
def api_quick_add_citizen():
    """Quick API: Add a citizen without admin login (demo mode)."""
    try:
        data = request.get_json() or {}
        dob_str = data.get('date_of_birth', '1990-01-01')
        dob = datetime.strptime(dob_str, '%Y-%m-%d').date()

        citizen = Citizen(
            citizen_uid=Citizen.generate_uid(),
            first_name=data.get('first_name', 'Unknown').strip(),
            last_name=data.get('last_name', '').strip(),
            date_of_birth=dob,
            gender=data.get('gender', 'Male'),
            phone=data.get('phone', '').strip(),
            ward=data.get('ward', 'Ward 1').strip(),
            house_number=data.get('house_number', '').strip(),
            street=data.get('street', '').strip(),
            marital_status=data.get('marital_status', 'Single'),
            blood_group=data.get('blood_group', ''),
            religion=data.get('religion', '').strip(),
            caste_category=data.get('caste_category', 'General'),
            education_level=data.get('education_level', 'Primary'),
            occupation=data.get('occupation', 'Farmer'),
            annual_income=float(data.get('annual_income', 0)),
            resident_type=data.get('resident_type', 'permanent'),
            is_pregnant=data.get('is_pregnant', False),
            is_disabled=data.get('is_disabled', False),
            disability_type=data.get('disability_type', '').strip(),
            chronic_illness=data.get('chronic_illness', '').strip(),
        )
        family_id = data.get('family_id')
        if family_id:
            citizen.family_id = int(family_id)
            citizen.is_family_head = data.get('is_family_head', False)

        citizen.generate_qr_data()
        db.session.add(citizen)
        db.session.commit()
        return jsonify({'success': True, 'id': citizen.id, 'uid': citizen.citizen_uid, 'message': f'{citizen.full_name} registered successfully!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400


@pop_mgmt.route('/api/quick-add/birth', methods=['POST'])
def api_quick_add_birth():
    """Quick API: Register a birth without admin login (demo mode)."""
    try:
        data = request.get_json() or {}
        dob_str = data.get('date_of_birth', date.today().strftime('%Y-%m-%d'))
        dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
        child_name = data.get('child_name', 'Baby').strip()
        gender = data.get('gender', 'Male')
        ward = data.get('ward', 'Ward 1').strip()
        family_id = data.get('family_id')

        # Auto-create citizen record for newborn
        name_parts = child_name.split(' ', 1)
        citizen = Citizen(
            citizen_uid=Citizen.generate_uid(),
            first_name=name_parts[0],
            last_name=name_parts[1] if len(name_parts) > 1 else '',
            date_of_birth=dob,
            gender=gender,
            ward=ward,
            family_id=int(family_id) if family_id else None,
            education_level='Illiterate',
            occupation='Unemployed',
            resident_type='permanent',
        )
        citizen.generate_qr_data()
        db.session.add(citizen)
        db.session.flush()

        birth = BirthRecord(
            certificate_no=BirthRecord.generate_certificate_no(),
            child_name=child_name,
            gender=gender,
            date_of_birth=dob,
            place_of_birth=data.get('place_of_birth', 'Village Health Center'),
            weight_kg=float(data.get('weight_kg', 3.2)),
            father_name=data.get('father_name', '').strip(),
            mother_name=data.get('mother_name', '').strip(),
            family_id=int(family_id) if family_id else None,
            citizen_id=citizen.id,
            ward=ward,
            registered_by='Admin',
        )
        db.session.add(birth)
        db.session.commit()
        return jsonify({'success': True, 'certificate': birth.certificate_no, 'message': f'Birth of {child_name} registered! Certificate: {birth.certificate_no}'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400


@pop_mgmt.route('/api/seed-sample-data', methods=['POST'])
def api_seed_sample_data():
    """Seed the database with realistic Indian village sample data."""
    try:
        # Check if data already exists
        existing = Citizen.query.count()
        if existing > 0:
            return jsonify({'success': False, 'message': f'Database already has {existing} citizens. Clear first or add more.'})

        import random
        from datetime import timedelta

        # Indian names data
        male_first = ['Ramesh', 'Suresh', 'Mahesh', 'Rajesh', 'Dinesh', 'Naresh', 'Ganesh', 'Umesh',
                       'Anil', 'Sunil', 'Pramod', 'Vinod', 'Manoj', 'Santosh', 'Mukesh', 'Rakesh',
                       'Amit', 'Sumit', 'Rohit', 'Mohit', 'Sanjay', 'Vijay', 'Ajay', 'Ravi',
                       'Krishna', 'Shankar', 'Gopal', 'Mohan', 'Sohan', 'Kiran']
        female_first = ['Sunita', 'Seema', 'Rekha', 'Anita', 'Geeta', 'Meena', 'Kavita', 'Savita',
                         'Priya', 'Nisha', 'Asha', 'Usha', 'Lata', 'Mamta', 'Suman', 'Kiran',
                         'Radha', 'Sita', 'Gita', 'Durga', 'Saroj', 'Pushpa', 'Kamla', 'Bibha',
                         'Poonam', 'Reena', 'Neelam', 'Ritu', 'Vandana', 'Preeti']
        last_names = ['Sharma', 'Verma', 'Gupta', 'Singh', 'Kumar', 'Yadav', 'Patel', 'Chauhan',
                       'Mishra', 'Tiwari', 'Pandey', 'Dubey', 'Shukla', 'Jha', 'Srivastava',
                       'Gautam', 'Pal', 'Nishad', 'Maurya', 'Bind', 'Rajbhar', 'Chaudhary']
        occupations = ['Farmer', 'Farmer', 'Farmer', 'Farmer', 'Government Employee', 'Private Employee',
                        'Business', 'Unemployed', 'Student', 'Homemaker', 'Homemaker', 'Homemaker']
        edu_levels = ['Illiterate', 'Primary', 'Primary', 'High School', 'High School', 'Graduate', 'Postgraduate']
        wards = ['Ward 1', 'Ward 2', 'Ward 3', 'Ward 4', 'Ward 5', 'Ward 6', 'Ward 7', 'Ward 8']
        blood_groups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'O+', 'O-']
        castes = ['General', 'OBC', 'OBC', 'SC', 'ST']
        religions = ['Hindu', 'Hindu', 'Hindu', 'Hindu', 'Hindu', 'Muslim', 'Christian']

        today = date.today()

        # Create 50-60 families
        families = []
        num_families = random.randint(55, 65)
        for i in range(num_families):
            last = random.choice(last_names)
            ward = random.choice(wards)
            eco = random.choice(['BPL', 'BPL', 'APL', 'APL', 'APL'])
            income = random.randint(30000, 80000) if eco == 'APL' else random.randint(10000, 30000)
            family = Family(
                family_id_code=Family.generate_family_id(),
                family_name=f'{last} Family',
                head_name=f'{random.choice(male_first)} {last}',
                head_phone=f'9{random.randint(100000000, 999999999)}',
                ward=ward,
                house_number=str(random.randint(1, 200)),
                street=f'{random.choice(["Main Road", "Market Lane", "Temple Street", "School Road", "River Side"])}',
                economic_status=eco,
                ration_card_type=random.choice(['AAY', 'PHH', 'NPHH', '']),
                annual_income=float(income),
                owns_house=random.random() > 0.2,
                owns_land=random.random() > 0.4,
                land_area_acres=round(random.uniform(0.5, 5.0), 1) if random.random() > 0.4 else 0,
                has_toilet=random.random() > 0.15,
                has_electricity=random.random() > 0.1,
                has_water_supply=random.random() > 0.2,
                has_gas_connection=random.random() > 0.5,
            )
            db.session.add(family)
            families.append(family)

        db.session.flush()  # Get IDs

        # Create 200-280 citizens spread across families
        citizens_created = []
        num_citizens = random.randint(220, 270)
        for i in range(num_citizens):
            family = random.choice(families)
            gender = random.choice(['Male', 'Male', 'Female', 'Female', 'Male'])
            age = random.choices(
                population=range(1, 90),
                weights=[4 if a <= 5 else (6 if a <= 18 else (5 if a <= 60 else 2)) for a in range(1, 90)],
                k=1
            )[0]
            dob = today - timedelta(days=age * 365 + random.randint(0, 364))

            first = random.choice(male_first if gender == 'Male' else female_first)
            last = family.family_name.replace(' Family', '')

            occ = 'Student' if age <= 18 else ('Homemaker' if gender == 'Female' and random.random() > 0.4 else random.choice(occupations))
            edu = 'Illiterate' if age <= 5 else random.choice(edu_levels)

            is_pregnant = gender == 'Female' and 18 <= age <= 40 and random.random() < 0.06
            is_disabled = random.random() < 0.04
            chronic = random.choice(['Diabetes', 'Hypertension', 'Asthma', '']) if random.random() < 0.08 else ''

            citizen = Citizen(
                citizen_uid=Citizen.generate_uid(),
                first_name=first,
                last_name=last,
                date_of_birth=dob,
                gender=gender,
                phone=f'9{random.randint(100000000, 999999999)}' if age >= 18 else '',
                ward=family.ward,
                house_number=family.house_number,
                street=family.street,
                marital_status='Married' if age > 20 and random.random() > 0.3 else ('Single' if age <= 18 else random.choice(['Single', 'Married', 'Widowed'])),
                blood_group=random.choice(blood_groups),
                religion=random.choice(religions),
                caste_category=random.choice(castes),
                education_level=edu,
                occupation=occ,
                annual_income=float(random.randint(0, 60000)) if occ not in ['Student', 'Unemployed', 'Homemaker'] else 0,
                family_id=family.id,
                resident_type='permanent',
                is_pregnant=is_pregnant,
                is_disabled=is_disabled,
                disability_type=random.choice(['Visual', 'Hearing', 'Physical', 'Mental']) if is_disabled else '',
                chronic_illness=chronic,
            )
            citizen.generate_qr_data()
            db.session.add(citizen)
            citizens_created.append(citizen)

        db.session.flush()

        # Set first member of each family as head
        for family in families:
            fam_members = [c for c in citizens_created if c.family_id == family.id and c.gender == 'Male']
            if fam_members:
                head = max(fam_members, key=lambda c: c.date_of_birth)  # oldest
                head.is_family_head = True
                family.head_name = head.full_name

        # Create 15-25 birth records (recent)
        num_births = random.randint(15, 25)
        for i in range(num_births):
            family = random.choice(families)
            gender = random.choice(['Male', 'Female'])
            days_ago = random.randint(1, 365 * 2)
            dob = today - timedelta(days=days_ago)
            first = random.choice(male_first if gender == 'Male' else female_first)
            last = family.family_name.replace(' Family', '')
            child_citizen = Citizen(
                citizen_uid=Citizen.generate_uid(),
                first_name=first,
                last_name=last,
                date_of_birth=dob,
                gender=gender,
                ward=family.ward,
                family_id=family.id,
                education_level='Illiterate',
                occupation='Unemployed',
                resident_type='permanent',
            )
            child_citizen.generate_qr_data()
            db.session.add(child_citizen)
            db.session.flush()

            birth = BirthRecord(
                certificate_no=BirthRecord.generate_certificate_no(),
                child_name=f'{first} {last}',
                gender=gender,
                date_of_birth=dob,
                place_of_birth=random.choice(['Village Health Center', 'District Hospital', 'Home', 'PHC']),
                weight_kg=round(random.uniform(2.5, 4.2), 1),
                father_name=family.head_name,
                mother_name=random.choice(female_first) + ' ' + last,
                family_id=family.id,
                citizen_id=child_citizen.id,
                ward=family.ward,
                registered_by='Admin',
            )
            db.session.add(birth)

        # Create 8-12 death records
        num_deaths = random.randint(8, 12)
        for i in range(num_deaths):
            family = random.choice(families)
            gender = random.choice(['Male', 'Female'])
            age_at_death = random.randint(55, 90)
            days_ago = random.randint(30, 365 * 2)
            dod = today - timedelta(days=days_ago)
            dob_death = dod - timedelta(days=age_at_death * 365)
            last = family.family_name.replace(' Family', '')
            first = random.choice(male_first if gender == 'Male' else female_first)
            death = DeathRecord(
                certificate_no=DeathRecord.generate_certificate_no(),
                deceased_name=f'{first} {last}',
                gender=gender,
                date_of_death=dod,
                date_of_birth=dob_death,
                age_at_death=age_at_death,
                cause_of_death=random.choice(['Natural Causes', 'Heart Disease', 'Diabetes Complications', 'Old Age', 'Accident']),
                place_of_death=random.choice(['Home', 'District Hospital', 'Village']),
                family_id=family.id,
                ward=family.ward,
                informant_name=family.head_name,
                informant_relation='Family Member',
                registered_by='Admin',
            )
            db.session.add(death)

        # Create 10-15 migration records
        num_migrations = random.randint(10, 15)
        for i in range(num_migrations):
            family = random.choice(families)
            gender = random.choice(['Male', 'Female'])
            mig_type = random.choice(['in', 'out', 'in', 'out', 'in'])
            days_ago = random.randint(30, 365 * 3)
            first = random.choice(male_first if gender == 'Male' else female_first)
            last = family.family_name.replace(' Family', '')
            migration = MigrationRecord(
                person_name=f'{first} {last}',
                gender=gender,
                age=random.randint(18, 45),
                migration_type=mig_type,
                migration_date=today - timedelta(days=days_ago),
                from_location='City' if mig_type == 'in' else 'Village',
                to_location='Village' if mig_type == 'in' else 'City',
                reason=random.choice(['Employment', 'Marriage', 'Education', 'Family', 'Other']),
                resident_type='permanent',
                ward=family.ward,
                family_id=family.id,
                registered_by='Admin',
            )
            db.session.add(migration)

        db.session.commit()

        total_citizens = Citizen.query.filter_by(is_alive=True, is_active=True).count()
        total_fam = Family.query.count()
        return jsonify({
            'success': True,
            'message': f'✅ Sample data seeded! {total_citizens} citizens, {total_fam} families, {num_births} births, {num_deaths} deaths, {num_migrations} migrations added.',
            'stats': {
                'citizens': total_citizens,
                'families': total_fam,
                'births': num_births,
                'deaths': num_deaths,
                'migrations': num_migrations
            }
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@pop_mgmt.route('/api/clear-data', methods=['POST'])
def api_clear_data():
    """Clear all population data (for demo reset)."""
    try:
        MigrationRecord.query.delete()
        DeathRecord.query.delete()
        BirthRecord.query.delete()
        Citizen.query.delete()
        Family.query.delete()
        db.session.commit()
        return jsonify({'success': True, 'message': '🗑️ All population data cleared successfully!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@pop_mgmt.route('/api/stats')
def api_pop_stats():
    """API: Real-time population statistics."""
    citizens = Citizen.query.filter_by(is_alive=True, is_active=True).all()
    families = Family.query.all()
    total = len(citizens)
    male = sum(1 for c in citizens if c.gender == 'Male')
    female = total - male

    return jsonify({
        'total': total, 'male': male, 'female': female,
        'gender_ratio': round((female / male) * 1000) if male > 0 else 0,
        'families': len(families),
        'infants': sum(1 for c in citizens if c.age <= 5),
        'students': sum(1 for c in citizens if 6 <= c.age <= 18),
        'working': sum(1 for c in citizens if 19 <= c.age <= 60),
        'seniors': sum(1 for c in citizens if c.age > 60),
        'births_total': BirthRecord.query.count(),
        'deaths_total': DeathRecord.query.count(),
    })


@pop_mgmt.route('/api/citizen/<uid>')
def api_citizen_lookup(uid):
    """API: Lookup citizen by UID or scan QR."""
    citizen = Citizen.query.filter_by(citizen_uid=uid).first()
    if not citizen:
        return jsonify({'error': 'Citizen not found'}), 404

    return jsonify({
        'uid': citizen.citizen_uid,
        'name': citizen.full_name,
        'age': citizen.age,
        'gender': citizen.gender,
        'ward': citizen.ward,
        'family_id': citizen.family_id,
        'occupation': citizen.occupation,
        'education': citizen.education_level,
    })
