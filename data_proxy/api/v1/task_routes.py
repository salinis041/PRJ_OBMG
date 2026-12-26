from flask import Blueprint, jsonify, request

from data_proxy.repository.task_repository import (
    get_EnTaskList,
    get_available_details_count,
    get_ENTask
)

from data_proxy.auth.jwt_auth import require_scope

import math

task_api = Blueprint(
    "task_api",
    __name__,
    url_prefix="/internal/v1/tasks"
)

PAGE_SIZE = 25


@task_api.route("/", methods=["GET"])
@require_scope("dp.task.read")
def get_EnTask_list():

    page = request.args.get("page", 1, type=int)

    search = request.args.get("search", "").strip()
    search2 = request.args.get("search2", "").strip()

    from_date = request.args.get("from_date", "")
    to_date = request.args.get("to_date", "")

    facility = request.args.getlist("facility")
    status = request.args.getlist("TKstatus")
    assign = request.args.get("assign", "")

    if page < 1:
        page = 1

    filters = {
        "search": search,
        "search2": search2,
        "from_date": from_date,
        "to_date": to_date,
        "facility": facility,
        "status": status,
        "assign": assign
    }

    details = get_EnTaskList(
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
        "details": details,
        "total_records": total_records,
        "total_pages": total_pages,
        "start_record": start_record,
        "end_record": end_record,
        "page_numbers": page_numbers,
        "page": page,
        "search": search,
        "search2": search2
    }), 200


@task_api.route("/visit/<int:visit>", methods=["GET"])
@require_scope("dp.task.read")
def get_ENTask_visit(visit):

    details = get_ENTask(visit)

    return jsonify({
        "details": details
    }), 200