import os
import time
import jwt

from pathlib import Path
from flask import Blueprint, request, jsonify


oauth_api = Blueprint("oauth_api", __name__)


# ---------------------------------------
# ALLOWED BFF CLIENT SCOPES
# ---------------------------------------

ALLOWED_SCOPES = {
    "dp.provider.read",
    "dp.provider.write",
    "dp.added_details.read",
    "dp.added_details.write",
    "dp.patient.read",
    "dp.patient.write",
    "dp.task.read",
    "dp.task.write",
    "dp.care_team.read",
    "dp.care_team.write",
    "dp.overviewservice.write",
    "dp.overviewservice.read"
}


# ---------------------------------------
# LOAD RSA PRIVATE KEY
# ---------------------------------------

def get_private_key():

    key_path = Path(
        os.getenv(
            "DP_PRIVATE_KEY_PATH",
            "data_proxy/keys/private_key.pem"
        )
    )

    if not key_path.exists():
        raise RuntimeError(
            "Data Proxy private key not found"
        )

    return key_path.read_text(encoding="utf-8")


# ---------------------------------------
# OAUTH TOKEN ENDPOINT
# ---------------------------------------

@oauth_api.route("/oauth/token", methods=["POST"])
def generate_token():

    # 1. Validate grant type
    grant_type = request.form.get("grant_type")

    if grant_type != "client_credentials":
        return jsonify({
            "error": "unsupported_grant_type",
            "message": "Only client_credentials is supported"
        }), 400

    # 2. Read client credentials
    auth = request.authorization

    if not auth:
        return jsonify({
            "error": "invalid_client"
        }), 401

    client_id = auth.username
    client_secret = auth.password

    # 3. Read expected credentials from environment
    expected_client_id = os.getenv("DP_CLIENT_ID")
    expected_client_secret = os.getenv("DP_CLIENT_SECRET")

    # 4. Validate client credentials
    if (
        not expected_client_id
        or not expected_client_secret
        or client_id != expected_client_id
        or client_secret != expected_client_secret
    ):
        return jsonify({
            "error": "invalid_client",
            "message": "Invalid client credentials"
        }), 401

    # 5. Validate requested scopes
    requested_scopes = request.form.get(
        "scope",
        ""
    ).split()

    if not requested_scopes:
        return jsonify({
            "error": "invalid_scope",
            "message": "At least one scope is required"
        }), 400

    if not set(requested_scopes).issubset(ALLOWED_SCOPES):
        return jsonify({
            "error": "invalid_scope",
            "message": "Requested scope is not allowed"
        }), 400

    # 6. Token configuration
    now = int(time.time())

    expires_in = int(
        os.getenv("DP_TOKEN_EXPIRY", "300")
    )

    issuer = os.getenv(
        "DP_TOKEN_ISSUER",
        "obmg-data-proxy"
    )

    audience = os.getenv(
        "DP_TOKEN_AUDIENCE",
        "obmg-data-proxy"
    )

    # 7. Create JWT payload
    payload = {
        "iss": issuer,
        "aud": audience,
        "sub": client_id,
        "iat": now,
        "nbf": now,
        "exp": now + expires_in,
        "scope": " ".join(requested_scopes)
    }

    # 8. Generate RS256 signed token
    access_token = jwt.encode(
        payload,
        get_private_key(),
        algorithm="RS256"
    )

    # 9. Return OAuth response
    return jsonify({
        "access_token": access_token,
        "token_type": "Bearer",
        "expires_in": expires_in,
        "scope": " ".join(requested_scopes)
    }), 200
