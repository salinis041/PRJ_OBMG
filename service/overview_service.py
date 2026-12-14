from repository.overview_repository import (Add_Encount_overview,Add_Comment_overview,get_OverViewMRN)

def Add_overview(data,commentData):
    Dispo = data.get("disposition")
    status = data.get("Tstatus")
    tsk=data.get("Tsk")
    if status=='Completed':
        Add_Encount_overview(data)
    if commentData:
        Add_Comment_overview(data,commentData)

def get_OverView(Visit):
    return get_OverViewMRN(Visit)
