"""
Database Initialization Script
===============================
Creates all tables and populates the database with sample data
for testing and demonstration purposes.

Usage: python init_db.py
"""

from datetime import datetime, date, timedelta
from app import app
from models import db, User, Complaint, Scheme, Application, Resource, Announcement, Budget, Population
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


def init_database():
    """Initialize database with sample data."""
    with app.app_context():
        # Drop all existing tables and recreate
        db.drop_all()
        db.create_all()
        print("✅ Database tables created successfully!")
        
        # ─── CREATE ADMIN USER ───
        admin = User(
            name='Village Admin',
            email='admin@village.com',
            phone='9876543210',
            address='Gram Panchayat Office, Village Center',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
        # ─── CREATE CITIZEN USERS ───
        citizens = [
            User(name='Rajesh Kumar', email='rajesh@village.com',
                 phone='9876543211', address='Ward 1, Main Road', role='citizen'),
            User(name='Sunita Devi', email='sunita@village.com',
                 phone='9876543212', address='Ward 2, Temple Street', role='citizen'),
            User(name='Amit Singh', email='amit@village.com',
                 phone='9876543213', address='Ward 3, Market Area', role='citizen'),
            User(name='Priya Sharma', email='priya@village.com',
                 phone='9876543214', address='Ward 4, School Lane', role='citizen'),
            User(name='Vikram Patel', email='vikram@village.com',
                 phone='9876543215', address='Ward 1, River Road', role='citizen'),
            User(name='Meena Kumari', email='meena@village.com',
                 phone='9876543216', address='Ward 5, Farm Area', role='citizen'),
            User(name='Ravi Tiwari', email='ravi@village.com',
                 phone='9876543217', address='Ward 2, New Colony', role='citizen'),
            User(name='Geeta Rani', email='geeta@village.com',
                 phone='9876543218', address='Ward 3, Hospital Road', role='citizen'),
        ]
        for citizen in citizens:
            citizen.set_password('citizen123')
            db.session.add(citizen)
        
        db.session.flush()  # Get IDs assigned
        print("✅ Users created (admin + 8 citizens)")
        
        # ─── CREATE COMPLAINTS ───
        complaints = [
            Complaint(user_id=2, title='Broken Water Pipeline', 
                      description='The main water pipeline near Ward 1 has been leaking for 3 days. Water supply is affected for over 50 families.',
                      category='water', priority='urgent', status='in_progress',
                      admin_remarks='Repair team has been dispatched.'),
            Complaint(user_id=3, title='Street Light Not Working',
                      description='Street lights on Temple Street have been off for a week. It is unsafe for women and children at night.',
                      category='electricity', priority='high', status='pending'),
            Complaint(user_id=4, title='Pothole on Main Road',
                      description='A large pothole has formed near the market area causing accidents. Needs urgent repair.',
                      category='road', priority='high', status='resolved',
                      admin_remarks='Road repair completed on 10th Jan 2026.'),
            Complaint(user_id=5, title='Garbage Collection Delayed',
                      description='Garbage has not been collected in Ward 4 for the past 5 days. Causing health concerns.',
                      category='sanitation', priority='medium', status='pending'),
            Complaint(user_id=6, title='Low Water Pressure',
                      description='Water pressure has been very low in Ward 1, River Road area. Daily activities are affected.',
                      category='water', priority='medium', status='in_progress',
                      admin_remarks='Checking the pump station.'),
            Complaint(user_id=7, title='Electricity Outage',
                      description='Frequent power cuts in Farm Area, lasting 4-5 hours daily. Affecting irrigation pumps.',
                      category='electricity', priority='urgent', status='pending'),
            Complaint(user_id=8, title='Drainage Blockage',
                      description='Main drainage near New Colony is blocked causing waterlogging during rains.',
                      category='sanitation', priority='high', status='rejected',
                      admin_remarks='This falls under municipal corporation jurisdiction.'),
            Complaint(user_id=9, title='Damaged Road Near School',
                      description='The road near the village school has deep cracks and needs resurfacing.',
                      category='road', priority='medium', status='resolved',
                      admin_remarks='Resurfacing completed.'),
            Complaint(user_id=2, title='Contaminated Water Supply',
                      description='Water from the hand pump in Ward 1 has turned muddy and smells bad.',
                      category='water', priority='urgent', status='pending'),
            Complaint(user_id=4, title='Overflowing Sewer',
                      description='The sewer near Market Area is overflowing and polluting the street.',
                      category='sanitation', priority='high', status='in_progress',
                      admin_remarks='Cleaning crew assigned.'),
            Complaint(user_id=3, title='No Electricity Meter Reading',
                      description='Electricity meter in Temple Street area shows incorrect readings. Bills are inflated.',
                      category='electricity', priority='medium', status='pending'),
            Complaint(user_id=5, title='Park Maintenance Needed',
                      description='The village park needs new benches and the play area equipment is broken.',
                      category='other', priority='low', status='pending'),
        ]
        for complaint in complaints:
            db.session.add(complaint)
        print("✅ 12 sample complaints created")
        
        # ─── CREATE GOVERNMENT SCHEMES ───
        schemes = [
            Scheme(name='Pradhan Mantri Awas Yojana (PMAY)',
                   description='Housing scheme for economically weaker sections. Provides financial assistance for constructing pucca houses.',
                   eligibility='Annual household income below ₹3 lakh. Must not own a pucca house.',
                   benefits='Subsidy up to ₹2.67 lakh for house construction.',
                   department='Ministry of Housing',
                   last_date=date(2026, 6, 30)),
            Scheme(name='PM Kisan Samman Nidhi',
                   description='Direct income support to farmer families. ₹6,000 per year in three installments.',
                   eligibility='All land-holding farmer families with cultivable land.',
                   benefits='₹6,000 per year directly transferred to bank account.',
                   department='Ministry of Agriculture',
                   last_date=date(2026, 12, 31)),
            Scheme(name='Swachh Bharat Mission - Gramin',
                   description='Clean India Mission for rural areas. Provides support for toilet construction and waste management.',
                   eligibility='Households without access to proper sanitation facilities.',
                   benefits='₹12,000 incentive for toilet construction.',
                   department='Ministry of Jal Shakti',
                   last_date=date(2026, 3, 31)),
            Scheme(name='Jal Jeevan Mission',
                   description='Providing tap water connection to every rural household by ensuring functional tap water connection.',
                   eligibility='All rural households without piped water supply.',
                   benefits='Free tap water connection and regular water supply.',
                   department='Ministry of Jal Shakti',
                   last_date=date(2026, 12, 31)),
            Scheme(name='PM Ujjwala Yojana',
                   description='Providing LPG connections to women of BPL households. Clean cooking fuel initiative.',
                   eligibility='Women belonging to BPL families. Age above 18 years.',
                   benefits='Free LPG connection with first refill and stove.',
                   department='Ministry of Petroleum',
                   last_date=date(2026, 9, 30)),
            Scheme(name='National Rural Health Mission',
                   description='Improving healthcare delivery in rural areas through strengthening of health infrastructure.',
                   eligibility='All rural residents. Priority to pregnant women, children, and elderly.',
                   benefits='Free healthcare services, medicines, and diagnostics.',
                   department='Ministry of Health',
                   last_date=date(2026, 12, 31)),
            Scheme(name='Digital Village Initiative',
                   description='Providing digital connectivity and e-governance services to rural areas.',
                   eligibility='All residents of the village. Special programs for youth.',
                   benefits='Free WiFi, computer training, and digital literacy programs.',
                   department='Ministry of Electronics & IT',
                   last_date=date(2026, 8, 15)),
            Scheme(name='Kisan Credit Card Scheme',
                   description='Providing affordable credit to farmers for their agricultural needs.',
                   eligibility='All farmers including tenant farmers and sharecroppers.',
                   benefits='Credit limit up to ₹3 lakh at 4% interest rate.',
                   department='Ministry of Agriculture',
                   last_date=date(2026, 12, 31)),
        ]
        for scheme in schemes:
            db.session.add(scheme)
        
        db.session.flush()
        print("✅ 8 government schemes created")
        
        # ─── CREATE SCHEME APPLICATIONS ───
        applications = [
            Application(scheme_id=1, user_id=2, status='approved',
                        remarks='Documents verified. Approved for construction.'),
            Application(scheme_id=2, user_id=7, status='approved',
                        remarks='Farmer details confirmed.'),
            Application(scheme_id=1, user_id=5, status='pending'),
            Application(scheme_id=3, user_id=3, status='approved',
                        remarks='Toilet construction verified.'),
            Application(scheme_id=4, user_id=6, status='pending'),
            Application(scheme_id=5, user_id=3, status='rejected',
                        remarks='Already has an existing LPG connection.'),
            Application(scheme_id=2, user_id=4, status='pending'),
            Application(scheme_id=6, user_id=8, status='approved',
                        remarks='Health card issued.'),
            Application(scheme_id=7, user_id=9, status='pending'),
            Application(scheme_id=8, user_id=7, status='approved',
                        remarks='KCC issued with ₹1.5 lakh credit limit.'),
        ]
        for application in applications:
            db.session.add(application)
        print("✅ 10 scheme applications created")
        
        # ─── CREATE RESOURCE DATA ───
        months = ['January', 'February', 'March', 'April', 'May', 'June',
                  'July', 'August', 'September', 'October', 'November', 'December']
        
        # Water usage data (in kiloliters)
        water_usage = [450, 420, 480, 520, 610, 680, 720, 700, 650, 580, 500, 460]
        for i, month in enumerate(months):
            db.session.add(Resource(
                resource_type='water', area='Village Total',
                usage_value=water_usage[i], unit='KL',
                month=month, year=2025
            ))
        
        # Electricity usage data (in MWh)
        electricity_usage = [85, 78, 82, 95, 120, 145, 160, 155, 130, 105, 90, 88]
        for i, month in enumerate(months):
            db.session.add(Resource(
                resource_type='electricity', area='Village Total',
                usage_value=electricity_usage[i], unit='MWh',
                month=month, year=2025
            ))
        
        # Waste collection data (in tonnes)
        waste_data = [12, 11, 13, 14, 15, 16, 17, 16, 15, 14, 13, 12]
        for i, month in enumerate(months):
            db.session.add(Resource(
                resource_type='waste', area='Village Total',
                usage_value=waste_data[i], unit='Tonnes',
                month=month, year=2025
            ))
        
        print("✅ Resource monitoring data created (36 records)")
        
        # ─── CREATE ANNOUNCEMENTS ───
        announcements = [
            Announcement(
                title='Village Health Camp - Free Check-ups',
                content='A free health camp will be organized on 20th February 2026 at the Community Hall. All villagers are invited for free health check-ups, eye testing, and dental care. Specialists from the district hospital will be available.',
                category='event'
            ),
            Announcement(
                title='Water Supply Schedule Update',
                content='Due to maintenance work on the main water tank, water supply will be available from 6 AM to 10 AM and 4 PM to 7 PM from 15th to 20th February 2026. Please store water accordingly.',
                category='notice'
            ),
            Announcement(
                title='New Road Construction - Ward 3',
                content='We are pleased to announce that construction of the new concrete road in Ward 3 (Market Area to School) has been approved. Work will begin on 1st March 2026 and is expected to be completed in 45 days.',
                category='general'
            ),
            Announcement(
                title='Urgent: Boil Water Advisory',
                content='Due to pipeline repair work, residents of Ward 1 and Ward 2 are advised to boil water before drinking until further notice. This is a precautionary measure.',
                category='urgent'
            ),
            Announcement(
                title='Digital Literacy Workshop for Youth',
                content='Free computer training and digital literacy workshop for village youth aged 16-30. Starts 1st March 2026 at the Panchayat Community Center. Limited seats - register at the Gram Panchayat office.',
                category='event'
            ),
        ]
        for announcement in announcements:
            db.session.add(announcement)
        print("✅ 5 announcements created")
        
        # ─── CREATE BUDGET DATA ───
        budgets = [
            Budget(category='Infrastructure', allocated_amount=1500000,
                   spent_amount=980000, financial_year='2025-26',
                   description='Road construction, bridge repair, community buildings'),
            Budget(category='Health', allocated_amount=800000,
                   spent_amount=520000, financial_year='2025-26',
                   description='Health camps, medicine supply, ambulance service'),
            Budget(category='Education', allocated_amount=1200000,
                   spent_amount=750000, financial_year='2025-26',
                   description='School renovation, scholarships, teaching aids'),
            Budget(category='Agriculture', allocated_amount=1000000,
                   spent_amount=620000, financial_year='2025-26',
                   description='Irrigation, seeds, fertilizers, training programs'),
            Budget(category='Sanitation', allocated_amount=600000,
                   spent_amount=480000, financial_year='2025-26',
                   description='Toilet construction, drainage, waste management'),
            Budget(category='Water Supply', allocated_amount=900000,
                   spent_amount=670000, financial_year='2025-26',
                   description='Pipeline maintenance, new connections, water tank'),
            Budget(category='Digital Services', allocated_amount=400000,
                   spent_amount=180000, financial_year='2025-26',
                   description='Internet connectivity, e-governance, computer center'),
        ]
        for budget in budgets:
            db.session.add(budget)
        print("✅ Budget allocation data created")
        
        # ─── CREATE POPULATION DATA ───
        population_records = [
            Population(ward='Ward 1', area_name='Main Road', male_count=320, female_count=295,
                       children_0_14=150, youth_15_29=165, adults_30_59=210, seniors_60_plus=90,
                       households=125, literacy_rate=72.5, survey_year=2026,
                       area_sq_km=2.8, growth_rate=1.6, birth_rate=19.2, death_rate=6.1,
                       infant_mortality_rate=28.0, migration_in=18, migration_out=12,
                       employed_count=210, unemployed_count=35, bpl_households=32, apl_households=93,
                       sc_population=120, st_population=25, obc_population=280, general_population=190,
                       disabled_count=8, voters_count=380, avg_annual_income=92000),
            Population(ward='Ward 2', area_name='Temple Street', male_count=280, female_count=265,
                       children_0_14=130, youth_15_29=145, adults_30_59=185, seniors_60_plus=85,
                       households=110, literacy_rate=68.3, survey_year=2026,
                       area_sq_km=2.1, growth_rate=1.2, birth_rate=17.8, death_rate=6.5,
                       infant_mortality_rate=32.0, migration_in=12, migration_out=15,
                       employed_count=178, unemployed_count=42, bpl_households=38, apl_households=72,
                       sc_population=105, st_population=18, obc_population=250, general_population=172,
                       disabled_count=11, voters_count=330, avg_annual_income=78000),
            Population(ward='Ward 3', area_name='Market Area', male_count=350, female_count=330,
                       children_0_14=160, youth_15_29=180, adults_30_59=230, seniors_60_plus=110,
                       households=140, literacy_rate=75.8, survey_year=2026,
                       area_sq_km=3.5, growth_rate=1.8, birth_rate=20.5, death_rate=5.8,
                       infant_mortality_rate=24.0, migration_in=25, migration_out=10,
                       employed_count=255, unemployed_count=30, bpl_households=28, apl_households=112,
                       sc_population=135, st_population=30, obc_population=310, general_population=205,
                       disabled_count=9, voters_count=440, avg_annual_income=105000),
            Population(ward='Ward 4', area_name='School Lane', male_count=240, female_count=225,
                       children_0_14=115, youth_15_29=120, adults_30_59=155, seniors_60_plus=75,
                       households=95, literacy_rate=80.2, survey_year=2026,
                       area_sq_km=1.9, growth_rate=1.4, birth_rate=16.5, death_rate=5.5,
                       infant_mortality_rate=20.0, migration_in=10, migration_out=8,
                       employed_count=168, unemployed_count=22, bpl_households=18, apl_households=77,
                       sc_population=85, st_population=15, obc_population=210, general_population=155,
                       disabled_count=5, voters_count=295, avg_annual_income=98000),
            Population(ward='Ward 5', area_name='Farm Area', male_count=310, female_count=285,
                       children_0_14=145, youth_15_29=155, adults_30_59=200, seniors_60_plus=95,
                       households=120, literacy_rate=65.0, survey_year=2026,
                       area_sq_km=4.2, growth_rate=1.1, birth_rate=21.0, death_rate=7.2,
                       infant_mortality_rate=35.0, migration_in=8, migration_out=22,
                       employed_count=195, unemployed_count=48, bpl_households=45, apl_households=75,
                       sc_population=115, st_population=35, obc_population=260, general_population=185,
                       disabled_count=12, voters_count=350, avg_annual_income=72000),
        ]
        for pop in population_records:
            db.session.add(pop)
        print("✅ Population data created (5 wards with advanced demographics)")
        
        # ═══════════════════════════════════════════════
        #  ADVANCED MODULE SAMPLE DATA
        # ═══════════════════════════════════════════════
        
        # ─── E-GOVERNANCE: Service Applications ───
        service_apps = [
            ServiceApplication(user_id=2, service_type='ration_card', applicant_name='Rajesh Kumar',
                               document_details='Family of 4, BPL category', status='processing',
                               tracking_id='SV260001', priority='normal'),
            ServiceApplication(user_id=3, service_type='income_cert', applicant_name='Sunita Devi',
                               document_details='Annual income below 2L', status='approved',
                               tracking_id='SV260002', priority='normal'),
            ServiceApplication(user_id=2, service_type='birth_cert', applicant_name='Rajesh Kumar',
                               document_details='Child DOB: 15-Jan-2026', status='submitted',
                               tracking_id='SV260003', priority='urgent'),
        ]
        for sa in service_apps:
            db.session.add(sa)
        print("✅ Service applications created")
        
        # ─── E-GOVERNANCE: Panchayat Meetings ───
        meetings = [
            PanchayatMeeting(title='Monthly Panchayat Meeting - February',
                             meeting_date=date(2026, 2, 15), meeting_time='10:00 AM',
                             venue='Panchayat Hall', attendees_count=42,
                             agenda='1. Road repair budget\n2. Water supply improvement\n3. School maintenance\n4. Street light installation',
                             decisions='1. Approved ₹5L for road repair\n2. New bore well sanctioned for Ward 3\n3. School roof repair to begin next week',
                             status='completed'),
            PanchayatMeeting(title='Special Meeting - Budget Discussion',
                             meeting_date=date(2026, 2, 28), meeting_time='11:00 AM',
                             venue='Community Center', attendees_count=35,
                             agenda='1. Annual budget 2026-27\n2. New scheme implementation\n3. Waste management system',
                             decisions='1. Budget of ₹25L approved\n2. Smart agriculture scheme launched',
                             status='completed'),
            PanchayatMeeting(title='Monthly Panchayat Meeting - March',
                             meeting_date=date(2026, 3, 15), meeting_time='10:00 AM',
                             venue='Panchayat Hall',
                             agenda='1. Progress review\n2. Healthcare camp planning\n3. Employment fair\n4. Solar panel installation',
                             status='scheduled'),
        ]
        for m in meetings:
            db.session.add(m)
        print("✅ Panchayat meetings created")
        
        # ─── E-GOVERNANCE: E-Voting Polls ───
        polls = [
            EVote(title='Should we install solar panels on all public buildings?',
                  description='Proposal to use solar energy for panchayat office, school, and health center.',
                  option_a='Yes, Install Solar', option_b='No, Use Grid Power', option_c='Partial Installation',
                  votes_a=85, votes_b=22, votes_c=38,
                  start_date=date(2026, 3, 1), end_date=date(2026, 3, 31), is_active=True),
            EVote(title='New playground location selection',
                  description='Select the preferred location for the new children\'s playground.',
                  option_a='Near School (Ward 4)', option_b='Community Center (Ward 2)', option_c=None,
                  votes_a=67, votes_b=54,
                  start_date=date(2026, 3, 5), end_date=date(2026, 3, 20), is_active=True),
        ]
        for p in polls:
            db.session.add(p)
        print("✅ E-Voting polls created")
        
        # ─── AGRICULTURE: Crop Recommendations ───
        crops = [
            CropRecommendation(crop_name='Paddy (Rice)', crop_name_tamil='நெல்', season='kharif',
                               soil_type='clay', water_requirement='high', expected_yield='4-5 tonnes/hectare',
                               duration_days=120, suitability_score=92,
                               best_practices='Transplanting method recommended. Maintain 2-5cm water level.',
                               fertilizer_info='NPK 120:60:60 kg/hectare'),
            CropRecommendation(crop_name='Groundnut', crop_name_tamil='நிலக்கடலை', season='rabi',
                               soil_type='sandy', water_requirement='medium', expected_yield='2-3 tonnes/hectare',
                               duration_days=110, suitability_score=88,
                               best_practices='Seed treatment with Thiram. Ridge and furrow sowing.',
                               fertilizer_info='NPK 25:50:75 kg/hectare'),
            CropRecommendation(crop_name='Sugarcane', crop_name_tamil='கரும்பு', season='kharif',
                               soil_type='loamy', water_requirement='high', expected_yield='80-100 tonnes/hectare',
                               duration_days=360, suitability_score=85,
                               best_practices='Plant sets with 3 buds. Earthing up at 45 days.',
                               fertilizer_info='NPK 275:62:112 kg/hectare'),
            CropRecommendation(crop_name='Tomato', crop_name_tamil='தக்காளி', season='rabi',
                               soil_type='loamy', water_requirement='medium', expected_yield='25-30 tonnes/hectare',
                               duration_days=90, suitability_score=82,
                               best_practices='Staking recommended. Mulching for moisture retention.',
                               fertilizer_info='NPK 120:60:60 + organic manure'),
            CropRecommendation(crop_name='Cotton', crop_name_tamil='பருத்தி', season='kharif',
                               soil_type='black', water_requirement='low', expected_yield='1.5-2 tonnes/hectare',
                               duration_days=150, suitability_score=78,
                               best_practices='Bt Cotton varieties. IPM for pest control.',
                               fertilizer_info='NPK 80:40:40 kg/hectare'),
            CropRecommendation(crop_name='Banana', crop_name_tamil='வாழை', season='zaid',
                               soil_type='loamy', water_requirement='high', expected_yield='40-50 tonnes/hectare',
                               duration_days=300, suitability_score=90,
                               best_practices='Grand Naine variety. Drip irrigation recommended.',
                               fertilizer_info='NPK 200:60:300 per plant'),
            CropRecommendation(crop_name='Maize (Corn)', crop_name_tamil='சோளம்', season='kharif',
                               soil_type='red', water_requirement='medium', expected_yield='6-8 tonnes/hectare',
                               duration_days=100, suitability_score=84,
                               best_practices='Hybrid seeds. Spacing 60x25cm.', fertilizer_info='NPK 120:60:40 kg/hectare'),
            CropRecommendation(crop_name='Turmeric', crop_name_tamil='மஞ்சள்', season='kharif',
                               soil_type='red', water_requirement='medium', expected_yield='5-6 tonnes/hectare',
                               duration_days=270, suitability_score=76,
                               best_practices='Seed rhizome treatment. Mulching essential.',
                               fertilizer_info='NPK 60:50:120 + FYM 25 tonnes'),
        ]
        for c in crops:
            db.session.add(c)
        print("✅ Crop recommendations created")
        
        # ─── AGRICULTURE: Market Prices ───
        prices = [
            MarketPrice(commodity='Paddy (Raw)', market_name='Thanjavur Mandi', price_per_quintal=2180,
                        min_price=2100, max_price=2250, price_change=3.2, recorded_date=date(2026, 3, 5)),
            MarketPrice(commodity='Groundnut', market_name='Villupuram Market', price_per_quintal=5800,
                        min_price=5600, max_price=6100, price_change=-1.5, recorded_date=date(2026, 3, 5)),
            MarketPrice(commodity='Sugarcane', market_name='Local Mill', price_per_quintal=315,
                        min_price=300, max_price=330, price_change=2.0, recorded_date=date(2026, 3, 5)),
            MarketPrice(commodity='Tomato', market_name='Koyambedu Market', price_per_quintal=3200,
                        min_price=2800, max_price=3800, price_change=12.5, recorded_date=date(2026, 3, 5)),
            MarketPrice(commodity='Cotton', market_name='Coimbatore Market', price_per_quintal=6500,
                        min_price=6200, max_price=6800, price_change=-2.8, recorded_date=date(2026, 3, 5)),
            MarketPrice(commodity='Banana', market_name='Trichy Market', price_per_quintal=1800,
                        min_price=1600, max_price=2000, price_change=5.0, recorded_date=date(2026, 3, 5)),
            MarketPrice(commodity='Turmeric', market_name='Erode Market', price_per_quintal=12500,
                        min_price=11800, max_price=13200, price_change=8.2, recorded_date=date(2026, 3, 5)),
            MarketPrice(commodity='Onion', market_name='Nashik Market', price_per_quintal=2400,
                        min_price=2200, max_price=2700, price_change=-4.5, recorded_date=date(2026, 3, 5)),
        ]
        for p in prices:
            db.session.add(p)
        print("✅ Market prices created")
        
        # ─── AGRICULTURE: Soil Sensors ───
        sensors = [
            SoilSensorData(sensor_id='SOIL-001', location='Ward 1 - North Field', moisture_level=42.5,
                           temperature=28.3, ph_level=6.8, nitrogen=45, phosphorus=22, potassium=180),
            SoilSensorData(sensor_id='SOIL-002', location='Ward 2 - Paddy Field', moisture_level=68.2,
                           temperature=27.1, ph_level=6.2, nitrogen=38, phosphorus=18, potassium=155),
            SoilSensorData(sensor_id='SOIL-003', location='Ward 3 - Garden Area', moisture_level=35.8,
                           temperature=30.5, ph_level=7.1, nitrogen=52, phosphorus=28, potassium=200),
            SoilSensorData(sensor_id='SOIL-004', location='Ward 5 - Sugarcane', moisture_level=55.0,
                           temperature=29.0, ph_level=6.5, nitrogen=40, phosphorus=20, potassium=170),
            SoilSensorData(sensor_id='SOIL-005', location='Ward 4 - Vegetable Plot', moisture_level=48.3,
                           temperature=26.8, ph_level=6.9, nitrogen=55, phosphorus=30, potassium=190),
        ]
        for s in sensors:
            db.session.add(s)
        print("✅ Soil sensor data created")
        
        # ─── HEALTHCARE: Doctors ───
        doctors = [
            Doctor(name='Anand Krishnan', specialization='General Medicine', qualification='MBBS, MD',
                   phone='9876543210', available_days='Mon, Wed, Fri', consultation_fee=200,
                   hospital='Village Health Center'),
            Doctor(name='Priya Lakshmi', specialization='Pediatrics', qualification='MBBS, DCH',
                   phone='9876543211', available_days='Tue, Thu, Sat', consultation_fee=250,
                   hospital='Village Health Center'),
            Doctor(name='Suresh Babu', specialization='Orthopedics', qualification='MBBS, MS Ortho',
                   phone='9876543212', available_days='Mon, Thu', consultation_fee=350,
                   hospital='District Hospital'),
            Doctor(name='Meena Sundari', specialization='Gynecology', qualification='MBBS, DGO',
                   phone='9876543213', available_days='Wed, Fri, Sat', consultation_fee=300,
                   hospital='Village Health Center'),
        ]
        for d in doctors:
            db.session.add(d)
        print("✅ Doctors created")
        
        # ─── HEALTHCARE: Vaccination Alerts ───
        vacc_alerts = [
            VaccinationAlert(vaccine_name='COVID-19 Booster', target_group='adults',
                             camp_date=date(2026, 3, 15), venue='Village Health Center',
                             time_slot='9:00 AM - 1:00 PM', available_doses=200, registered_count=85),
            VaccinationAlert(vaccine_name='Polio (OPV)', target_group='children',
                             camp_date=date(2026, 3, 20), venue='Primary School',
                             time_slot='10:00 AM - 3:00 PM', available_doses=150, registered_count=42),
            VaccinationAlert(vaccine_name='Tetanus Toxoid', target_group='pregnant_women',
                             camp_date=date(2026, 3, 25), venue='Anganwadi Center',
                             time_slot='9:00 AM - 12:00 PM', available_doses=50, registered_count=18),
        ]
        for v in vacc_alerts:
            db.session.add(v)
        print("✅ Vaccination alerts created")
        
        # ─── HEALTHCARE: Health Records ───
        records = [
            HealthRecord(user_id=2, record_type='checkup', title='Annual Health Checkup',
                         doctor_name='Anand Krishnan', diagnosis='Good health. Vitamin D deficiency.',
                         prescription='Vitamin D3 60K weekly x 8 weeks', record_date=date(2026, 2, 10),
                         next_visit=date(2026, 4, 10)),
            HealthRecord(user_id=2, record_type='vaccination', title='COVID-19 Booster Dose',
                         doctor_name='Priya Lakshmi', diagnosis='Vaccination completed',
                         record_date=date(2026, 1, 15)),
            HealthRecord(user_id=3, record_type='prescription', title='Fever Treatment',
                         doctor_name='Anand Krishnan', diagnosis='Viral fever',
                         prescription='Paracetamol 650mg TDS x 3 days\nORS solution',
                         record_date=date(2026, 2, 20), next_visit=date(2026, 2, 25)),
        ]
        for r in records:
            db.session.add(r)
        print("✅ Health records created")
        
        # ─── EDUCATION: Study Materials ───
        materials = [
            StudyMaterial(title='Mathematics - Algebra Basics', subject='mathematics', grade='10',
                          material_type='video', description='Complete algebra fundamentals including equations and inequalities.',
                          instructor='Mr. Raman', duration='45 min', views_count=320),
            StudyMaterial(title='Science - Photosynthesis', subject='science', grade='8',
                          material_type='pdf', description='Detailed notes on photosynthesis process with diagrams.',
                          instructor='Mrs. Lakshmi', views_count=245),
            StudyMaterial(title='English Grammar - Tenses', subject='english', grade='7',
                          material_type='notes', description='All tenses explained with examples and practice exercises.',
                          instructor='Mr. Joseph', views_count=180),
            StudyMaterial(title='Tamil Literature - Thirukkural', subject='tamil', grade='11',
                          material_type='video', description='Analysis of selected Thirukkural couplets with modern interpretation.',
                          instructor='Dr. Meena', duration='60 min', views_count=410),
            StudyMaterial(title='Social Science - Indian Constitution', subject='social', grade='9',
                          material_type='pdf', description='Fundamental rights and duties explained for exam preparation.',
                          instructor='Mr. Prakash', views_count=290),
            StudyMaterial(title='Computer Science - Python Basics', subject='computer', grade='12',
                          material_type='video', description='Introduction to Python programming with hands-on examples.',
                          instructor='Ms. Divya', duration='90 min', views_count=520),
        ]
        for m in materials:
            db.session.add(m)
        print("✅ Study materials created")
        
        # ─── EDUCATION: Skill Courses ───
        courses = [
            SkillCourse(title='Basic Computer Skills', category='computer', instructor='Ms. Divya',
                        duration='3 months', start_date=date(2026, 4, 1), max_seats=30, enrolled_count=22,
                        venue='Community Center', description='MS Office, Internet, Email basics', is_free=True),
            SkillCourse(title='Advanced Tailoring & Fashion', category='tailoring', instructor='Mrs. Sarala',
                        duration='6 months', start_date=date(2026, 4, 15), max_seats=20, enrolled_count=15,
                        venue='SHG Center', description='Blouse cutting, saree fall, dress design', is_free=True),
            SkillCourse(title='Organic Farming Techniques', category='agriculture', instructor='Mr. Krishnan',
                        duration='2 months', start_date=date(2026, 3, 20), max_seats=40, enrolled_count=28,
                        venue='Farm Training Center', description='Composting, bio-pest control, natural farming', is_free=True),
            SkillCourse(title='Electrical Wiring & Repair', category='electrician', instructor='Mr. Mohan',
                        duration='4 months', start_date=date(2026, 5, 1), max_seats=15, enrolled_count=8,
                        venue='ITI Center', description='House wiring, motor repair, safety protocols', is_free=False, fee=500),
        ]
        for c in courses:
            db.session.add(c)
        print("✅ Skill courses created")
        
        # ─── WATER & ELECTRICITY: Water Tanks ───
        tanks = [
            WaterLevel(tank_name='Main Overhead Tank', capacity_liters=50000, current_level=72.5,
                       flow_rate=12.5, status='normal', last_refill=datetime(2026, 3, 4, 6, 0)),
            WaterLevel(tank_name='Ward 2 Ground Tank', capacity_liters=30000, current_level=45.0,
                       flow_rate=8.2, status='normal'),
            WaterLevel(tank_name='Ward 3 Reservoir', capacity_liters=75000, current_level=28.5,
                       flow_rate=5.0, status='low', last_refill=datetime(2026, 3, 1, 14, 0)),
            WaterLevel(tank_name='School Tank', capacity_liters=10000, current_level=85.0,
                       flow_rate=3.5, status='normal', last_refill=datetime(2026, 3, 5, 5, 30)),
            WaterLevel(tank_name='Ward 5 Tank', capacity_liters=20000, current_level=15.0,
                       flow_rate=2.0, status='critical'),
        ]
        for t in tanks:
            db.session.add(t)
        print("✅ Water tank data created")
        
        # ─── WATER & ELECTRICITY: Electricity Usage ───
        elec_records = [
            ElectricityUsage(meter_id='EM-1001', ward='Ward 1', consumer_name='Rajesh Kumar',
                             units_consumed=245, bill_amount=1470, billing_month='February', billing_year=2026,
                             payment_status='paid', due_date=date(2026, 3, 15)),
            ElectricityUsage(meter_id='EM-1002', ward='Ward 2', consumer_name='Sunita Devi',
                             units_consumed=180, bill_amount=1080, billing_month='February', billing_year=2026,
                             payment_status='unpaid', due_date=date(2026, 3, 15)),
            ElectricityUsage(meter_id='EM-1003', ward='Ward 3', consumer_name='Panchayat Office',
                             units_consumed=520, bill_amount=3640, billing_month='February', billing_year=2026,
                             payment_status='paid', due_date=date(2026, 3, 15)),
            ElectricityUsage(meter_id='EM-1004', ward='Ward 1', consumer_name='Village School',
                             units_consumed=380, bill_amount=2280, billing_month='February', billing_year=2026,
                             payment_status='overdue', due_date=date(2026, 2, 28)),
        ]
        for e in elec_records:
            db.session.add(e)
        print("✅ Electricity usage data created")
        
        # ─── WATER & ELECTRICITY: Power Cut Notices ───
        pc_notices = [
            PowerCutNotice(title='Scheduled Maintenance - Transformer',
                           affected_areas='Ward 1, Ward 2', reason='Transformer oil replacement',
                           start_time=datetime(2026, 3, 8, 9, 0), end_time=datetime(2026, 3, 8, 14, 0),
                           notice_type='scheduled'),
            PowerCutNotice(title='Feeder Line Repair',
                           affected_areas='Ward 3, Ward 5', reason='Storm damage repair',
                           start_time=datetime(2026, 3, 10, 10, 0), end_time=datetime(2026, 3, 10, 16, 0),
                           notice_type='emergency'),
        ]
        for pc in pc_notices:
            db.session.add(pc)
        print("✅ Power cut notices created")
        
        # ─── EMPLOYMENT: Job Vacancies ───
        jobs = [
            JobVacancy(title='Data Entry Operator', company='Village Panchayat Office', location='Ward 1',
                       job_type='full_time', salary_range='₹12,000 - ₹15,000/month',
                       description='Data entry for village records digitization project.',
                       requirements='12th pass, basic computer skills, typing speed 30 WPM',
                       contact_info='9876543200', vacancies=2, last_date=date(2026, 3, 30)),
            JobVacancy(title='Agriculture Field Assistant', company='Krishi Vigyan Kendra', location='Block HQ',
                       job_type='contract', salary_range='₹18,000/month',
                       description='Assist farmers with soil testing and crop advisory.',
                       requirements='B.Sc Agriculture, 2 years experience', vacancies=1, last_date=date(2026, 4, 15)),
            JobVacancy(title='ASHA Worker', company='Health Department', location='Village',
                       job_type='part_time', salary_range='₹8,000 - ₹10,000/month',
                       description='Community health worker for maternal and child health.',
                       requirements='10th pass, local resident preferred', vacancies=3, last_date=date(2026, 3, 25)),
            JobVacancy(title='Mason / Construction Worker', company='Rural Development Dept', location='Ward 3',
                       job_type='daily_wage', salary_range='₹600-800/day',
                       description='Road construction and building repair work under MGNREGA.',
                       requirements='Physical fitness, construction experience preferred', vacancies=10),
            JobVacancy(title='Teacher - Tamil Medium', company='Village Primary School', location='Ward 4',
                       job_type='full_time', salary_range='₹20,000 - ₹25,000/month',
                       description='Teaching classes 1-5 in Tamil medium.',
                       requirements='B.Ed, TET qualified', vacancies=1, last_date=date(2026, 4, 1)),
        ]
        for j in jobs:
            db.session.add(j)
        print("✅ Job vacancies created")
        
        # ─── EMPLOYMENT: Self-Help Groups ───
        shgs = [
            SelfHelpGroup(name='Lakshmi Women SHG', group_type='women', leader_name='Lakshmi Ammal',
                          members_count=12, monthly_saving=500, total_savings=72000, loan_amount=50000,
                          activity='Tailoring & saree production', ward='Ward 1', formed_date=date(2022, 6, 1)),
            SelfHelpGroup(name='Youth Innovators', group_type='youth', leader_name='Karthik R',
                          members_count=8, monthly_saving=300, total_savings=28800, loan_amount=20000,
                          activity='Mobile phone repair, digital services', ward='Ward 2', formed_date=date(2023, 1, 15)),
            SelfHelpGroup(name='Kisan Farmers Group', group_type='farmers', leader_name='Murugan K',
                          members_count=15, monthly_saving=1000, total_savings=180000, loan_amount=100000,
                          activity='Organic farming, seed production', ward='Ward 5', formed_date=date(2021, 3, 10)),
            SelfHelpGroup(name='Artisan Collective', group_type='artisans', leader_name='Selvi M',
                          members_count=10, monthly_saving=400, total_savings=48000, loan_amount=30000,
                          activity='Handicrafts, pottery, basket weaving', ward='Ward 3', formed_date=date(2022, 9, 1)),
        ]
        for s in shgs:
            db.session.add(s)
        print("✅ Self-Help Groups created")
        
        # ─── EMPLOYMENT: Village Products ───
        products = [
            VillageProduct(name='Handloom Saree', category='textile', seller_name='Lakshmi SHG',
                           price=1200, unit='per piece', description='Traditional handloom cotton saree',
                           contact='9876543220', ward='Ward 1'),
            VillageProduct(name='Organic Honey', category='food', seller_name='Kisan Farmers',
                           price=450, unit='per 500g', description='Pure forest honey, unprocessed',
                           contact='9876543221', ward='Ward 5'),
            VillageProduct(name='Clay Pottery Set', category='handicraft', seller_name='Artisan Collective',
                           price=350, unit='per set', description='Traditional clay pots and decorative items',
                           contact='9876543222', ward='Ward 3'),
            VillageProduct(name='Organic Turmeric Powder', category='agriculture', seller_name='Murugan K',
                           price=200, unit='per 250g', description='Home-grown, sun-dried turmeric',
                           contact='9876543223', ward='Ward 5'),
            VillageProduct(name='Palm Jaggery', category='food', seller_name='Selvi M',
                           price=180, unit='per 500g', description='Natural palm jaggery, no chemicals',
                           contact='9876543224', ward='Ward 3'),
            VillageProduct(name='Bamboo Basket', category='handicraft', seller_name='Artisan Collective',
                           price=250, unit='per piece', description='Handwoven bamboo storage basket',
                           contact='9876543222', ward='Ward 3'),
        ]
        for p in products:
            db.session.add(p)
        print("✅ Village products created")
        
        # ─── WASTE MANAGEMENT: Schedules ───
        schedules = [
            GarbageSchedule(ward='Ward 1', area='Main Road Area', collection_day='Monday',
                            collection_time='7:00 - 9:00 AM', waste_type='wet',
                            collector_name='Raju', vehicle_number='TN-48-AB-1234'),
            GarbageSchedule(ward='Ward 1', area='Main Road Area', collection_day='Thursday',
                            collection_time='7:00 - 9:00 AM', waste_type='dry',
                            collector_name='Raju', vehicle_number='TN-48-AB-1234'),
            GarbageSchedule(ward='Ward 2', area='Temple Street', collection_day='Tuesday',
                            collection_time='8:00 - 10:00 AM', waste_type='wet',
                            collector_name='Kumar', vehicle_number='TN-48-CD-5678'),
            GarbageSchedule(ward='Ward 2', area='Temple Street', collection_day='Friday',
                            collection_time='8:00 - 10:00 AM', waste_type='dry',
                            collector_name='Kumar', vehicle_number='TN-48-CD-5678'),
            GarbageSchedule(ward='Ward 3', area='Market Area', collection_day='Daily',
                            collection_time='6:00 - 8:00 AM', waste_type='mixed',
                            collector_name='Muthu', vehicle_number='TN-48-EF-9012'),
            GarbageSchedule(ward='Ward 4', area='School Lane', collection_day='Wednesday',
                            collection_time='7:30 - 9:30 AM', waste_type='wet',
                            collector_name='Raju', vehicle_number='TN-48-AB-1234'),
            GarbageSchedule(ward='Ward 5', area='Farm Area', collection_day='Saturday',
                            collection_time='9:00 - 11:00 AM', waste_type='mixed',
                            collector_name='Kumar', vehicle_number='TN-48-CD-5678'),
        ]
        for s in schedules:
            db.session.add(s)
        print("✅ Garbage schedules created")
        
        # ─── SECURITY: CCTV Cameras ───
        cameras = [
            CCTVCamera(camera_id='CAM-001', location='Main Gate', camera_type='dome',
                       status='online', resolution='1080p', ward='Ward 1', installed_date=date(2025, 6, 1)),
            CCTVCamera(camera_id='CAM-002', location='Panchayat Office', camera_type='bullet',
                       status='online', resolution='4K', ward='Ward 1', installed_date=date(2025, 6, 1)),
            CCTVCamera(camera_id='CAM-003', location='Temple Junction', camera_type='ptz',
                       status='online', resolution='1080p', ward='Ward 2', installed_date=date(2025, 8, 15)),
            CCTVCamera(camera_id='CAM-004', location='Market Entrance', camera_type='dome',
                       status='online', resolution='1080p', ward='Ward 3', installed_date=date(2025, 8, 15)),
            CCTVCamera(camera_id='CAM-005', location='School Gate', camera_type='bullet',
                       status='offline', resolution='720p', ward='Ward 4', installed_date=date(2025, 10, 1)),
            CCTVCamera(camera_id='CAM-006', location='Bus Stop', camera_type='dome',
                       status='online', resolution='1080p', ward='Ward 2', installed_date=date(2025, 10, 1)),
            CCTVCamera(camera_id='CAM-007', location='Health Center', camera_type='bullet',
                       status='maintenance', resolution='1080p', ward='Ward 1', installed_date=date(2025, 12, 1)),
            CCTVCamera(camera_id='CAM-008', location='Street Corner - Ward 5', camera_type='dome',
                       status='online', resolution='720p', ward='Ward 5', installed_date=date(2026, 1, 15)),
        ]
        for c in cameras:
            db.session.add(c)
        print("✅ CCTV cameras created")
        
        # ─── SECURITY: Emergency Alerts ───
        alerts = [
            EmergencyAlert(alert_type='fire', title='Minor fire at hay storage',
                           description='Small fire reported near Ward 5 hay storage area.',
                           location='Ward 5 - Farm Area', severity='medium',
                           reported_by=2, status='resolved', response_team='Village Fire Squad',
                           created_at=datetime(2026, 2, 20, 14, 30),
                           resolved_at=datetime(2026, 2, 20, 16, 0)),
            EmergencyAlert(alert_type='accident', title='Road accident near bus stop',
                           description='Two-wheeler accident, one person injured.',
                           location='Ward 2 - Bus Stop', severity='high',
                           reported_by=3, status='resolved', response_team='108 Ambulance',
                           created_at=datetime(2026, 2, 28, 10, 15),
                           resolved_at=datetime(2026, 2, 28, 11, 0)),
            EmergencyAlert(alert_type='medical', title='Elderly person collapsed',
                           description='Senior citizen needs immediate medical attention.',
                           location='Ward 4 - School Lane', severity='high',
                           reported_by=2, status='responding', response_team='Village Health Center',
                           created_at=datetime(2026, 3, 5, 9, 0)),
        ]
        for a in alerts:
            db.session.add(a)
        print("✅ Emergency alerts created")
        
        # Commit all data
        db.session.commit()
        print("\n" + "="*50)
        print("🎉 DATABASE INITIALIZED SUCCESSFULLY!")
        print("="*50)
        print(f"\n📊 Advanced Modules Loaded:")
        print("─" * 35)
        print("   ✅ E-Governance (3 apps, 3 meetings, 2 polls)")
        print("   ✅ Agriculture (8 crops, 8 prices, 5 sensors)")
        print("   ✅ Healthcare (4 doctors, 3 vaccines, 3 records)")
        print("   ✅ Education (6 materials, 4 courses)")
        print("   ✅ Water & Electricity (5 tanks, 4 meters, 2 notices)")
        print("   ✅ Employment (5 jobs, 4 SHGs, 6 products)")
        print("   ✅ Waste Management (7 schedules)")
        print("   ✅ Security (8 cameras, 3 alerts)")
        print("\n📋 Login Credentials:")
        print("─" * 35)
        print("👨‍💼 Admin:   admin@village.com / admin123")
        print("👤 Citizen:  rajesh@village.com / citizen123")
        print("👤 Citizen:  sunita@village.com / citizen123")
        print("─" * 35)


if __name__ == '__main__':
    init_database()
