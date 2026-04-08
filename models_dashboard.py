"""
Dashboard Module Models for Smart Village Development System
==============================================================
Models for Development Projects, Emergency Resources, Village Locations (GIS),
and extended citizen verification support.
"""

from datetime import datetime, date
from models import db


# ═══════════════════════════════════════════════
#  VILLAGE DEVELOPMENT PROJECTS
# ═══════════════════════════════════════════════

class DevelopmentProject(db.Model):
    """Village development project tracking."""
    __tablename__ = 'development_projects'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # road, water_pipeline, school, hospital, bridge, drainage, electrification, park
    description = db.Column(db.Text, nullable=True)
    location = db.Column(db.String(200), nullable=True)
    ward = db.Column(db.String(50), nullable=True)
    contractor = db.Column(db.String(150), nullable=True)
    budget_allocated = db.Column(db.Float, default=0.0)
    budget_spent = db.Column(db.Float, default=0.0)
    start_date = db.Column(db.Date, nullable=True)
    expected_end_date = db.Column(db.Date, nullable=True)
    actual_end_date = db.Column(db.Date, nullable=True)
    progress_percent = db.Column(db.Integer, default=0)  # 0-100
    status = db.Column(db.String(30), default='planned')  # planned, in_progress, completed, on_hold, cancelled
    priority = db.Column(db.String(20), default='medium')  # low, medium, high, urgent
    funding_source = db.Column(db.String(100), nullable=True)  # govt_central, govt_state, panchayat, ngo, csr
    remarks = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def budget_utilization(self):
        if self.budget_allocated and self.budget_allocated > 0:
            return round((self.budget_spent / self.budget_allocated) * 100, 1)
        return 0.0

    @property
    def is_overdue(self):
        if self.expected_end_date and self.status != 'completed':
            return date.today() > self.expected_end_date
        return False

    @property
    def days_remaining(self):
        if self.expected_end_date:
            delta = self.expected_end_date - date.today()
            return delta.days
        return None

    def __repr__(self):
        return f'<Project {self.title}: {self.status}>'


# ═══════════════════════════════════════════════
#  EMERGENCY RESOURCE MANAGEMENT
# ═══════════════════════════════════════════════

class EmergencyResource(db.Model):
    """Relief/Emergency resources inventory."""
    __tablename__ = 'emergency_resources'

    id = db.Column(db.Integer, primary_key=True)
    resource_name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # food, water, medicine, shelter, equipment, clothing
    quantity = db.Column(db.Integer, default=0)
    unit = db.Column(db.String(30), default='units')
    location = db.Column(db.String(200), nullable=True)
    status = db.Column(db.String(30), default='available')  # available, deployed, depleted, expired
    expiry_date = db.Column(db.Date, nullable=True)
    last_checked = db.Column(db.DateTime, default=datetime.utcnow)
    remarks = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def is_low_stock(self):
        return self.quantity < 10

    @property
    def is_expired(self):
        if self.expiry_date:
            return date.today() > self.expiry_date
        return False

    def __repr__(self):
        return f'<EmergencyResource {self.resource_name}: {self.quantity}>'


# ═══════════════════════════════════════════════
#  VILLAGE GIS LOCATIONS
# ═══════════════════════════════════════════════

class VillageLocation(db.Model):
    """GIS locations for village map features."""
    __tablename__ = 'village_locations'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # house, school, hospital, temple, well, road, shop, panchayat, bus_stop, park
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    ward = db.Column(db.String(50), nullable=True)
    description = db.Column(db.Text, nullable=True)
    address = db.Column(db.String(200), nullable=True)
    population_count = db.Column(db.Integer, default=0)  # for houses
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Location {self.name}: ({self.latitude}, {self.longitude})>'


# ═══════════════════════════════════════════════
#  DISASTER INCIDENT LOG
# ═══════════════════════════════════════════════

class DisasterIncident(db.Model):
    """Disaster/Emergency incident tracking log."""
    __tablename__ = 'disaster_incidents'

    id = db.Column(db.Integer, primary_key=True)
    incident_type = db.Column(db.String(50), nullable=False)  # flood, fire, earthquake, cyclone, drought, epidemic, landslide
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    location = db.Column(db.String(200), nullable=True)
    affected_population = db.Column(db.Integer, default=0)
    casualties = db.Column(db.Integer, default=0)
    injuries = db.Column(db.Integer, default=0)
    property_damage_estimate = db.Column(db.Float, default=0.0)  # in lakhs
    relief_distributed = db.Column(db.Float, default=0.0)  # amount in lakhs
    status = db.Column(db.String(30), default='ongoing')  # ongoing, contained, resolved, monitoring
    response_teams = db.Column(db.Text, nullable=True)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Disaster {self.incident_type}: {self.title}>'
