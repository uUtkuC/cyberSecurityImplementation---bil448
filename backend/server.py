from flask import Flask, request, jsonify, session, redirect
from functools import wraps
import os

app = Flask(__name__)
valid_users_dict = {} # get all of the username - password (hashed that is) paris from a local file.

def construct_valid_users_dict():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    filename = os.path.join(base_dir, "valid_users_file.txt")
    with open(filename, "r") as file:
        for line in file:
            line = line.strip()
            if not line or ":" not in line:
                continue  # skip invalid or empty lines
            username, hashed_password = line.split(":", 1)
            valid_users_dict[username.strip()] = hashed_password.strip()


def check_user_credientials(username, password):
    """Given username and password, checks if it is valid"""
    construct_valid_users_dict()
    if username not in valid_users_dict:
        return jsonify({"error:": "Invalid username. No such user found"})
    elif valid_users_dict[username] != password:
        return jsonify({"error:": "Invalid login credientials"})
    else:  
        return jsonify({"message": "Login successful!"})


# Simple decorator to protect routes
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            return jsonify({"error": "Unauthorized. Please log in first."}), 401
        return f(*args, **kwargs)
    return wrapper

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    response_json = check_user_credientials(username, password)
    return response_json

@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully."})

@app.route("/message", methods=["POST"])
@login_required
def send_message():
    data = request.get_json()
    message = data.get("message")

    if not message:
        return jsonify({"error": "Message content missing."}), 400

    username = session.get("username")
    # For now, we just echo the message
    return jsonify({
        "from": username,
        "message": message,
        "response": f"Message received: '{message}'"
    })

if __name__ == "__main__":
    app.run(port=5000, debug=True)
