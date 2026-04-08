"""
Database Models for Smart Village Development System
=====================================================
Defines all SQLAlchemy ORM models representing the database tables:
- User: stores user information and authentication data
- Complaint: stores citizen complaints
- Scheme: stores government scheme information
- Application: stores scheme application records
- Resource: stores resource usage data (water, electricity, waste)
- Announcement: stores village announcements
- Budget: stores budget allocation data
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

# Initialize SQLAlchemy instance
db = SQLAlchemy()


class User(UserMixin, db.Model):
    """
    User Model
    ----------
    Stores user information including credentials and role.
    Roles: 'admin' or 'citizen'
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(15), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='citizen')  # 'admin' or 'citizen'
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)  # Identity verification status
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    complaints = db.relationship('Complaint', backref='author', lazy='dynamic')
    applications = db.relationship('Application', backref='applicant', lazy='dynamic')
    
    def set_password(self, password):
        """Hash and set the user's password."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify the provided password against the stored hash."""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.name} ({self.role})>'


class Complaint(db.Model):
    """
    Complaint Model
    ---------------
    Stores citizen complaints with status tracking.
    Statuses: 'pending', 'in_progress', 'resolved', 'rejected'
    """
    __tablename__ = 'complaints'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)  # water, electricity, road, sanitation, other
    priority = db.Column(db.String(20), default='medium')  # low, medium, high, urgent
    status = db.Column(db.String(20), default='pending')  # pending, in_progress, resolved, rejected
    admin_remarks = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Complaint {self.id}: {self.title}>'


class Scheme(db.Model):
    """
    Scheme Model
    ------------
    Stores government scheme information for citizen awareness.
    """
    __tablename__ = 'schemes'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    eligibility = db.Column(db.Text, nullable=False)
    benefits = db.Column(db.Text, nullable=True)
    department = db.Column(db.String(100), nullable=True)
    last_date = db.Column(db.Date, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    applications = db.relationship('Application', backref='scheme', lazy='dynamic')
    
    def __repr__(self):
        return f'<Scheme {self.name}>'


class Application(db.Model):
    """
    Application Model
    -----------------
    Stores scheme application records linking users to schemes.
    Statuses: 'pending', 'approved', 'rejected'
    """
    __tablename__ = 'applications'
    
    id = db.Column(db.Integer, primary_key=True)
    scheme_id = db.Column(db.Integer, db.ForeignKey('schemes.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    remarks = db.Column(db.Text, nullable=True)
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Application {self.id}: Scheme {self.scheme_id} by User {self.user_id}>'


class Resource(db.Model):
    """
    Resource Model
    --------------
    Stores resource usage data for monitoring village resources.
    Types: 'water', 'electricity', 'waste'
    """
    __tablename__ = 'resources'
    
    id = db.Column(db.Integer, primary_key=True)
    resource_type = db.Column(db.String(30), nullable=False)  # water, electricity, waste
    area = db.Column(db.String(100), nullable=True)  # village area/sector
    usage_value = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), nullable=False)  # liters, kWh, kg
    month = db.Column(db.String(20), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Resource {self.resource_type}: {self.usage_value} {self.unit}>'


class Announcement(db.Model):
    """
    Announcement Model
    ------------------
    Stores village announcements for citizen awareness.
    """
    __tablename__ = 'announcements'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), default='general')  # general, urgent, event, notice
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Announcement {self.title}>'


class Budget(db.Model):
    """
    Budget Model
    ------------
    Stores budget allocation and expenditure data.
    """
    __tablename__ = 'budgets'
    
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(100), nullable=False)  # infrastructure, health, education, agriculture, sanitation
    allocated_amount = db.Column(db.Float, nullable=False)
    spent_amount = db.Column(db.Float, default=0.0)
    financial_year = db.Column(db.String(10), nullable=False)  # e.g., "2025-26"
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    @property
    def utilization_percentage(self):
        """Calculate budget utilization percentage."""
        if self.allocated_amount > 0:
            return round((self.spent_amount / self.allocated_amount) * 100, 2)
        return 0.0
    
    def __repr__(self):
        return f'<Budget {self.category}: ₹{self.allocated_amount}>'


class Population(db.Model):
    """
    Population Model
    -----------------
    Stores ward-level demographic data for village population tracking
    and calculation. Enables analysis by gender, age group, area,
    growth projections, density, vital stats, migration, employment,
    BPL/APL census, caste distribution, and disability census.
    """
    __tablename__ = 'population'
    
    id = db.Column(db.Integer, primary_key=True)
    ward = db.Column(db.String(50), nullable=False)           # Ward 1, Ward 2, etc.
    area_name = db.Column(db.String(100), nullable=True)      # Descriptive area name
    male_count = db.Column(db.Integer, nullable=False, default=0)
    female_count = db.Column(db.Integer, nullable=False, default=0)
    children_0_14 = db.Column(db.Integer, nullable=False, default=0)   # Age 0-14
    youth_15_29 = db.Column(db.Integer, nullable=False, default=0)     # Age 15-29
    adults_30_59 = db.Column(db.Integer, nullable=False, default=0)    # Age 30-59
    seniors_60_plus = db.Column(db.Integer, nullable=False, default=0) # Age 60+
    households = db.Column(db.Integer, nullable=False, default=0)
    literacy_rate = db.Column(db.Float, nullable=True, default=0.0)    # Percentage
    survey_year = db.Column(db.Integer, nullable=False, default=2026)
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)

    # ── Advanced Demographic Fields ──
    area_sq_km = db.Column(db.Float, nullable=True, default=0.0)          # Ward area in sq km
    growth_rate = db.Column(db.Float, nullable=True, default=0.0)         # Annual growth rate %
    birth_rate = db.Column(db.Float, nullable=True, default=0.0)          # Births per 1000
    death_rate = db.Column(db.Float, nullable=True, default=0.0)          # Deaths per 1000
    infant_mortality_rate = db.Column(db.Float, nullable=True, default=0.0)  # Infant deaths per 1000 births
    migration_in = db.Column(db.Integer, nullable=True, default=0)        # People moved in
    migration_out = db.Column(db.Integer, nullable=True, default=0)       # People moved out
    employed_count = db.Column(db.Integer, nullable=True, default=0)      # Employed persons
    unemployed_count = db.Column(db.Integer, nullable=True, default=0)    # Unemployed persons
    bpl_households = db.Column(db.Integer, nullable=True, default=0)      # Below Poverty Line
    apl_households = db.Column(db.Integer, nullable=True, default=0)      # Above Poverty Line
    sc_population = db.Column(db.Integer, nullable=True, default=0)       # Scheduled Caste
    st_population = db.Column(db.Integer, nullable=True, default=0)       # Scheduled Tribe
    obc_population = db.Column(db.Integer, nullable=True, default=0)      # Other Backward Classes
    general_population = db.Column(db.Integer, nullable=True, default=0)  # General category
    disabled_count = db.Column(db.Integer, nullable=True, default=0)      # Persons with disability
    voters_count = db.Column(db.Integer, nullable=True, default=0)        # Registered voters
    avg_annual_income = db.Column(db.Float, nullable=True, default=0.0)   # Avg annual income ₹

    @property
    def total_population(self):
        """Calculate total population from male + female counts."""
        return self.male_count + self.female_count
    
    @property
    def gender_ratio(self):
        """Calculate females per 1000 males."""
        if self.male_count > 0:
            return round((self.female_count / self.male_count) * 1000)
        return 0
    
    @property
    def avg_household_size(self):
        """Average number of people per household."""
        if self.households > 0:
            return round(self.total_population / self.households, 1)
        return 0.0

    @property
    def population_density(self):
        """People per sq km."""
        if self.area_sq_km and self.area_sq_km > 0:
            return round(self.total_population / self.area_sq_km, 1)
        return 0.0

    @property
    def dependency_ratio(self):
        """Ratio of dependents (children + seniors) to working-age (youth + adults)."""
        working = self.youth_15_29 + self.adults_30_59
        dependents = self.children_0_14 + self.seniors_60_plus
        if working > 0:
            return round((dependents / working) * 100, 1)
        return 0.0

    @property
    def child_dependency_ratio(self):
        """Ratio of children to working-age population."""
        working = self.youth_15_29 + self.adults_30_59
        if working > 0:
            return round((self.children_0_14 / working) * 100, 1)
        return 0.0

    @property
    def old_age_dependency_ratio(self):
        """Ratio of seniors to working-age population."""
        working = self.youth_15_29 + self.adults_30_59
        if working > 0:
            return round((self.seniors_60_plus / working) * 100, 1)
        return 0.0

    @property
    def workforce_participation(self):
        """Percentage of working population that is employed."""
        working_age = self.youth_15_29 + self.adults_30_59
        if working_age > 0 and self.employed_count:
            return round((self.employed_count / working_age) * 100, 1)
        return 0.0

    @property
    def unemployment_rate(self):
        """Unemployment rate as percentage."""
        total_labor = (self.employed_count or 0) + (self.unemployed_count or 0)
        if total_labor > 0:
            return round((self.unemployed_count / total_labor) * 100, 1)
        return 0.0

    @property
    def net_migration(self):
        """Net migration (in - out)."""
        return (self.migration_in or 0) - (self.migration_out or 0)

    @property
    def bpl_percentage(self):
        """Percentage of BPL households."""
        if self.households > 0 and self.bpl_households:
            return round((self.bpl_households / self.households) * 100, 1)
        return 0.0

    def forecast_population(self, years=5):
        """Forecast population for future years using compound growth."""
        rate = (self.growth_rate or 0) / 100
        current = self.total_population
        projections = []
        for y in range(1, years + 1):
            projected = int(current * ((1 + rate) ** y))
            projections.append({
                'year': self.survey_year + y,
                'population': projected
            })
        return projections

    def __repr__(self):
        return f'<Population {self.ward}: {self.total_population} people>'
