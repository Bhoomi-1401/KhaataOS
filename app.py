import asyncio
from datetime import date
from urllib.parse import quote
from notes import add_note, list_notes
import streamlit as st

from ask import ask
from extract import extract_and_resolve
from ledger import get_connection
from reminders import message
from save import add_debt, add_payment
from theme import apply_theme, header
from tools import preview_payment, advance_balance 
from trash import (delete_debt, delete_payment, restore_debt, restore_payment,
                   purge_debt, purge_payment)

st.set_page_config(page_title="Khata Assistant", page_icon="📒", layout="wide")
apply_theme()


# ---------------------------------------------------------------- database
def add_column(conn, table, col, ddl):
    cols = [r[1] for r in conn.execute(f"PRAGMA table_info({table})")]
    if col not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}")


def setup():
    conn = get_connection()
    conn.execute("CREATE TABLE IF NOT EXISTS reminders_sent (debt_id INTEGER, sent_on TEXT)")
    for table in ("debts", "payments"):
        add_column(conn, table, "deleted", "INTEGER DEFAULT 0")
        add_column(conn, table, "deleted_on", "TEXT")
        conn.execute("""CREATE TABLE IF NOT EXISTS advances (
        advance_id INTEGER PRIMARY KEY,
        customer_id INTEGER, amount REAL, kind TEXT, paid_on TEXT)""")
    conn.commit()
    conn.close()


def load_ledger():
    conn = get_connection()
    rows = conn.execute("""
        SELECT d.debt_id, c.name, d.due_date,
               d.total_amount - COALESCE(SUM(p.amount), 0) AS remaining,
               d.total_amount
        FROM debts d
        JOIN customers c ON c.customer_id = d.customer_id
        LEFT JOIN payments p ON p.debt_id = d.debt_id AND p.deleted = 0
        WHERE d.deleted = 0
        GROUP BY d.debt_id
        HAVING remaining > 0
        ORDER BY d.due_date IS NULL, d.due_date
    """).fetchall()
    sent_today = {
        r[0] for r in conn.execute(
            "SELECT debt_id FROM reminders_sent WHERE sent_on = ?",
            (date.today().isoformat(),))
    }
    conn.close()
    return rows, sent_today


def customer_history(name):
    conn = get_connection()
    debts = conn.execute("""
        SELECT d.debt_id, d.total_amount, d.due_date, COALESCE(SUM(p.amount), 0)
        FROM debts d
        JOIN customers c ON c.customer_id = d.customer_id
        LEFT JOIN payments p ON p.debt_id = d.debt_id AND p.deleted = 0
        WHERE lower(c.name) = lower(?) AND d.deleted = 0
        GROUP BY d.debt_id ORDER BY d.debt_id
    """, (name,)).fetchall()
    pays = conn.execute("""
        SELECT p.payment_date, p.amount, p.debt_id
        FROM payments p
        JOIN debts d ON d.debt_id = p.debt_id
        JOIN customers c ON c.customer_id = d.customer_id
        WHERE lower(c.name) = lower(?) AND p.deleted = 0 AND d.deleted = 0
        ORDER BY p.payment_date
    """, (name,)).fetchall()
    names = [r[0] for r in conn.execute("SELECT name FROM customers ORDER BY name")]
    conn.close()
    return debts, pays, names


# ---------------------------------------------------------------- helpers
def days_left(due):
    return None if due is None else (date.fromisoformat(due) - date.today()).days


def status(days):
    if days is None:
        return "⚪ No due date"
    if days < 0:
        return f"🔴 {-days} din late"
    if days <= 3:
        return "🟠 Due soon"
    return "🟢 On time"


def run(fn, *args):
    """Run one trash function, save, show its message, and refresh the page."""
    conn = get_connection()
    result = fn(conn, *args)
    conn.commit()
    conn.close()
    if result:
        st.session_state.flash = [result]
    st.rerun()


# ---------------------------------------------------------------- page top
setup()
rows, sent_today = load_ledger()

header()
if "flash" in st.session_state:
    for msg in st.session_state.pop("flash"):
        st.success(msg)

total = sum(r[3] for r in rows)
late = sum(1 for r in rows if (days_left(r[2]) or 0) < 0)
c1, c2, c3 = st.columns(3)
c1.metric("Total udhaar pending", f"Rs {total:g}")
c2.metric("Customers who owe", len({r[1] for r in rows}))
c3.metric("Late payments", late)

(tab_entry, tab_ledger, tab_customer, tab_remind,
 tab_entries, tab_bin, tab_ask, tab_notes) = st.tabs([
    "✍️ Naya entry", "📒 Ledger", "👤 Customer", "🔔 Reminders",
    "🗂️ Entries", "🗑️ Bin", "💬 Sawaal", "📝 Notes",
])

# ---------------------------------------------------------------- tab 1: new entry
with tab_entry:
    text = st.text_input("Type the entry in Hinglish")
    if st.button("Read entry") and text:
        with st.spinner("Reading..."):
            st.session_state.entries = extract_and_resolve(text)["entries"]

    entries = st.session_state.get("entries")
    if entries:
        with st.container(border=True):
            st.write("**Did I understand correctly?**")
            st.table(entries)

            blocked = any("UNCLEAR" in str(e) for e in entries)
            if blocked:
                st.warning("A date is unclear. Please retype the entry.")

            for i, e in enumerate(entries):
                if e["type"] != "payment":
                    adv = advance_balance(e["person"])
                    if adv > 0:
                        st.info(f"Rs {min(adv, e['amount']):g} advance is loan "
                                "mein se kat jayega.")
                    continue
                p = preview_payment(e["person"], e["amount"])
                extra = 0
                if "error" in p:
                    st.warning(p["error"])
                    blocked = True
                elif p["case"] == "restore_first":
                    st.warning(f"Rs {p['binned_unpaid']:g} ka udhaar Bin mein hai. "
                               "Pehle restore kijiye.")
                    blocked = True
                elif p["case"] == "pay_debt":
                    st.info(f"Rs {p['goes_to_debt']:g} udhaar mein jayega, "
                            f"Rs {p['left_after']:g} baaki rahega.")
                    extra = p["extra"]
                else:
                    extra = e["amount"]

                if extra > 0:
                    e["extra_kind"] = st.radio(
                        f"Rs {extra:g} extra hai. Kya maanein?",
                        ["advance", "bonus"], index=None,
                        key=f"kind_{i}_{e['person']}_{extra}")
                    if e["extra_kind"] is None:
                        blocked = True

            col_a, col_b = st.columns(2)
            if not blocked and col_a.button("✅ Confirm and save"):
                conn = get_connection()
                results = []
                for e in entries:
                    action = add_payment if e["type"] == "payment" else add_debt
                    results.append(action(conn, e))
                conn.commit()
                conn.close()
                del st.session_state.entries
                st.session_state.flash = results
                st.rerun()
            if col_b.button("❌ Cancel"):
                del st.session_state.entries
                st.rerun()
# ---------------------------------------------------------------- tab 2: ledger
with tab_ledger:
    if rows:
        st.dataframe(
            [
                {
                    "Customer": r[1],
                    "Pending (Rs)": r[3],
                    "Paid so far": round((r[4] - r[3]) / r[4] * 100),
                    "Due date": r[2] or "-",
                    "Status": status(days_left(r[2])),
                }
                for r in rows
            ],
            column_config={
                "Paid so far": st.column_config.ProgressColumn(
                    "Paid so far", format="%d%%", min_value=0, max_value=100
                ),
            },
            width="stretch",
            hide_index=True,
        )
    else:
        st.info("No pending udhaar. 🎉")

# ---------------------------------------------------------------- tab 3: customer page
with tab_customer:
    _, _, all_names = customer_history("")
    if all_names:
        pick = st.selectbox("Customer chunein", all_names)
        debts, pays, _ = customer_history(pick)
        owed = sum(d[1] - d[3] for d in debts)
        st.metric(f"{pick} ka baaki", f"Rs {owed:g}")
        st.write("**Udhaar**")
        st.dataframe(
            [{"Debt #": d[0], "Total": d[1], "Due": d[2] or "-",
              "Paid": d[3], "Baaki": d[1] - d[3]} for d in debts],
            width="stretch", hide_index=True,
        )
        st.write("**Payments**")
        if pays:
            st.dataframe(
                [{"Date": p[0], "Amount": p[1], "Debt #": p[2]} for p in pays],
                width="stretch", hide_index=True,
            )
        else:
            st.caption("Abhi tak koi payment nahi.")
        conn = get_connection()
        extras = conn.execute("""
            SELECT a.paid_on, a.amount, a.kind
            FROM advances a
            JOIN customers c ON c.customer_id = a.customer_id
            WHERE lower(c.name) = lower(?)
            ORDER BY a.paid_on
        """, (pick,)).fetchall()
        conn.close()

        if extras:
            st.write("**Advance / Bonus**")
            st.dataframe(
                [{"Date": x[0], "Amount": x[1], "Type": x[2]} for x in extras],
                width="stretch", hide_index=True,
            )
    else:
        st.info("No customers yet.")

# ---------------------------------------------------------------- tab 4: reminders
with tab_remind:
    shown = 0
    for debt_id, name, due, remaining, _total in rows:
        if due is None or debt_id in sent_today:
            continue
        text_msg = message(name, remaining, due, date.today())
        if not text_msg:
            continue
        shown += 1
        with st.container(border=True):
            if days_left(due) < 0:
                st.error(text_msg)
            else:
                st.warning(text_msg)
            b1, b2 = st.columns(2)
            b1.link_button("📲 WhatsApp pe bhejein",
                           "https://wa.me/?text=" + quote(text_msg))
            if b2.button("Mark as sent", key=f"sent_{debt_id}"):
                conn = get_connection()
                conn.execute(
                    "INSERT INTO reminders_sent (debt_id, sent_on) VALUES (?, ?)",
                    (debt_id, date.today().isoformat()))
                conn.commit()
                conn.close()
                st.rerun()
    if shown == 0:
        st.caption("No reminders to send today.")

# ---------------------------------------------------------------- tab 5: all entries
with tab_entries:
    pending = st.session_state.get("confirm_del")
    if pending:
        kind, rid, label = pending
        with st.container(border=True):
            st.warning(f"Bin mein bhejein? {label}")
            a, b = st.columns(2)
            if a.button("Haan, bin mein bhejo", key="yes_del"):
                del st.session_state.confirm_del
                run(delete_debt if kind == "debt" else delete_payment, rid)
            if b.button("Nahi", key="no_del"):
                del st.session_state.confirm_del
                st.rerun()

    conn = get_connection()
    all_debts = conn.execute("""
        SELECT d.debt_id, c.name, d.total_amount, d.due_date
        FROM debts d JOIN customers c ON c.customer_id = d.customer_id
        WHERE d.deleted = 0 ORDER BY d.debt_id DESC""").fetchall()
    all_pays = conn.execute("""
        SELECT p.rowid, c.name, p.amount, p.payment_date
        FROM payments p
        JOIN debts d ON d.debt_id = p.debt_id
        JOIN customers c ON c.customer_id = d.customer_id
        WHERE p.deleted = 0 AND d.deleted = 0 ORDER BY p.payment_date DESC""").fetchall()
    conn.close()

    st.write("**Udhaar**")
    for debt_id, name, amount, due in all_debts:
        e1, e2 = st.columns([6, 1])
        e1.write(f"{name} · Rs {amount:g} · due {due or '-'}")
        if e2.button("🗑️", key=f"dd_{debt_id}"):
            st.session_state.confirm_del = ("debt", debt_id, f"{name}, udhaar Rs {amount:g}")
            st.rerun()

    st.write("**Payments**")
    for pid, name, amount, paid_on in all_pays:
        e1, e2 = st.columns([6, 1])
        e1.write(f"{name} · Rs {amount:g} diye · {paid_on}")
        if e2.button("🗑️", key=f"dp_{pid}"):
            st.session_state.confirm_del = ("payment", pid, f"{name}, payment Rs {amount:g}")
            st.rerun()

# ---------------------------------------------------------------- tab 6: bin
with tab_bin:
    pending = st.session_state.get("confirm_purge")
    if pending:
        kind, rid, label = pending
        with st.container(border=True):
            st.error(f"Hamesha ke liye delete? {label}. Yeh wapas nahi aayega.")
            a, b = st.columns(2)
            if a.button("Haan, permanently delete", key="yes_purge"):
                del st.session_state.confirm_purge
                run(purge_debt if kind == "debt" else purge_payment, rid)
            if b.button("Nahi", key="no_purge"):
                del st.session_state.confirm_purge
                st.rerun()

    conn = get_connection()
    bin_debts = conn.execute("""
        SELECT d.debt_id, c.name, d.total_amount, d.deleted_on,
               (SELECT COUNT(*) FROM payments p WHERE p.debt_id = d.debt_id)
        FROM debts d JOIN customers c ON c.customer_id = d.customer_id
        WHERE d.deleted = 1 ORDER BY d.deleted_on DESC""").fetchall()
    bin_pays = conn.execute("""
        SELECT p.rowid, c.name, p.amount, p.deleted_on
        FROM payments p
        JOIN debts d ON d.debt_id = p.debt_id
        JOIN customers c ON c.customer_id = d.customer_id
        WHERE p.deleted = 1 AND d.deleted = 0 ORDER BY p.deleted_on DESC""").fetchall()
    conn.close()

    if not bin_debts and not bin_pays:
        st.info("Bin khali hai. 🧹")

    for debt_id, name, amount, when, n_pay in bin_debts:
        b1, b2, b3 = st.columns([5, 1.3, 1.5])
        b1.write(f"{name} · udhaar Rs {amount:g} · {n_pay} payments saath mein · {when}")
        if b2.button("↩️ Restore", key=f"rd_{debt_id}"):
            run(restore_debt, debt_id)
        if b3.button("❌ Forever", key=f"pd_{debt_id}"):
            st.session_state.confirm_purge = (
                "debt", debt_id, f"{name}, udhaar Rs {amount:g} aur uski payments")
            st.rerun()

    for pid, name, amount, when in bin_pays:
        b1, b2, b3 = st.columns([5, 1.3, 1.5])
        b1.write(f"{name} · payment Rs {amount:g} · {when}")
        if b2.button("↩️ Restore", key=f"rp_{pid}"):
            run(restore_payment, pid)
        if b3.button("❌ Forever", key=f"pp_{pid}"):
            st.session_state.confirm_purge = ("payment", pid, f"{name}, payment Rs {amount:g}")
            st.rerun()

# ---------------------------------------------------------------- tab 7: questions
with tab_ask:
    q = st.text_input("Sawaal poochiye (jaise: kiska late hai?)", key="q_box")
    if st.button("Poochho") and q:
        with st.spinner("Soch raha hai..."):
            answer, log = asyncio.run(ask(q))
        st.info(answer)
        st.caption("Tools used: " + (", ".join(log) or "none"))


        # ---------------------------------------------------------------- tab 8: notes
with tab_notes:
    _, _, all_names = customer_history("")
    if all_names:
        pick = st.selectbox("Customer chunein", all_names, key="notes_customer")
        conn = get_connection()
        row = conn.execute(
            "SELECT customer_id FROM customers WHERE lower(name) = lower(?)",
            (pick,)).fetchone()
        conn.close()
        cid = row[0]

        new_note = st.text_area("Naya note", key="note_box")
        if st.button("Note save karo") and new_note.strip():
            with st.spinner("Save ho raha hai..."):
                result = add_note(cid, new_note)
            if result["saved"]:
                st.success("Note save ho gaya.")
            else:
                st.session_state.dup_note = (cid, new_note, result["similar"])

        pending = st.session_state.get("dup_note")
        if pending and pending[0] == cid:
            with st.container(border=True):
                st.warning(f"Aisa hi note pehle se hai: \"{pending[2]}\"")
                a, b = st.columns(2)
                if a.button("Phir bhi save karo", key="dup_yes"):
                    add_note(cid, pending[1], force=True)
                    del st.session_state.dup_note
                    st.rerun()
                if b.button("Nahi, rehne do", key="dup_no"):
                    del st.session_state.dup_note
                    st.rerun()

        st.write("**Saved notes**")
        notes = list_notes(cid)
        if notes:
            for created, txt in notes:
                st.write(f"{created[:10]} · {txt}")
        else:
            st.caption("Abhi tak koi note nahi.")
    else:
        st.info("No customers yet.")