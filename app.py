from flask import Flask, request, jsonify
from datetime import datetime, timedelta
import json
import os

app = Flask(__name__)


ACCESS_FILE = "access.json"

if not os.path.exists(ACCESS_FILE):
    with open(ACCESS_FILE, "w") as f:
        json.dump({}, f)


def load_access():
    with open(ACCESS_FILE, "r") as f:
        return json.load(f)

def save_access(data):
    with open(ACCESS_FILE, "w") as f:
        json.dump(data, f, indent=2)

def add_access(email, days):
    data = load_access()
    expiry = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    data[email] = expiry
    save_access(data)
    return expiry

def check_access(email):
    data = load_access()
    expiry_str = data.get(email)
    if not expiry_str:
        return False, None
    expiry = datetime.strptime(expiry_str, "%Y-%m-%d %H:%M:%S")
    if datetime.now() > expiry:
        return False, expiry_str
    return True, expiry_str


@app.route("/")
def home():
    return "✅ Backend is running!"


@app.route("/login", methods=["GET"])
def login():
    return "✅ Login endpoint placeholder. Implement Google OAuth here."


@app.route("/api/status", methods=["GET"])
def status():
    email = request.args.get("email")
    ok, expiry = check_access(email)
    if ok:
        return jsonify({"status": "active", "expiry": expiry})
    else:
        return jsonify({"status": "inactive", "expiry": expiry}), 403


@app.route("/api/admin/grant", methods=["POST"])
def admin_grant():
    data = request.get_json()
    email = data.get("email")
    days = int(data.get("days", 0))
    if not email or days <= 0:
        return jsonify({"message": "Invalid input"}), 400
    expiry = add_access(email, days)
    return jsonify({"message": f"Access granted until {expiry}"})


@app.route("/api/admin/list", methods=["GET"])
def admin_list():
    return jsonify(load_access())


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 8000))
    print(f"Starting backend on 0.0.0.0:{port}")
    app.run(host="0.0.0.0", port=port, debug=True)
