from flask import Blueprint, jsonify, request
from .models import db, Tourist, Device, Alert, User
from datetime import datetime
import random
from . import bcrypt
from flask_jwt_extended import create_access_token, jwt_required
from sqlalchemy import func

main = Blueprint('main', __name__)

# =====================================================================
# --- 1. Authentication Route (For Admin Login) ---
# =====================================================================

@main.route('/api/login', methods=['POST'])
def login():
    """Handles admin login for login.html and returns a JWT token."""
    data = request.json
    email = data.get('email')
    password = data.get('password')
    user = User.query.filter_by(email=email).first()

    if user and bcrypt.check_password_hash(user.password_hash, password):
        access_token = create_access_token(identity=user.id)
        return jsonify(access_token=access_token)
    
    return jsonify({"msg": "Bad username or password"}), 401

# =====================================================================
# --- 2. Public Routes (No Login Required) ---
# =====================================================================

@main.route('/api/tourists/register', methods=['POST'])
def register_tourist():
    """Handles new tourist registrations from touristregister.html."""
    data = request.json
    # NOTE: This is a placeholder. You should expand this to save all fields
    # from the form to the Tourist model in your database.
    print("Received registration data:", data)
    return jsonify({
        "message": "Tourist registered successfully!",
        "digital_id": f"TID-{datetime.now().year}-{random.randint(100000, 999999)}",
        "full_name": data.get('fullName', 'New Tourist')
    }), 201

# In backend/app/routes.py

@main.route('/api/chatbot', methods=['POST'])
def chatbot_response():
    """Generates a simple response for the chatbot."""
    message = request.json.get('message', '').lower()
    
    # --- UPDATED TOURIST PLACES LOGIC ---
    tourist_places = ['shillong', 'cherrapunji', 'mawlynnong', 'dawki', 'jowai', 'tura', 'kaziranga', 'guwahati', 'kohima', 'imphal', 'manali', 'ooty', 'shimla', 'jammu', 'kashmir', 'darjeeling']
    
    # Check if the user is asking about any of the known tourist places
    if any(place in message for place in tourist_places):
        response_text = "That's a wonderful destination! It is generally considered safe, but always be aware of your surroundings. Would you like to know about nearby hospitals or police stations?"
    elif 'attraction' in message or 'places' in message or 'visit' in message:
         response_text = f"I can provide safety information for many places, including: {', '.join(tourist_places[:4])}, and more. Which one are you interested in?"
    elif 'emergency' in message or 'help' in message:
        response_text = "An emergency has been detected. Authorities are being alerted to your location immediately."
    elif 'hospital' in message or 'medical' in message:
        response_text = "The nearest hospital is City General, located 5km from your current position. I can provide directions if needed."
    elif 'safety' in message or 'score' in message:
        response_text = "Your current safety score is 92/100, which is excellent. Keep following the recommended safety guidelines."
    else:
        response_text = "I can only help with safety-related questions about tourist destinations. Please ask me about a specific place, or about hospitals, police, or say 'emergency'."
    
    return jsonify({'response': response_text})

@main.route('/api/device/update_location', methods=['POST'])
def update_device_location():
    """Receives live location updates from mobiletourist.html."""
    data = request.json
    # Add logic here to find the device and update its lat/lng in the database
    print(f"Received location for device {data.get('deviceId')}: {data.get('lat')}, {data.get('lng')}")
    return jsonify({'message': 'Location updated successfully.'}), 200

# =====================================================================
# --- 3. Protected Admin Routes (Login Token Required) ---
# =====================================================================

@main.route('/api/dashboard/stats', methods=['GET'])
@jwt_required()
def get_dashboard_stats():
    """Provides live statistics for the main admin dashboard (tourismdepart.html)."""
    stats = {
        'totalTourists': Tourist.query.count(),
        'safeTourists': Tourist.query.count() - Alert.query.filter_by(status='Active').count(),
        'activeAlerts': Alert.query.filter_by(status='Active').count(),
        'riskZones': 15 
    }
    return jsonify(stats)

@main.route('/api/tourists/locations', methods=['GET'])
@jwt_required()
def get_tourist_locations():
    """Provides live tourist locations for the map on tourismdepart.html."""
    # In a real app, you would join Tourist and Device tables here.
    return jsonify([
        {'name': 'Live Tourist 1', 'lat': 25.57, 'lng': 91.88, 'status': 'safe'},
        {'name': 'Live Tourist 2', 'lat': 25.58, 'lng': 91.90, 'status': 'warning'}
    ])

@main.route('/api/devices', methods=['GET'])
@jwt_required()
def get_devices():
    """Fetches a list of all IoT devices for devicemanage.html and iot-integration.html."""
    devices_query = db.session.query(Device, Tourist.full_name).outerjoin(Tourist, Device.tourist_id == Tourist.id).all()
    devices_list = []
    for device, tourist_name in devices_query:
        devices_list.append({
            'id': device.device_id,
            'type': device.device_type,
            'tourist': tourist_name if tourist_name else 'Unassigned',
            'status': device.status,
            'battery': device.battery_level,
            'lastUpdate': device.last_seen.strftime("%Y-%m-%d %H:%M:%S")
        })
    return jsonify(devices_list)

@main.route('/api/alerts', methods=['GET'])
@jwt_required()
def get_alerts():
    """Fetches a list of all emergency alerts for emergencyreport.html."""
    alerts = Alert.query.order_by(Alert.timestamp.desc()).all()
    alerts_list = [{
        'id': f"EMG{alert.id:03d}",
        'touristName': alert.tourist_name,
        'type': alert.alert_type,
        'severity': alert.severity,
        'status': alert.status,
        'location': alert.location,
        'description': f"Alert at {alert.location}",
        'timestamp': alert.timestamp.strftime("%Y-%m-%d %H:%M:%S")
    } for alert in alerts]
    return jsonify(alerts_list)

@main.route('/api/analytics', methods=['GET'])
@jwt_required()
def get_analytics():
    """Calculates and returns analytics data for realanalytics.html."""
    total_tourists = Tourist.query.count()
    active_alerts = Alert.query.filter_by(status='Active').count()
    location_data = [
        {'location': 'Kaziranga', 'tourists': random.randint(100, 300), 'alerts': random.randint(0, 5), 'safetyScore': random.randint(80, 95), 'status': 'safe'},
        {'location': 'Shillong', 'tourists': random.randint(150, 400), 'alerts': random.randint(0, 5), 'safetyScore': random.randint(85, 98), 'status': 'safe'}
    ]
    safety_trends = {
        'labels': ['-5h', '-4h', '-3h', '-2h', '-1h', 'Now'],
        'safetyScores': [random.randint(88, 95) for _ in range(6)],
        'activeTourists': [random.randint(800, 1200) for _ in range(6)]
    }
    return jsonify({
        'liveMetrics': { 'totalTourists': total_tourists, 'activeTourists': total_tourists - active_alerts, 'emergencyAlerts': active_alerts, 'safetyScore': 92.3, 'responseTime': 4.2, 'systemUptime': 99.7 },
        'locationData': location_data,
        'safetyTrends': safety_trends
    })

@main.route('/api/anomalies', methods=['GET'])
@jwt_required()
def get_anomalies():
    """Returns a list of simulated AI-detected anomalies for aibasesanomally.html."""
    return jsonify([
        {'id': 'ANM001', 'touristName': 'John Smith', 'anomalyType': 'Location Drop-off', 'riskLevel': 'High', 'status': 'Under Investigation', 'description': 'Sudden loss of GPS signal.'},
        {'id': 'ANM002', 'touristName': 'Maria Garcia', 'anomalyType': 'Prolonged Inactivity', 'riskLevel': 'Medium', 'status': 'Monitoring', 'description': 'No movement for 3.5 hours.'}
    ])

@main.route('/api/geofences', methods=['GET'])
@jwt_required()
def get_geofences():
    """Returns a list of geo-fenced safety zones for geofencing.html."""
    return jsonify([
        {'id': 'SZ001', 'name': 'Kaziranga Core Area', 'type': 'Restricted', 'isActive': True, 'createdBy': 'Forest Dept', 'description': 'Protected wildlife sanctuary.'},
        {'id': 'SZ002', 'name': 'Cherrapunji Viewpoint', 'type': 'Caution', 'isActive': True, 'createdBy': 'Tourism Dept', 'description': 'High altitude viewpoint with steep cliffs.'},
    ])
# Add these two new functions to your routes.py file

@main.route('/api/tourist/details/<string:digital_id>', methods=['GET'])
def get_tourist_details(digital_id):
    """Fetches details for a specific tourist for the mobile app."""
    tourist = Tourist.query.filter_by(digital_id=digital_id).first()
    if not tourist:
        return jsonify({"error": "Tourist not found"}), 404
    
    # In a real app, safety score and notifications would be calculated dynamically.
    # Here we are simulating them.
    details = {
        "name": tourist.full_name,
        "safetyScore": random.randint(75, 95),
        "notifications": [
            {"message": "Weather update: Clear skies expected.", "time": "1h ago"},
            {"message": "You are currently in a designated Safe Zone.", "time": "5m ago"}
        ]
    }
    return jsonify(details)

@main.route('/api/panic', methods=['POST'])
def handle_panic():
    """Handles a panic button press from a tourist."""
    data = request.json
    tourist_id = data.get('touristId')
    lat = data.get('lat')
    lng = data.get('lng')

    tourist = Tourist.query.filter_by(digital_id=tourist_id).first()
    if not tourist:
        return jsonify({"error": "Invalid tourist ID"}), 400

    # Create a new emergency alert in the database
    new_alert = Alert(
        tourist_name=tourist.full_name,
        alert_type="Panic Button",
        location=f"Lat: {lat}, Lng: {lng}",
        severity="Critical",
        status="Active"
    )
    db.session.add(new_alert)
    db.session.commit()
    
    print(f"CRITICAL ALERT: Panic button pressed by {tourist.full_name} ({tourist_id})")
    
    return jsonify({"message": "Emergency alert registered. Help is on the way."})

@main.route('/api/identity/verify', methods=['POST'])
@jwt_required()
def verify_identity():
    """Simulates a blockchain identity verification for identityverfy.html."""
    tourist_id = request.json.get('touristId')
    is_valid = random.random() > 0.1
    if is_valid:
        tourist = Tourist.query.filter_by(digital_id=tourist_id).first()
        return jsonify({
            'isValid': True, 
            'touristId': tourist_id, 
            'name': tourist.full_name if tourist else "Unknown",
            'blockNumber': f"#{random.randint(487000, 490000)}",
            'txHash': f"0x{random.randbytes(8).hex()}...{random.randbytes(4).hex()}",
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    else:
        return jsonify({'isValid': False, 'message': 'Verification Failed - Invalid Signature'})