from database.connection import get_connection


def list_providers():
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT u.Uid, u.Uname, u.Fname, u.Lname, u.Hphone, u.Mphone,
                   pi.Spety
            FROM dbo.Umaster AS u
            OUTER APPLY (
                SELECT TOP (1) p.Spety
                FROM dbo.PractInfo AS p
                WHERE p.Uid = u.Uid
                ORDER BY p.PrId DESC
            ) AS pi
            WHERE u.Utype = 'Provider'
              AND ISNULL(u.IsActive, 'Y') = 'Y'
            ORDER BY u.Lname, u.Fname, u.Uname
        """)
        cols = [c[0] for c in cursor.description]
        return [dict(zip(cols, row)) for row in cursor.fetchall()]
    finally:
        connection.close()

def get_provider_specialty(provider_uid):
    """Get the current specialty for a provider using the provider's Umaster Uid."""
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT TOP (1) ISNULL(Spety, '')
            FROM dbo.PractInfo
            WHERE Uid = ?
            ORDER BY PrId DESC
        """, (provider_uid,))
        row = cursor.fetchone()
        return row[0] if row else ''
    finally:
        connection.close()


def list_provider_addresses(provider_uid):
    """Return every active practice address assigned to this provider user.

    Provider maintenance stores AddPract.Uid as the provider's Umaster.Uid.
    Use that same relationship here so addresses from another provider are
    never mixed into this dropdown.
    """
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT PAdId, pr_Loc, pr_Addres, pr_city, pr_state,
                   pr_zip, pr_phone, pr_fax
            FROM dbo.AddPract
            WHERE Uid = ?
              AND IsActive = 'Y'
            ORDER BY PAdId
        """, (provider_uid,))
        columns = [c[0] for c in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
    finally:
        connection.close()


def provider_address_belongs_to_provider(provider_uid, pad_id):
    """Validate that the selected active address belongs to this provider."""
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT COUNT(1)
            FROM dbo.AddPract
            WHERE Uid = ?
              AND PAdId = ?
              AND IsActive = 'Y'
        """, (provider_uid, pad_id))
        return cursor.fetchone()[0] > 0
    finally:
        connection.close()


def list_appointments(acct=None, include_archived=False):
    # Appmnt has no archive column; return all rows until an archive field is added.
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT a.AId, a.Acct, a.Mrn, a.ReType, a.PrId, a.PAdId, a.Speciality, a.App_add,
                   a.App_date, a.App_time, a.App_status, a.App_instr,
                   a.Est_phOffice, a.Pron_inDisch, a.Prov_inNet,
                   a.Prov_RestIns, a.Prov_chpat, a.Prov_AssIns,
                   a.Prov_Aval, a.Prov_FarHosp, a.Prov_ChPcp, a.Pro_Slreasn, a.Prov_selctn,
                   u.Uname AS ProviderUsername,
                   LTRIM(RTRIM(CONCAT(ISNULL(u.Fname, ''), ' ', ISNULL(u.Lname, '')))) AS ProviderName,
                   u.Utype AS ProviderType, u.Hphone, u.Mphone
            FROM dbo.Appmnt a
            LEFT JOIN dbo.Umaster u ON u.Uid = a.PrId
            WHERE a.Mrn in (select distinct MedicalRecordNumber from Visits v where ? IS NULL OR v.AccountNumber= ?)
            ORDER BY a.App_date DESC, a.AId DESC
        """, (acct, acct))
        cols = [c[0] for c in cursor.description]
        return [dict(zip(cols, row)) for row in cursor.fetchall()]
    finally:
        connection.close()

def get_appointment(aid):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT AId, Acct, Mrn, ReType, PrId, PAdId, Speciality, App_add, App_date, App_time,
                   App_status, App_instr, Est_phOffice, Pron_inDisch,
                   Prov_inNet, Prov_RestIns, Prov_chpat, Prov_AssIns,
                   Prov_Aval, Prov_FarHosp, Prov_ChPcp, Pro_Slreasn, Prov_selctn
            FROM dbo.Appmnt WHERE AId = ?
        """, (aid,))
        row = cursor.fetchone()
        if not row:
            return None
        return dict(zip([c[0] for c in cursor.description], row))
    finally:
        connection.close()


def save_appointment(data, user_id=None, aid=None):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        print("speciality is", data['speciality'])
        values = (
            data['acct'], data['mrn'], data['record_type'], data['provider_id'], data['pad_id'],
            data['speciality'], data['address'], data['date'], data['time'], data['status'],
            data['instructions'], data['established'], data['discharge'],
            data['in_network'], data['restricted_insurance'], data['chosen_patient'],
            data['assigned_insurance'], data['availability'], data['far_hospital'],
            data['chosen_pcp'], data['selection_notes'], data['provider_selection']
        )
        if aid is None:
            cursor.execute("""
                INSERT INTO dbo.Appmnt (
                    Acct, Mrn, ReType, PrId, PAdId, Speciality, App_add, App_date, App_time,
                    App_status, App_instr, Est_phOffice, Pron_inDisch,
                    Prov_inNet, Prov_RestIns, Prov_chpat, Prov_AssIns,
                    Prov_Aval, Prov_FarHosp, Prov_ChPcp, Pro_Slreasn, Prov_selctn,
                    CreateBy, CreateDt
                ) VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, GETDATE()
                )
            """, values + (user_id,))
        else:
            cursor.execute("""
                UPDATE dbo.Appmnt SET
                    Acct=?, Mrn=?, ReType=?, PrId=?, PAdId=?, Speciality=?, App_add=?, App_date=?,
                    App_time=?, App_status=?, App_instr=?, Est_phOffice=?,
                    Pron_inDisch=?, Prov_inNet=?, Prov_RestIns=?, Prov_chpat=?,
                    Prov_AssIns=?, Prov_Aval=?, Prov_FarHosp=?, Prov_ChPcp=?,
                    Pro_Slreasn=?, Prov_selctn=?, ModifyBy=?, ModifyDt=GETDATE()
                WHERE AId=?
            """, values + (user_id, aid))
            if cursor.rowcount == 0:
                raise ValueError('Appointment not found.')
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()