from bff.clients.data_proxy import data_proxy_client


def get_EnTask_list(
    page=1,
    search=None,
    search2=None,
    from_date=None,
    to_date=None,
    facility=None,
    status=None,
    assign=None
):

    params = [
        ("page", page),
        ("search", search or ""),
        ("search2", search2 or ""),
        ("from_date", from_date or ""),
        ("to_date", to_date or ""),
        ("assign", assign or "")
    ]

    for value in (facility or []):
        params.append(("facility", value))

    for value in (status or []):
        params.append(("TKstatus", value))

    result = data_proxy_client.request(
        "GET",
        "/internal/v1/tasks/",
        scope="dp.task.read",
        params=params
    )

    return {
        "details": result.get("details", []),
        "total_records": result.get("total_records", 0),
        "total_pages": result.get("total_pages", 0),
        "start_record": result.get("start_record", 0),
        "end_record": result.get("end_record", 0),
        "page_numbers": result.get("page_numbers", []),
        "page": result.get("page", page),
        "search": result.get("search", ""),
        "search2": result.get("search2", "")
    }


def get_ENTask_visit(visit):

    result = data_proxy_client.request(
        "GET",
        f"/internal/v1/tasks/visit/{visit}",
        scope="dp.task.read"
    )

    return result.get("details", [])
# import math
# from repository.task_repository import(get_EnTaskList,get_available_details_count,get_ENTask)
# PAGE_SIZE = 25
# def get_EnTask_list(page=1,
#     search=None,
#     search2=None):
#     if page < 1:
#         page = 1
#     details = get_EnTaskList(
#         page=page,
#         search=search,
#         search2=search2
#     )
#
#     total_records = get_available_details_count(
#         search=search,
#         search2=search2
#     )
#
#     total_pages = math.ceil(
#         total_records / PAGE_SIZE
#     )
#
#     start_record = 0
#     end_record = 0
#
#     if total_records > 0:
#         start_record = (
#                                (page - 1) * PAGE_SIZE
#                        ) + 1
#
#         end_record = min(
#             page * PAGE_SIZE,
#             total_records
#         )
#
#     page_numbers = range(
#         max(1, page - 2),
#         min(total_pages, page + 2) + 1
#     )
#     return {
#         "details": details,
#         "total_records": total_records,
#         "total_pages": total_pages,
#         "start_record": start_record,
#         "end_record": end_record,
#         "page_numbers": page_numbers,
#         "page": page,
#         "search": search or "",
#         "search2": search2 or ""
#     }
# def get_ENTask_visit(visit):
#     return get_ENTask(visit)