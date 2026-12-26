from bff.clients.data_proxy import data_proxy_client
def Add_CareTeamData(Uid, mrn, vist, task):

    result = data_proxy_client.request(
        "POST",
        "/internal/v1/care-team/",
        scope="dp.care_team.write",
        json={
            "Uid": Uid,
            "mrn": mrn,
            "vist": vist,
            "task": task
        }
    )

    return result


def get_CareTeam_MRN(vist):

    result = data_proxy_client.request(
        "GET",
        f"/internal/v1/care-team/{vist}",
        scope="dp.care_team.read"
    )

    return result.get("details", [])

# from repository.care_team_repository import Add_CareTeam,get_CareTeam
#
# def Add_CareTeamData(Uid, mrn, vist, task):
#     Add_CareTeam(Uid, mrn, vist, task)
# def get_CareTeam_MRN(vist):
#     return get_CareTeam(vist)