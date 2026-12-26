import math

from flask import Blueprint, jsonify, request

from  data_proxy.repository.added_details_repository import (
    get_added_details,
    insert_added_detail,
    get_added_Visitdetails,
    get_available_details_count
)

from data_proxy.auth.jwt_auth import require_scope


added_details_api = Blueprint(
    "added_details_api",
    __name__,
    url_prefix="/internal/v1/added-details"
)

PAGE_SIZE = 50


@added_details_api.route("/", methods=["GET"])
@require_scope("dp.added_details.read")
def get_added_details_list():

    details = get_added_details()

    return jsonify({
        "success": True,
        "details": details
    }), 200


@added_details_api.route("/visits", methods=["GET"])
@require_scope("dp.added_details.read")
def get_added_visit_list():
    page = request.args.get("page", 1, type=int)

    search = request.args.get("search", "").strip()
    search2 = request.args.get("search2", "").strip()

    from_date = request.args.get("from_date", "")
    to_date = request.args.get("to_date", "")

    facility = request.args.getlist("facility")

    if page < 1:
        page = 1

    filters = {
        "search": search,
        "search2": search2,
        "from_date": from_date,
        "to_date": to_date,
        "facility": facility
    }

    details = get_added_Visitdetails(
        page=page,
        **filters
    )

    total_records = get_available_details_count(
        **filters
    )

    total_pages = math.ceil(total_records / PAGE_SIZE)

    start_record = 0
    end_record = 0

    if total_records > 0:
        start_record = ((page - 1) * PAGE_SIZE) + 1
        end_record = min(page * PAGE_SIZE, total_records)

    page_numbers = list(range(
        max(1, page - 2),
        min(total_pages, page + 2) + 1
    ))

    return jsonify({
        "success": True,
        "details": details,
        "total_records": total_records,
        "total_pages": total_pages,
        "start_record": start_record,
        "end_record": end_record,
        "page_numbers": page_numbers,
        "page": page,
        "search": search or "",
        "search2": search2 or ""
    }), 200


@added_details_api.route("/visits/<int:visit_id>", methods=["POST"])
@require_scope("dp.added_details.write")
def add_detail(visit_id):

    result = insert_added_detail(visit_id)

    return jsonify({
        "success": True,
        "message": "Visit added successfully",
        "result": result
    }), 200