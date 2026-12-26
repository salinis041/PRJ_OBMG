from bff.clients.data_proxy import data_proxy_client
def get_OverView(Visit):

    result = data_proxy_client.request(
        "GET",
        f"/internal/v1/overviewservices/{Visit}",
        scope="dp.overviewservice.read"
    )

    return result.get("details", [])
def Add_overview(data,commentData):
    result = data_proxy_client.request(
        "POST",
        "/internal/v1/overviewservices/Add-overview",
        scope="dp.overviewservice.write",
        json={
            "data": data,
            "commentData": commentData
        }
    )

    return result.get("message", "")
#from repository.overview_repository import (Add_Encount_overview,Add_Comment_overview,get_OverViewMRN)

# def Add_overview(data,commentData):
#     Dispo = data.get("disposition")
#     status = data.get("Tstatus")
#     tsk=data.get("Tsk")
#     if status=='Completed':
#         Add_Encount_overview(data)
#     if commentData:
#         Add_Comment_overview(data,commentData)

# def get_OverView(Visit):
#     return get_OverViewMRN(Visit)
