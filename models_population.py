"""
Population Management System - Advanced Models
=================================================
Comprehensive models for the village population management system:
- Citizen: Individual citizen records with Digital ID / QR
- Family: Family-wise tracking with GPS, economic status
- BirthRecord / DeathRecord: Vital events with auto population update
- MigrationRecord: In/out migration tracking
- HealthMonitoring: Pregnant women, vaccinations, disabilities
- SchemeEligibility: Government scheme matching
- PopulationReport: Generated reports log
- DisasterData: Emergency population data snapshots
"""

import uuid
import hashlib
from datetime import datetime, date
from models import db


class Citizen(db.Model):
    """
    Individual citizen record with unique Digital ID and QR code.
    Core entity linking families, birth/death, migration, health, etc.
    """
    __tablename__ = 'citizens'

    id = db.Column(db.Integer, primary_key=True)
    citizen_uid = db.Column(db.String(20), unique=True, nullable=False)   # e.g. VIL-2026-000001
    qr_code_data = db.Column(db.String(255), nullable=True)              # QR payload
    
    # Personal Info
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(10), nullable=False)                     # Male / Female / Other
    aadhaar_number = db.Column(db.String(12), nullable=True)
    phone = db.Column(db.String(15), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    photo_url = db.Column(db.String(255), nullable=True)

    # Address
    house_number = db.Column(db.String(30), nullable=True)
    street = db.Column(db.String(200), nullable=True)
    ward = db.Column(db.String(50), nullable=True)
    gps_latitude = db.Column(db.Float, nullable=True)
    gps_longitude = db.Column(db.Float, nullable=True)

    # Demographics
    marital_status = db.Column(db.String(20), default='Single')           # Single, Married, Widowed, Divorced
    blood_group = db.Column(db.String(5), nullable=True)
    religion = db.Column(db.String(50), nullable=True)
    caste_category = db.Column(db.String(20), nullable=True)              # SC, ST, OBC, General
    mother_tongue = db.Column(db.String(50), nullable=True)

    # Education & Occupation
    education_level = db.Column(db.String(30), default='Illiterate')      # Illiterate, Primary, High School, Graduate, Postgraduate
    occupation = db.Column(db.String(50), default='Unemployed')           # Farmer, Govt Employee, Private, Business, Unemployed, Student, Homemaker
    annual_income = db.Column(db.Float, default=0.0)

    # Family
    family_id = db.Column(db.Integer, db.ForeignKey('families.id'), nullable=True)
    is_family_head = db.Column(db.Boolean, default=False)

    # Status
    resident_type = db.Column(db.String(20), default='permanent')        # permanent, temporary
    is_alive = db.Column(db.Boolean, default=True)
    is_active = db.Column(db.Boolean, default=True)                      # still in village

    # Health flags
    is_pregnant = db.Column(db.Boolean, default=False)
    is_disabled = db.Column(db.Boolean, default=False)
    disability_type = db.Column(db.String(100), nullable=True)
    chronic_illness = db.Column(db.String(200), nullable=True)

    # Timestamps
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    family = db.relationship('Family', backref='members', foreign_keys=[family_id])
    vaccinations = db.relationship('VaccinationRecord', backref='citizen', lazy='dynamic')

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def age(self):
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )

    @property
    def age_group(self):
        a = self.age
        if a <= 5:
            return 'Infant (0-5)'
        elif a <= 18:
            return 'Student (6-18)'
        elif a <= 60:
            return 'Working (19-60)'
        else:
            return 'Senior (60+)'

    @property
    def age_group_key(self):
        a = self.age
        if a <= 5:
            return 'infant'
        elif a <= 18:
            return 'student'
        elif a <= 60:
            return 'working'
        else:
            return 'senior'

    @staticmethod
    def generate_uid():
        """Generate a unique citizen ID."""
        year = datetime.now().year
        last = Citizen.query.order_by(Citizen.id.desc()).first()
        num = (last.id + 1) if last else 1
        return f"VIL-{year}-{num:06d}"

    def generate_qr_data(self):
        """Generate QR code data string."""
        self.qr_code_data = f"CITIZEN:{self.citizen_uid}|{self.full_name}|{self.date_of_birth}|{self.gender}|FAM:{self.family_id or 'N/A'}"
        return self.qr_code_data

    def __repr__(self):
        return f'<Citizen {self.citizen_uid}: {self.full_name}>'


class Family(db.Model):
    """
    Family unit with head, address, GPS, and economic status.
    """
    __tablename__ = 'families'

    id = db.Column(db.Integer, primary_key=True)
    family_id_code = db.Column(db.String(20), unique=True, nullable=False)  # e.g. FAM-001
    family_name = db.Column(db.String(100), nullable=False)

    # Head of Family
    head_name = db.Column(db.String(100), nullable=False)
    head_phone = db.Column(db.String(15), nullable=True)
    head_aadhaar = db.Column(db.String(12), nullable=True)

    # Address
    house_number = db.Column(db.String(30), nullable=True)
    street = db.Column(db.String(200), nullable=True)
    ward = db.Column(db.String(50), nullable=True)
    gps_latitude = db.Column(db.Float, nullable=True)
    gps_longitude = db.Column(db.Float, nullable=True)

    # Economics
    economic_status = db.Column(db.String(10), default='BPL')             # BPL, APL
    ration_card_type = db.Column(db.String(20), nullable=True)            # AAY, PHH, NPHH
    annual_income = db.Column(db.Float, default=0.0)
    owns_house = db.Column(db.Boolean, default=True)
    owns_land = db.Column(db.Boolean, default=False)
    land_area_acres = db.Column(db.Float, default=0.0)

    # Amenities
    has_toilet = db.Column(db.Boolean, default=True)
    has_electricity = db.Column(db.Boolean, default=True)
    has_water_supply = db.Column(db.Boolean, default=True)
    has_gas_connection = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def member_count(self):
        return len(self.members) if self.members else 0

    @staticmethod
    def generate_family_id():
        last = Family.query.order_by(Family.id.desc()).first()
        num = (last.id + 1) if last else 1
        return f"FAM-{num:04d}"

    def __repr__(self):
        return f'<Family {self.family_id_code}: {self.family_name}>'


class BirthRecord(db.Model):
    """
    Birth registration - auto increases population.
    Can generate birth certificate.
    """
    __tablename__ = 'birth_records'

    id = db.Column(db.Integer, primary_key=True)
    certificate_no = db.Column(db.String(30), unique=True, nullable=False)
    child_name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    place_of_birth = db.Column(db.String(200), default='Village Health Center')
    weight_kg = db.Column(db.Float, nullable=True)

    # Parents
    father_name = db.Column(db.String(100), nullable=True)
    mother_name = db.Column(db.String(100), nullable=True)
    father_citizen_id = db.Column(db.Integer, db.ForeignKey('citizens.id'), nullable=True)
    mother_citizen_id = db.Column(db.Integer, db.ForeignKey('citizens.id'), nullable=True)
    family_id = db.Column(db.Integer, db.ForeignKey('families.id'), nullable=True)

    # Linked citizen record (created on registration)
    citizen_id = db.Column(db.Integer, db.ForeignKey('citizens.id'), nullable=True)

    ward = db.Column(db.String(50), nullable=True)
    registered_by = db.Column(db.String(100), nullable=True)
    remarks = db.Column(db.Text, nullable=True)

    registered_at = db.Column(db.DateTime, default=datetime.utcnow)

    @staticmethod
    def generate_certificate_no():
        year = datetime.now().year
        last = BirthRecord.query.order_by(BirthRecord.id.desc()).first()
        num = (last.id + 1) if last else 1
        return f"BC-{year}-{num:05d}"

    def __repr__(self):
        return f'<Birth {self.certificate_no}: {self.child_name}>'


class DeathRecord(db.Model):
    """
    Death registration - auto decreases population.
    Can generate death certificate.
    """
    __tablename__ = 'death_records'

    id = db.Column(db.Integer, primary_key=True)
    certificate_no = db.Column(db.String(30), unique=True, nullable=False)
    deceased_name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    date_of_death = db.Column(db.Date, nullable=False)
    date_of_birth = db.Column(db.Date, nullable=True)
    age_at_death = db.Column(db.Integer, nullable=True)
    cause_of_death = db.Column(db.String(200), nullable=True)
    place_of_death = db.Column(db.String(200), nullable=True)

    # Linked citizen
    citizen_id = db.Column(db.Integer, db.ForeignKey('citizens.id'), nullable=True)
    family_id = db.Column(db.Integer, db.ForeignKey('families.id'), nullable=True)

    ward = db.Column(db.String(50), nullable=True)
    informant_name = db.Column(db.String(100), nullable=True)
    informant_relation = db.Column(db.String(50), nullable=True)
    registered_by = db.Column(db.String(100), nullable=True)
    remarks = db.Column(db.Text, nullable=True)

    registered_at = db.Column(db.DateTime, default=datetime.utcnow)

    @staticmethod
    def generate_certificate_no():
        year = datetime.now().year
        last = DeathRecord.query.order_by(DeathRecord.id.desc()).first()
        num = (last.id + 1) if last else 1
        return f"DC-{year}-{num:05d}"

    def __repr__(self):
        return f'<Death {self.certificate_no}: {self.deceased_name}>'


class MigrationRecord(db.Model):
    """
    Track people moving in/out of the village.
    """
    __tablename__ = 'migration_records'

    id = db.Column(db.Integer, primary_key=True)
    citizen_id = db.Column(db.Integer, db.ForeignKey('citizens.id'), nullable=True)
    person_name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    age = db.Column(db.Integer, nullable=True)

    migration_type = db.Column(db.String(10), nullable=False)            # in, out
    migration_date = db.Column(db.Date, nullable=False)
    from_location = db.Column(db.String(200), nullable=True)
    to_location = db.Column(db.String(200), nullable=True)
    reason = db.Column(db.String(200), nullable=True)                    # employment, marriage, education, family, other
    resident_type = db.Column(db.String(20), default='permanent')        # permanent, temporary

    ward = db.Column(db.String(50), nullable=True)
    family_id = db.Column(db.Integer, db.ForeignKey('families.id'), nullable=True)
    registered_by = db.Column(db.String(100), nullable=True)
    remarks = db.Column(db.Text, nullable=True)

    registered_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Migration {self.migration_type}: {self.person_name}>'


class VaccinationRecord(db.Model):
    """
    Individual vaccination records for citizens.
    """
    __tablename__ = 'vaccination_records'

    id = db.Column(db.Integer, primary_key=True)
    citizen_id = db.Column(db.Integer, db.ForeignKey('citizens.id'), nullable=False)
    vaccine_name = db.Column(db.String(100), nullable=False)
    dose_number = db.Column(db.Integer, default=1)
    vaccination_date = db.Column(db.Date, nullable=False)
    next_due_date = db.Column(db.Date, nullable=True)
    administered_by = db.Column(db.String(100), nullable=True)
    venue = db.Column(db.String(100), nullable=True)
    batch_number = db.Column(db.String(50), nullable=True)
    remarks = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Vaccination {self.vaccine_name} for Citizen#{self.citizen_id}>'


class SchemeEligibility(db.Model):
    """
    Auto-matched government scheme eligibility per citizen.
    """
    __tablename__ = 'scheme_eligibility'

    id = db.Column(db.Integer, primary_key=True)
    citizen_id = db.Column(db.Integer, db.ForeignKey('citizens.id'), nullable=False)
    scheme_name = db.Column(db.String(200), nullable=False)
    scheme_type = db.Column(db.String(50), nullable=False)               # pension, housing, scholarship, subsidy, health
    eligibility_reason = db.Column(db.Text, nullable=True)
    is_applied = db.Column(db.Boolean, default=False)
    is_approved = db.Column(db.Boolean, default=False)
    matched_at = db.Column(db.DateTime, default=datetime.utcnow)

    citizen = db.relationship('Citizen', backref='scheme_matches')

    def __repr__(self):
        return f'<Eligibility {self.scheme_name} -> Citizen#{self.citizen_id}>'


class PopulationReport(db.Model):
    """
    Generated population reports log.
    """
    __tablename__ = 'population_reports'

    id = db.Column(db.Integer, primary_key=True)
    report_type = db.Column(db.String(50), nullable=False)               # daily, monthly, age_distribution, family_size, growth
    report_title = db.Column(db.String(200), nullable=False)
    report_data = db.Column(db.Text, nullable=True)                      # JSON data
    generated_by = db.Column(db.String(100), nullable=True)
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Report {self.report_type}: {self.report_title}>'


class DisasterPopulationData(db.Model):
    """
    Emergency/disaster population snapshots.
    """
    __tablename__ = 'disaster_population_data'

    id = db.Column(db.Integer, primary_key=True)
    snapshot_name = db.Column(db.String(200), nullable=False)
    snapshot_date = db.Column(db.DateTime, default=datetime.utcnow)

    total_population = db.Column(db.Integer, default=0)
    total_children = db.Column(db.Integer, default=0)
    total_elderly = db.Column(db.Integer, default=0)
    total_disabled = db.Column(db.Integer, default=0)
    total_pregnant = db.Column(db.Integer, default=0)
    total_infants = db.Column(db.Integer, default=0)
    total_families = db.Column(db.Integer, default=0)
    total_bpl = db.Column(db.Integer, default=0)

    ward_data = db.Column(db.Text, nullable=True)                        # JSON per-ward breakdown
    emergency_type = db.Column(db.String(50), nullable=True)             # flood, cyclone, earthquake, fire
    prepared_by = db.Column(db.String(100), nullable=True)
    remarks = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f'<DisasterData {self.snapshot_name}>'
