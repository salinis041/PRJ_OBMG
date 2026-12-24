import os
import jwt

from functools import wraps
from flask import request, jsonify, g


def get_public_key():
    """
    Load RSA public key used to validate JWT tokens.
    """

    key_path = os.getenv(
        "DP_PUBLIC_KEY_PATH",
        "data_proxy/keys/public_key.pem"
    )

    if not os.path.exists(key_path):
        raise RuntimeError(
            f"JWT public key not found: {key_path}"
        )

    with open(key_path, "r", encoding="utf-8") as key_file:
        return key_file.read()


def validate_token(token):
    """
    Validate JWT signature, issuer, audience and expiry.
    """

    public_key = get_public_key()

    issuer = os.getenv(
        "DP_TOKEN_ISSUER",
        "obmg-data-proxy"
    )

    audience = os.getenv(
        "DP_TOKEN_AUDIENCE",
        "obmg-data-proxy"
    )

    payload = jwt.decode(
        token,
        public_key,
        algorithms=["RS256"],
        issuer=issuer,
        audience=audience,
        options={
            "require": [
                "exp",
                "iat",
                "nbf",
                "iss",
                "aud",
                "sub"
            ]
        }
    )

    return payload


def require_scope(required_scope):
    """
    Decorator to protect Data Proxy API endpoints.

    Example:
        @require_scope("dp.provider.read")
    """

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            auth_header = request.headers.get("Authorization", "")

            if not auth_header.startswith("Bearer "):
                return jsonify({
                    "success": False,
                    "message": "Missing or invalid Authorization header"
                }), 401

            token = auth_header.split(" ", 1)[1].strip()

            if not token:
                return jsonify({
                    "success": False,
                    "message": "Access token is missing"
                }), 401

            try:
                payload = validate_token(token)

            except jwt.ExpiredSignatureError:
                return jsonify({
                    "success": False,
                    "message": "Access token has expired"
                }), 401

            except jwt.InvalidTokenError:
                return jsonify({
                    "success": False,
                    "message": "Invalid access token"
                }), 401

            except RuntimeError:
                # Server-side key/configuration problem.
                return jsonify({
                    "success": False,
                    "message": "Authentication configuration error"
                }), 500

            # Read the scopes included in the JWT.
            token_scopes = set(
                payload.get("scope", "").split()
            )

            # Check whether the token has the required scope.
            if required_scope not in token_scopes:
                return jsonify({
                    "success": False,
                    "message": "Insufficient permissions"
                }), 403

            # Store validated identity and claims for the request.
            g.jwt_payload = payload
            g.client_id = payload.get("sub")
            g.token_scopes = token_scopes

            return func(*args, **kwargs)

        return wrapper

    return decorator
