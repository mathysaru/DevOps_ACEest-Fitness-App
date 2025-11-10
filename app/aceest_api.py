# app/aceest_api.py
from flask import Flask, jsonify, request, render_template, send_file
from datetime import datetime, date
import io, csv, os, json

app = Flask(__name__, template_folder="templates", static_folder="static")

DATA_FILE = "/tmp/aceest_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"users": {}, "workouts": []}

def save_data(d):
    with open(DATA_FILE, "w") as f:
        json.dump(d, f, default=str)

@app.route("/")
def ui_index():
    return render_template("index.html")

# --- User info endpoints ---
@app.route("/user", methods=["POST"])
def save_user():
    d = load_data()
    payload = request.json or {}
    uid = payload.get("regn_id") or f"user_{int(datetime.utcnow().timestamp())}"
    d["users"][uid] = {
        "name": payload.get("name"),
        "regn_id": uid,
        "age": payload.get("age"),
        "gender": payload.get("gender"),
        "height_cm": payload.get("height_cm"),
        "weight_kg": payload.get("weight_kg")
    }
    save_data(d)
    return jsonify({"status": "saved", "regn_id": uid})

@app.route("/user/<regn_id>", methods=["GET"])
def get_user(regn_id):
    d = load_data()
    user = d["users"].get(regn_id)
    if not user: return jsonify({"error": "not found"}), 404
    return jsonify(user)

# --- BMI / BMR endpoints ---
@app.route("/bmi", methods=["POST"])
def bmi():
    payload = request.json or {}
    weight = payload.get("weight_kg")
    height = payload.get("height_cm")
    if not weight or not height:
        return jsonify({"error": "weight_kg and height_cm required"}), 400
    bmi_val = round(weight / ((height / 100.0) ** 2), 2)
    return jsonify({"bmi": bmi_val})

@app.route("/bmr", methods=["POST"])
def bmr():
    payload = request.json or {}
    gender = (payload.get("gender") or "").lower()
    weight = payload.get("weight_kg")
    height = payload.get("height_cm")
    age = payload.get("age")
    if None in (gender, weight, height, age):
        return jsonify({"error": "gender, weight_kg, height_cm, age required"}), 400
    if gender.startswith("m"):
        bmr_val = 10*weight + 6.25*height - 5*age + 5
    else:
        bmr_val = 10*weight + 6.25*height - 5*age - 161
    return jsonify({"bmr": round(bmr_val,2)})

# --- Workouts CRUD ---
@app.route("/workouts", methods=["POST"])
def log_workout():
    payload = request.json or {}
    d = load_data()
    entry = {
        "id": len(d["workouts"])+1,
        "regn_id": payload.get("regn_id"),
        "category": payload.get("category","Workout"),
        "exercise": payload.get("exercise"),
        "duration_min": int(payload.get("duration_min") or 0),
        "timestamp": datetime.utcnow().isoformat()
    }
    d["workouts"].append(entry)
    save_data(d)
    return jsonify(entry), 201

@app.route("/workouts", methods=["GET"])
def list_workouts():
    d = load_data()
    return jsonify(d["workouts"])

# --- Export weekly CSV (sample) ---
@app.route("/export/weekly.csv", methods=["GET"])
def export_weekly():
    d = load_data()
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["id","regn_id","category","exercise","duration_min","timestamp"])
    for w in d["workouts"]:
        writer.writerow([w["id"], w.get("regn_id"), w.get("category"), w.get("exercise"), w.get("duration_min"), w.get("timestamp")])
    out.seek(0)
    return send_file(io.BytesIO(out.getvalue().encode()), mimetype="text/csv", as_attachment=True, attachment_filename="weekly_workouts.csv")

@app.route("/health")
def health():
    return "ok", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)))
