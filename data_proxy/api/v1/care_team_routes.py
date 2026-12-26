from flask import Blueprint, jsonify, request

from data_proxy.repository.care_team_repository import (
    Add_CareTeam,
    get_CareTeam
)

from data_proxy.auth.jwt_auth import require_scope

care_team_api = Blueprint(
    "care_team_api",
    __name__,
    url_prefix="/internal/v1/care-team"
)


@care_team_api.route("/", methods=["POST"])
@require_scope("dp.care_team.write")
def add_care_team():

    body = request.get_json(silent=True) or {}

    Uid = body.get("Uid")
    mrn = body.get("mrn")
    vist = body.get("vist")
    task = body.get("task")

    if not all([Uid, mrn, vist, task]):
        return jsonify({
            "success": False,
            "message": "Missing required care team fields"
        }), 400

    Add_CareTeam(Uid, mrn, vist, task)

    return jsonify({
        "success": True,
        "message": "Care team saved successfully"
    }), 200


@care_team_api.route("/<int:vist>", methods=["GET"])
@require_scope("dp.care_team.read")
def get_care_team(vist):

    details = get_CareTeam(vist)

    return jsonify({
        "success": True,
        "details": details
    }), 200