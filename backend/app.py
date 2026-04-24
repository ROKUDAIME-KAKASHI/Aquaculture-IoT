from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from dotenv import load_dotenv
import os
import json

load_dotenv() # Load variables from .env

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# Database Configuration
# Use DATABASE_URL from environment (Neon/Render) or fallback to local SQLite for safety
database_url = os.environ.get("DATABASE_URL")
if database_url and database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1) # Fix for SQLAlchemy 1.4+

app.config['SQLALCHEMY_DATABASE_URI'] = database_url or 'sqlite:///aqua.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Model
class SensorData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    temperature = db.Column(db.Float)
    turbidity = db.Column(db.Float)
    flow = db.Column(db.Float)
    distance = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    alerts = db.Column(db.Text) # Stored as comma-separated string

    def to_dict(self):
        return {
            "temperature": self.temperature,
            "turbidity": self.turbidity,
            "flow": self.flow,
            "distance": self.distance,
            "timestamp": self.timestamp.isoformat(),
            "alerts": self.alerts.split(",") if self.alerts else []
        }

with app.app_context():
    db.create_all()

frontend_folder = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))

@app.route("/")
def index():
    return send_from_directory(frontend_folder, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory(frontend_folder, path)

latest_data = {}

THRESHOLDS = {
    "temperature": 35,
    "turbidity": 400,
    "flow": 5,
    "distance": 5
}

def check_alerts(data):
    alerts = []
    if data["temperature"] > THRESHOLDS["temperature"]:
        alerts.append("High Temperature")
    if data["turbidity"] < THRESHOLDS["turbidity"]:
        alerts.append("Dirty Water")
    if data["flow"] < THRESHOLDS["flow"]:
        alerts.append("Low Flow")
    if data["distance"] < THRESHOLDS["distance"]:
        alerts.append("Low Water Level")
    return alerts

@app.route("/data", methods=["POST"])
def receive():
    global latest_data
    data = request.get_json(silent=True)
    
    if not data:
        print("[X] ERROR: Received empty or invalid JSON!")
        return {"error": "Invalid JSON"}, 400

    print(f"[+] DATA RECEIVED: {data}")
    
    # Use .get() to avoid errors if a key is missing
    temp = data.get("temperature", 0)
    turb = data.get("turbidity", 0)
    flow = data.get("flow", 0)
    dist = data.get("distance", 0)

    alerts = []
    if temp > THRESHOLDS["temperature"]: alerts.append("High Temperature")
    if turb < THRESHOLDS["turbidity"]: alerts.append("Dirty Water")
    if flow < THRESHOLDS["flow"]: alerts.append("Low Flow")
    if dist < THRESHOLDS["distance"]: alerts.append("Low Water Level")

    # Save to Database
    new_entry = SensorData(
        temperature=temp,
        turbidity=turb,
        flow=flow,
        distance=dist,
        alerts=",".join(alerts)
    )
    db.session.add(new_entry)
    db.session.commit()

    # Local JSON Backup
    try:
        saved_data = []
        json_path = os.path.join(os.path.dirname(__file__), "..", "blockchain_data.json")
        if os.path.exists(json_path):
            with open(json_path, "r") as f:
                saved_data = json.load(f)
        saved_data.append(data)
        with open(json_path, "w") as f:
            json.dump(saved_data, f, indent=4)
    except Exception as e:
        print("Error saving to JSON:", e)

    latest_data = data
    latest_data["alerts"] = alerts
    return {"status": "ok"}

@app.route("/data", methods=["GET"])
def get_data():
    latest_entry = SensorData.query.order_by(SensorData.timestamp.desc()).first()
    if latest_entry:
        return jsonify(latest_entry.to_dict())
    
    # If database is totally empty, return a safe "empty" structure
    return jsonify({
        "temperature": 0,
        "turbidity": 0,
        "flow": 0,
        "distance": 0,
        "alerts": []
    })

@app.route("/history", methods=["GET"])
def get_history():
    entries = SensorData.query.order_by(SensorData.timestamp.desc()).limit(50).all()
    return jsonify([e.to_dict() for e in entries][::-1]) # Return in chronological order

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)