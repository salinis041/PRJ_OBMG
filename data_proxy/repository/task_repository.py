from data_proxy.database.connection import get_connection
from flask import (request)
from datetime import datetime
PAGE_SIZE = 25
def build_task_conditions(
    search=None,
    search2=None,
    from_date=None,
    to_date=None,
    facility=None,
    status=None,
    assign=None
):

    conditions = []
    parameters = []

    search = (search or "").strip()
    search2 = (search2 or "").strip()

    facility = facility or []
    status = status or []

    # Date filter
    if from_date and to_date:

        from_date = datetime.strptime(
            from_date, "%Y-%m-%d"
        ).date()

        to_date = datetime.strptime(
            to_date, "%Y-%m-%d"
        ).date()

        conditions.append("""
            TRY_CONVERT(DATE, EncoutTask.Due_date, 110) >= ?
            AND TRY_CONVERT(DATE, EncoutTask.Due_date, 110) <= ?
        """)

        parameters.extend([from_date, to_date])

    # Patient name search
    if search:

        conditions.append("""
            CONCAT(
                ISNULL(v.LastName, ''),
                ' ',
                ISNULL(v.FirstName, '')
            ) LIKE ?
        """)

        parameters.append("%" + search + "%")

    # Task name search
    if search2:

        conditions.append("""
            ISNULL(EncoutTask.Task, '') LIKE ?
        """)

        parameters.append("%" + search2 + "%")

    # Status filter
    if status:

        placeholders = ",".join("?" for _ in status)

        conditions.append(
            f"EncoutTask.Task_status IN ({placeholders})"
        )

        parameters.extend(status)

    # Facility filter
    if facility:

        placeholders = ",".join("?" for _ in facility)

        conditions.append(
            f"v.Facility IN ({placeholders})"
        )

        parameters.extend(facility)

    # Assign To filter
    if assign:

        conditions.append("EncoutTask.Assigto = ?")

        parameters.append(int(assign))

    where_clause = ""

    if conditions:
        where_clause = " WHERE " + " AND ".join(conditions)

    return where_clause, parameters


# --------------------------------
# GET TASK LIST
# --------------------------------

def get_EnTaskList(
    page=1,
    search=None,
    search2=None,
    from_date=None,
    to_date=None,
    facility=None,
    status=None,
    assign=None
):

    if page < 1:
        page = 1

    offset = (page - 1) * PAGE_SIZE

    search_condition, parameters = build_task_conditions(
        search=search,
        search2=search2,
        from_date=from_date,
        to_date=to_date,
        facility=facility,
        status=status,
        assign=assign
    )

    connection = get_connection()

    try:

        cursor = connection.cursor()

        query = f"""
            SELECT
                TId,
                Acct,
                Mrn,

                v.LastName + ' ' + v.FirstName AS Patname,

                ISNULL(EncoutTask.Task, '') AS Task,
                ISNULL(Tags, '') AS Tags,
                ISNULL(Task_status, '') AS Task_status,
                ISNULL(Task_method, '') AS Task_method,
                ISNULL(Dispos, '') AS Dispos,

                ISNULL(
                    FORMAT(
                        TRY_CONVERT(DATE, Due_date, 110),
                        'MM-dd-yyyy'
                    ), ''
                ) AS Due_date,

                ISNULL(Due_time, '') AS Due_time,

                ISNULL(u1.Lname, '') + ' ' +
                ISNULL(u1.Fname, '') AS Assigto,

                ISNULL(u2.Lname, '') + ' ' +
                ISNULL(u2.Fname, '') AS Assigby,

                ISNULL(v.Facility, '') AS Facility

            FROM EncoutTask

            LEFT JOIN Umaster u1
                ON u1.Uid = EncoutTask.Assigto

            LEFT JOIN Umaster u2
                ON u2.Uid = EncoutTask.Assigby

            LEFT JOIN Visits v
                ON v.AccountNumber = EncoutTask.Acct

            {search_condition}

            ORDER BY TId DESC

            OFFSET ? ROWS
            FETCH NEXT ? ROWS ONLY
        """

        # Pagination parameters must come last
        parameters.extend([offset, PAGE_SIZE])

        cursor.execute(query, parameters)

        columns = [
            column[0] for column in cursor.description
        ]

        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

    finally:
        connection.close()


# --------------------------------
# GET TOTAL TASK COUNT
# --------------------------------

def get_available_details_count(
    search=None,
    search2=None,
    from_date=None,
    to_date=None,
    facility=None,
    status=None,
    assign=None
):

    search_condition, parameters = build_task_conditions(
        search=search,
        search2=search2,
        from_date=from_date,
        to_date=to_date,
        facility=facility,
        status=status,
        assign=assign
    )

    connection = get_connection()

    try:

        cursor = connection.cursor()

        query = f"""
            SELECT COUNT(*)

            FROM EncoutTask

            LEFT JOIN Umaster u1
                ON u1.Uid = EncoutTask.Assigto

            LEFT JOIN Umaster u2
                ON u2.Uid = EncoutTask.Assigby

            LEFT JOIN Visits v
                ON v.AccountNumber = EncoutTask.Acct

            {search_condition}
        """

        cursor.execute(query, parameters)

        return cursor.fetchone()[0]

    finally:
        connection.close()
def get_ENTask(visit):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        query = f"""
                       SELECT TId,
                    ISNULL(Task, '') AS Task,
                     ISNULL(Task_status, '') AS Task_status


                       FROM EncoutTask

                       WHERE Acct = ? 

                       ORDER BY TId DESC
                   """

        cursor.execute(query, visit)

        columns = [column[0] for column in cursor.description]

        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

    finally:
        connection.close()


