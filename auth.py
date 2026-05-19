import jwt
import os
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash


JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24


def generate_token(user_id, username, email):
    """Generate a JWT token for a user."""
    payload = {
        "user_id": user_id,
        "username": username,
        "email": email,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return token


def verify_token(token):
    """Verify and decode a JWT token."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise ValueError("Token has expired")
    except jwt.InvalidTokenError:
        raise ValueError("Invalid token")


def token_required(f):
    """Decorator to require a valid JWT token."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        # Check for token in headers
        if "Authorization" in request.headers:
            auth_header = request.headers["Authorization"]
            try:
                token = auth_header.split(" ")[1]
            except IndexError:
                return jsonify({"message": "Invalid authorization header format"}), 401

        if not token:
            return jsonify({"message": "Token is missing"}), 401

        try:
            payload = verify_token(token)
            request.user_id = payload["user_id"]
            request.username = payload["username"]
            request.email = payload["email"]
        except ValueError as e:
            return jsonify({"message": str(e)}), 401

        return f(*args, **kwargs)

    return decorated


def hash_password(password):
    """Hash a password using Werkzeug security."""
    return generate_password_hash(password, method="pbkdf2:sha256")


def check_password(password, password_hash):
    """Check a password against its hash."""
    return check_password_hash(password_hash, password)
