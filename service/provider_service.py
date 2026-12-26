from bff.clients.data_proxy import data_proxy_client


# ---------------------------------------
# REGISTER USER
# ---------------------------------------
def register_user(data, ProxyUsers, UserProxy):

    result = data_proxy_client.request(
        "POST",
        "/internal/v1/providers/register-user",
        scope="dp.provider.write",
        json={
            "data": data,
            "ProxyUsers": ProxyUsers,
            "UserProxy": UserProxy
        }
    )

    return result.get("message", "")


# ---------------------------------------
# GET PROVIDER LIST
# ---------------------------------------
def get_provider_list(search=None):

    result = data_proxy_client.request(
        "GET",
        "/internal/v1/providers/",
        scope="dp.provider.read",
        params={"search": search}
    )

    return {
        "details": result.get("details", []),
        "search": search or ""
    }


# ---------------------------------------
# GET PROVIDER BY USER ID
# ---------------------------------------
def get_provider_list_UId(user_id):

    result = data_proxy_client.request(
        "GET",
        f"/internal/v1/providers/{user_id}",
        scope="dp.provider.read"
    )

    return {
        "details": result.get("details", [])
    }


# ---------------------------------------
# GET PROVIDER ADDRESS LIST
# ---------------------------------------
def get_provider_Addlist_UId(user_id):

    result = data_proxy_client.request(
        "GET",
        f"/internal/v1/providers/{user_id}/addresses",
        scope="dp.provider.read"
    )

    return {
        "AddList": result.get("AddList", [])
    }


# ---------------------------------------
# ADD / EDIT PROVIDER
# ---------------------------------------
def addedit_provider(data, addresses):

    result = data_proxy_client.request(
        "POST",
        "/internal/v1/providers/save",
        scope="dp.provider.write",
        json={
            "data": data,
            "addresses": addresses
        }
    )

    return result.get("message", "")


# ---------------------------------------
# DELETE PROVIDER ADDRESS
# ---------------------------------------
def delete_providerAddress(address_id):

    result = data_proxy_client.request(
        "DELETE",
        f"/internal/v1/providers/addresses/{address_id}",
        scope="dp.provider.write"
    )

    return result.get("success", False)


# ---------------------------------------
# GET USER LIST FOR PROXY
# ---------------------------------------
def get_usrlist_proxy(user_id):

    result = data_proxy_client.request(
        "GET",
        f"/internal/v1/providers/{user_id}/proxy-users",
        scope="dp.provider.read"
    )

    return result.get("details", [])


# ---------------------------------------
# GET PROXY USER LIST
# ---------------------------------------
def get_proxyusrlist(user_id):

    result = data_proxy_client.request(
        "GET",
        f"/internal/v1/providers/{user_id}/proxy-list",
        scope="dp.provider.read"
    )

    return result.get("details", [])


# ---------------------------------------
# GET USER PROXY LIST
# ---------------------------------------
def get_usrproxylist(user_id):

    result = data_proxy_client.request(
        "GET",
        f"/internal/v1/providers/{user_id}/user-proxy-list",
        scope="dp.provider.read"
    )

    return result.get("details", [])


# ---------------------------------------
# DELETE PROXY USER
# ---------------------------------------
def delete_proxyuser(PrUid, Uid):

    result = data_proxy_client.request(
        "DELETE",
        "/internal/v1/providers/proxy-user",
        scope="dp.provider.write",
        json={
            "PrUid": PrUid,
            "Uid": Uid
        }
    )

    return result.get("success", False)
# ---------------------------------------
# GET USER LIST FOR PROXY
# ---------------------------------------
def get_usrlist():

    result = data_proxy_client.request(
        "GET",
        f"/internal/v1/providers/userlist",
        scope="dp.provider.read"
    )

    return result.get("details", [])






# from repository.provider_repository import (insert_user,update_user,update_provider_new,
#         get_Providerdetails,get_provider_by_id,update_provider,get_provider_AddList_id
# ,Delete_PrAdd,get_userlist_proxy,insert_proxyUser,insert_UserProxy
# ,get_proxy_userList,get_user_proxyList,Delete_Proxyuser)
#
#
# def register_user(data,ProxyUsers,UserProxy):
#     Usr_id = int(data.get("usrid")or 0)
#     if Usr_id ==0:
#         print(Usr_id)
#         UID=insert_user(data)
#         insert_proxyUser(ProxyUsers,UID)
#         insert_UserProxy(UserProxy,UID)
#     else:
#         print(Usr_id)
#         update_user(data)
#         insert_proxyUser(ProxyUsers, Usr_id)
#         insert_UserProxy(UserProxy, Usr_id)
#
#
#     return ''
# def get_provider_list(
#     search=None):
#
#
#     details = get_Providerdetails(
#         search=search
#     )
#     # for x in details:
#     #  print(x)
#     return {
#         "details": details,
#         "search": search or ""
#     }
# def get_provider_list_UId(user_id):
#
#
#     details = get_provider_by_id(
#         user_id
#     )
#
#     return {
#         "details": details
#     }
# def get_provider_Addlist_UId(user_id):
#     AddList = get_provider_AddList_id(
#         user_id
#     )
#
#
#     return {
#         "AddList": AddList
#     }
# def addedit_provider(data,addresses):
#     Prv_id = int(data.get("pid") or 0)
#     if Prv_id ==0:
#         update_provider(data, addresses)
#     else:
#         update_provider_new(data, addresses)
#
#
#
#     return ''
# def get_provider_list(
#     search=None):
#
#
#     details = get_Providerdetails(
#         search=search
#     )
#     return {
#         "details": details,
#         "search": search or ""
#     }
# def delete_providerAddress(address_id):
#     Delete_PrAdd(address_id)
#
#     return True
# def get_usrlist_proxy(user_id):
#    return get_userlist_proxy(user_id)
# def get_proxyusrlist(user_id):
#     return get_proxy_userList(user_id)
# def get_usrproxylist(user_id):
#     return get_user_proxyList(user_id)
# def delete_proxyuser(PrUid,Uid):
#     Delete_Proxyuser(PrUid,Uid)
