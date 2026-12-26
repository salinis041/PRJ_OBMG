import traceback
from flask import Blueprint, request, jsonify

from data_proxy.repository.provider_repository import (
    insert_user,
    update_user,
    get_Providerdetails,
    get_provider_by_id,
    get_provider_AddList_id,
    update_provider,
    update_provider_new,
    Delete_PrAdd,
    get_userlist_proxy,
    insert_proxyUser,
    insert_UserProxy,
    get_proxy_userList,
    get_user_proxyList,
    Delete_Proxyuser,
    get_all_userList
)

from data_proxy.auth.jwt_auth import require_scope


provider_api = Blueprint(
    "provider_api",
    __name__,
    url_prefix="/internal/v1/providers"
)


# GET PROVIDER LIST
@provider_api.route("/", methods=["GET"])
@require_scope("dp.provider.read")
def provider_list():

    search = request.args.get("search")

    details = get_Providerdetails(search=search)
    return jsonify({
        "success": True,
        "details": details
    })


# GET PROVIDER DETAILS
@provider_api.route("/<int:user_id>", methods=["GET"])
@require_scope("dp.provider.read")
def provider_details(user_id):

    details = get_provider_by_id(user_id)

    return jsonify({
        "success": True,
        "details": details
    })


# GET PROVIDER ADDRESSES
@provider_api.route("/<int:user_id>/addresses", methods=["GET"])
@require_scope("dp.provider.read")
def provider_addresses(user_id):

    addresses = get_provider_AddList_id(user_id)

    return jsonify({
        "success": True,
        "AddList": addresses
    })
# SAVE PROVIDER
@provider_api.route("/register-user", methods=["POST"])
@require_scope("dp.provider.write")
def register_user():

    try:
        body = request.get_json(silent=True) or {}

        data = body.get("data") or {}
        ProxyUsers = body.get("ProxyUsers") or []
        UserProxy = body.get("UserProxy") or []

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "message": "Invalid user data"
            }), 400

        Usr_id = int(data.get("usrid") or 0)

        if Usr_id == 0:

            UID = insert_user(data)

            if not UID:
                raise Exception("User insertion failed")

            insert_proxyUser(ProxyUsers, UID)
            insert_UserProxy(UserProxy, UID)

        else:

            update_user(data)
            UID = Usr_id

            insert_proxyUser(ProxyUsers, UID)
            insert_UserProxy(UserProxy, UID)

        return jsonify({
            "success": True,
            "message": "Provider saved successfully",
            "provider_id": UID
        }), 200

    except Exception as e:

        print("REGISTER USER ERROR:", repr(e))
        traceback.print_exc()

        return jsonify({
            "success": False,
            "message": "Unable to save provider"
        }), 500

# SAVE PROVIDER
@provider_api.route("/save", methods=["POST"])
@require_scope("dp.provider.write")
def save_provider():

    body = request.get_json() or {}

    data = body.get("data", {})
    addresses = body.get("addresses", [])

    provider_id = int(data.get("pid") or 0)

    if provider_id == 0:
        result = update_provider(data, addresses)
    else:
        result = update_provider_new(data, addresses)

    return jsonify({
        "success": True,
        "message": "Provider saved successfully",
        "provider_id": result
    })


# DELETE PROVIDER ADDRESS
@provider_api.route(
    "/addresses/<int:address_id>",
    methods=["DELETE"]
)
@require_scope("dp.provider.write")
def delete_provider_address(address_id):

    Delete_PrAdd(address_id)

    return jsonify({
        "success": True
    })


# GET USERS FOR PROXY
@provider_api.route(
    "/<int:user_id>/proxy-users",
    methods=["GET"]
)
@require_scope("dp.provider.read")
def proxy_users(user_id):

    details = get_userlist_proxy(user_id)

    return jsonify({
        "success": True,
        "details": details
    })


# GET PROXY USER LIST
@provider_api.route(
    "/<int:user_id>/proxy-list",
    methods=["GET"]
)
@require_scope("dp.provider.read")
def proxy_user_list(user_id):

    details = get_proxy_userList(user_id)

    return jsonify({
        "success": True,
        "details": details
    })


# GET USER PROXY LIST
@provider_api.route(
    "/<int:user_id>/user-proxy-list",
    methods=["GET"]
)
@require_scope("dp.provider.read")
def user_proxy_list(user_id):

    details = get_user_proxyList(user_id)

    return jsonify({
        "success": True,
        "details": details
    })


# DELETE PROXY USER
@provider_api.route("/proxy-user", methods=["DELETE"])
@require_scope("dp.provider.write")
def delete_proxy_user():

    body = request.get_json() or {}

    PrUid = body.get("PrUid")
    Uid = body.get("Uid")

    Delete_Proxyuser(PrUid, Uid)

    return jsonify({
        "success": True
    })
# GET ALL USER LIST
@provider_api.route(
    "/userlist",
    methods=["GET"]
)
@require_scope("dp.provider.read")
def user_list():

    details = get_all_userList()

    return jsonify({
        "success": True,
        "details": details
    })