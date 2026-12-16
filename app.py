import streamlit as st
from datetime import date
from urllib.parse import quote
from extract import extract_and_resolve
from ledger import get_connection
from save import add_debt, add_payment
from reminders import message
from theme import apply_theme, header

st.set_page_config(page_title="Khata Assistant", page_icon="📒", layout="wide")
apply_theme()


def setup():
    conn = get_connection()
    conn.execute("CREATE TABLE IF NOT EXISTS reminders_sent (debt_id INTEGER, sent_on TEXT)")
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
        LEFT JOIN payments p ON p.debt_id = d.debt_id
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
        SELECT d.debt_id, d.total_amount, d.due_date,
               COALESCE(SUM(p.amount), 0)
        FROM debts d
        JOIN customers c ON c.customer_id = d.customer_id
        LEFT JOIN payments p ON p.debt_id = d.debt_id
        WHERE lower(c.name) = lower(?)
        GROUP BY d.debt_id ORDER BY d.debt_id
    """, (name,)).fetchall()
    pays = conn.execute("""
        SELECT p.payment_date, p.amount, p.debt_id
        FROM payments p
        JOIN debts d ON d.debt_id = p.debt_id
        JOIN customers c ON c.customer_id = d.customer_id
        WHERE lower(c.name) = lower(?)
        ORDER BY p.payment_date
    """, (name,)).fetchall()
    names = [r[0] for r in conn.execute("SELECT name FROM customers ORDER BY name")]
    conn.close()
    return debts, pays, names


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


setup()
rows, sent_today = load_ledger()

header()
if "flash" in st.session_state:
    for msg in st.session_state.pop("flash"):
        st.success(msg)

# summary cards
total = sum(r[3] for r in rows)
late = sum(1 for r in rows if (days_left(r[2]) or 0) < 0)
c1, c2, c3 = st.columns(3)
c1.metric("Total udhaar pending", f"Rs {total:g}")
c2.metric("Customers who owe", len({r[1] for r in rows}))
c3.metric("Late payments", late)

tab_entry, tab_ledger, tab_customer, tab_remind = st.tabs(
    ["✍️ Naya entry", "📒 Ledger", "👤 Customer", "🔔 Reminders"]
)

# ---------- tab 1: new entry ----------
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
            if any("UNCLEAR" in str(e) for e in entries):
                st.warning("A date is unclear. Please retype the entry.")
            else:
                col_a, col_b = st.columns(2)
                if col_a.button("✅ Confirm and save"):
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

# ---------- tab 2: ledger ----------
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
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No pending udhaar. 🎉")

# ---------- tab 3: customer page ----------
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
            use_container_width=True, hide_index=True,
        )
        st.write("**Payments**")
        if pays:
            st.dataframe(
                [{"Date": p[0], "Amount": p[1], "Debt #": p[2]} for p in pays],
                use_container_width=True, hide_index=True,
            )
        else:
            st.caption("Abhi tak koi payment nahi.")
    else:
        st.info("No customers yet.")

# ---------- tab 4: reminders ----------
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