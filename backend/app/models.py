from . import db
from datetime import datetime
# --- Add this new User class for admins ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(80), default='admin') 

class Tourist(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    digital_id = db.Column(db.String(100), unique=True, nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(50), nullable=False)
    nationality = db.Column(db.String(100), nullable=False)
    mobile = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    address = db.Column(db.Text, nullable=True)
    purpose_of_visit = db.Column(db.String(150), nullable=True)
    duration_of_stay = db.Column(db.Integer, nullable=True)
    arrival_date = db.Column(db.Date, nullable=True)
    departure_date = db.Column(db.Date, nullable=True)
    registration_date = db.Column(db.DateTime, default=datetime.utcnow)
    devices = db.relationship('Device', backref='tourist', lazy=True)

class Device(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.String(100), unique=True, nullable=False)
    device_type = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), default='Offline')
    battery_level = db.Column(db.Integer, default=100)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    tourist_id = db.Column(db.Integer, db.ForeignKey('tourist.id'), nullable=True)
    location_lat = db.Column(db.Float, nullable=True)
    location_lng = db.Column(db.Float, nullable=True)

class Alert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tourist_name = db.Column(db.String(150), nullable=False)
    alert_type = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default='Active')
    severity = db.Column(db.String(50), nullable=False)