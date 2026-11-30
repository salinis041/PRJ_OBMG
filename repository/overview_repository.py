from database.connection import get_connection
from flask import (request)
from datetime import datetime

def Add_Encount_overview(data):
    connection = get_connection()
    cursor = connection.cursor()
    mtd =''
    searchcd=''
    params = [
        data.get("vist"),
        data.get("Tsk")
    ]
    dipo=''
    if data.get("disposition") == "Unable to Assist":
        dipo = 'Unable to Assist Reason'
    elif data.get("disposition") == "Unable to Reach-No SMS":
        dipo = 'Unable to Reach'
    elif data.get("disposition") == "Scheduling Needed-PCP":
        dipo = 'Schedule Appointment-PCP'
    elif data.get("disposition") == "Scheduling Needed-Specialist":
        dipo = 'Schedule Appointment-Specialist'
    elif data.get("disposition") == "Scheduling Needed-PCP & Specialist":
        dipo = 'Schedule Appointment-PCP & Specialist'
    elif data.get("disposition") == "Scheduling Needed-PCP & 2 Specialist":
        dipo = 'Schedule Appointment-PCP & 2 Specialist'
    else:
        dipo = data.get("disposition")

    if data.get("Tsk") == "Contact Patient":
        mtd = data.get("method")
        searchcd = " AND Ov_dispos = ? "
        params.append(data.get("disposition"))
    cursor.execute(
        f"""
        SELECT COUNT(*)
        FROM dbo.OvrView WITH (UPDLOCK, HOLDLOCK)
        WHERE Acct = ? AND Ov_task = ? AND Ov_title='Task Completed' {searchcd}
        """,
        params
    )

    count = cursor.fetchone()[0]

    if count == 0:
        insert_sql = """
                                INSERT INTO dbo.OvrView
                                (
                                    Uid,Acct, Mrn,Ov_title,Ov_task,Ov_dispos,Ov_method, CreateBy, CreateDt
                                )
                                VALUES (1,?, ?, ?, ?, ?, ?, 1, GETDATE())
                            """

        cursor.execute(
            insert_sql,
            data.get("vist"),
            data.get("mrn"),
            "Task Completed",
            data.get("Tsk"),
            dipo,
            mtd
        )

    connection.commit()
    cursor.close()
    connection.close()
def Add_Comment_overview(data,commentData):
    connection = get_connection()
    cursor = connection.cursor()
    if commentData:

        sql2 = """
                                     INSERT INTO OvrView
                                     (
                                         Uid,Acct, Mrn,Ov_title,
                                             Ov_task,
                                             Ov_commnt,
                                             CreateBy,
                                             CreateDt
                                     )
                                     VALUES (1,?, ?, ?,?,?,  1, GETDATE())
                                 """

        for cmnt in commentData:
            cursor.execute(sql2, (
                data.get("vist"),
                data.get("mrn"),
                "Task Commented",
                data.get("Tsk"),
                cmnt.get("cmntdt")


            ))
    connection.commit()
    cursor.close()
    connection.close()


def get_OverViewMRN(Visit):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        query = """
                SELECT
                    OId,Acct, Mrn,
                     ISNULL(Ov_title,'') Ov_title, ISNULL(Ov_task,'') Ov_task,
                     ISNULL(Ov_dispos,'') Ov_dispos, ISNULL(Ov_method,'') Ov_method,
                    ISNULL(Ov_commnt,'') Ov_commnt,ISNULL((FORMAT(OvrView.CreateDt, 'MM-dd-yyyy')),'') CreateDt
                    ,ISNULL(u1.Lname,'')+' '+ISNULL(u1.Fname,'') UsrName, FORMAT(OvrView.CreateDt, 'hh:mm tt') AS CreatedTime


                FROM OvrView left join Umaster u1 on u1.Uid=OvrView.Uid

                Where Mrn in(select distinct MedicalRecordNumber from Visits v where  v.AccountNumber = ?)
                ORDER BY
                        OId DESC
            """

        cursor.execute(query, Visit)

        columns = [column[0] for column in cursor.description]

        patcordinate = [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

        return patcordinate

    finally:
        connection.close()

