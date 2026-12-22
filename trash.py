from datetime import datetime

def _now():
    return datetime.now().isoformat(timespec="seconds")

def delete_debt(conn, debt_id):
    t = _now()
    conn.execute("UPDATE debts SET deleted=1, deleted_on=? WHERE debt_id=?", (t, debt_id))
    # take only payments that are still active, with the same timestamp
    conn.execute("UPDATE payments SET deleted=1, deleted_on=? WHERE debt_id=? AND deleted=0",
                 (t, debt_id))

def delete_payment(conn, pid):
    conn.execute("UPDATE payments SET deleted=1, deleted_on=? WHERE payment_id=?", (_now(), pid))

def restore_debt(conn, debt_id):
    t = conn.execute("SELECT deleted_on FROM debts WHERE debt_id=?", (debt_id,)).fetchone()[0]
    conn.execute("UPDATE debts SET deleted=0, deleted_on=NULL WHERE debt_id=?", (debt_id,))
    # only the payments that went to the bin together with this debt
    conn.execute("UPDATE payments SET deleted=0, deleted_on=NULL WHERE debt_id=? AND deleted_on=?",
                 (debt_id, t))
    return "Restored."

def restore_payment(conn, pid):
    row = conn.execute(
        "SELECT d.deleted FROM payments p JOIN debts d ON d.debt_id = p.debt_id WHERE p.payment_id=?",
        (pid,)).fetchone()
    if row and row[0] == 1:
        return "Pehle iska udhaar restore kijiye."
    conn.execute("UPDATE payments SET deleted=0, deleted_on=NULL WHERE payment_id=?", (pid,))
    return "Restored."

def purge_debt(conn, debt_id):          # permanent
    conn.execute("DELETE FROM payments WHERE debt_id=?", (debt_id,))
    conn.execute("DELETE FROM debts WHERE debt_id=?", (debt_id,))

def purge_payment(conn, pid):           # permanent
    conn.execute("DELETE FROM payments WHERE payment_id=?", (pid,))