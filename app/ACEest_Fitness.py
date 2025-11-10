# ACEest_Fitness.py
from flask import Flask, jsonify, request

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"message": "Welcome to ACEest Fitness & Gym API"})

@app.route("/bmi", methods=["POST"])
def calculate_bmi():
    data = request.get_json()
    w, h = data.get("weight"), data.get("height")
    if not w or not h:
        return jsonify({"error": "Missing weight/height"}), 400
    bmi = round(w / ((h/100)**2), 2)
    return jsonify({"BMI": bmi})

@app.route("/bmr", methods=["POST"])
def calculate_bmr():
    data = request.get_json()
    g, w, h, a = data.get("gender"), data.get("weight"), data.get("height"), data.get("age")
    if not all([g,w,h,a]): return jsonify({"error":"Missing inputs"}),400
    bmr = 10*w + 6.25*h - 5*a + (5 if g.lower()=="male" else -161)
    return jsonify({"BMR": round(bmr,2)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
