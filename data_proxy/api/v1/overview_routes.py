from flask import Blueprint, request, jsonify
from data_proxy.repository.overview_repository import (
Add_Encount_overview,Add_Comment_overview,get_OverViewMRN
)
from data_proxy.auth.jwt_auth import require_scope


overview_api = Blueprint(
    "overview_api",
    __name__,
    url_prefix="/internal/v1/overviewservices"
)
@overview_api.route("/<int:visit>", methods=["GET"])
@require_scope("dp.overviewservice.read")
def get_OverView(visit):

    details = get_OverViewMRN(visit)

    return jsonify({
        "success": True,
        "details": details
    })
@overview_api.route("/Add-overview", methods=["POST"])
@require_scope("dp.overviewservice.write")
def Add_overview():

    body = request.get_json() or {}

    data = body.get("data", {})
    commentData = body.get("commentData", [])

    #provider_id = int(data.get("pid") or 0)
    Dispo = data.get("disposition")
    status = data.get("Tstatus")
    tsk=data.get("Tsk")
    result =''
    if status=='Completed':
        result =Add_Encount_overview(data)
    if commentData:
        Add_Comment_overview(data,commentData)

    return jsonify({
        "success": True,
        "message": "Provider saved successfully",
        "provider_id": result
    })
