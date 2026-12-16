import html
import asyncio
from ask import ask
from datetime import date
from urllib.parse import quote
import streamlit as st
from extract import extract_and_resolve
from ledger import get_connection
from reminders import message
from save import add_debt, add_payment
from theme import apply_theme, header
from trash import (
    delete_debt,
    delete_payment,
    purge_debt,
    purge_payment,
    restore_debt,
    restore_payment,
)

st.set_page_config(page_title="Khata Assistant", page_icon="📒", layout="wide")
apply_theme()


def setup():
    conn = get_connection()
    conn.execute("CREATE TABLE IF NOT EXISTS reminders_sent (debt_id INTEGER, sent_on TEXT)")
    for table in ("debts", "payments"):
        cols = {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}
        if "deleted" not in cols:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN deleted INTEGER NOT NULL DEFAULT 0")
        if "deleted_on" not in cols:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN deleted_on TEXT")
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
        SELECT d.debt_id, d.total_amount, d.due_date,
               COALESCE(SUM(p.amount), 0)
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


def row_theme_class(days):
    if days is None:
        return "row-none"
    if days < 0:
        return "row-late"
    if days <= 3:
        return "row-soon"
    return "row-ontime"


def run(fn, *args):
    conn = get_connection()
    result = fn(conn, *args)
    conn.commit()
    conn.close()
    if result:
        st.session_state.flash = [result]
    st.rerun()


setup()
rows, sent_today = load_ledger()

header()
if "flash" in st.session_state:
    for msg in st.session_state.pop("flash"):
        st.success(msg)

# summary cards on top
total = sum(r[3] for r in rows)
late = sum(1 for r in rows if (days_left(r[2]) or 0) < 0)
c1, c2, c3 = st.columns(3)
c1.metric("Total udhaar pending", f"Rs {total:g}")
c2.metric("Customers who owe", len({r[1] for r in rows}))
c3.metric("Late payments", late)

tab_entry, tab_ledger, tab_customer, tab_remind, tab_entries, tab_bin = st.tabs(
    ["✍️ New entry", "📒 Ledger", "👤 Customer", "🔔 Reminders", "✏️ Entries", "🗑️ Bin"]
)

# ---------- tab 1: new entry ----------
with tab_entry:
    text = st.text_input(
        "Type the entry in Hinglish",
        placeholder="e.g. Ramesh ne 500 liye aaj, Friday tak dega",
    )
    if st.button("🔍 Read entry", type="primary", width="stretch") and text:
        with st.spinner("Reading..."):
            st.session_state.entries = extract_and_resolve(text)["entries"]

    entries = st.session_state.get("entries")
    if entries:
        with st.container(border=True):
            st.markdown("**Did I understand correctly?**")
            for e in entries:
                is_pay = e.get("type") == "payment"
                kind_label = "💵 Payment received" if is_pay else "📒 New udhaar"
                person = html.escape(str(e.get("person") or "-").title())
                amount = e.get("amount", 0)
                taken_on = html.escape(str(e.get("taken_on") or "-"))
                due_on = html.escape(str(e.get("due") or "-"))
                st.html(
                    f'<div class="entry-item">'
                    f'<div class="entry-item-title">{kind_label} — {person}: Rs {amount:g}</div>'
                    f'<div class="entry-item-meta">Date: {taken_on} &nbsp;|&nbsp; Due: {due_on}</div>'
                    f'</div>'
                )

            if any("UNCLEAR" in str(e) for e in entries):
                st.warning("A date is unclear. Please retype the entry.")
            else:
                col_a, col_b = st.columns(2)
                if col_a.button("✅ Confirm and save", type="primary", width="stretch"):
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
                if col_b.button("❌ Cancel", type="secondary", width="stretch"):
                    del st.session_state.entries
                    st.rerun()

# ---------- tab 2: ledger ----------
with tab_ledger:
    if rows:
        st.html(
            '<div class="ledger-legend">'
            '<span class="legend-pill legend-ontime">🟢 On time</span>'
            '<span class="legend-pill legend-soon">🟠 Due soon</span>'
            '<span class="legend-pill legend-late">🔴 Late</span>'
            '<span class="legend-pill legend-none">⚪ No due date</span>'
            '</div>'
        )
        body_rows = []
        for r in rows:
            days = days_left(r[2])
            cls = row_theme_class(days)
            pct = round((r[4] - r[3]) / r[4] * 100) if r[4] else 0
            pct = max(0, min(100, pct))
            cust_html = html.escape(str(r[1]))
            due_html = html.escape(str(r[2] or "-"))
            status_html = html.escape(status(days))
            body_rows.append(
                f'<tr class="{cls}">'
                f'<td data-label="Customer"><span class="khata-customer">{cust_html}</span></td>'
                f'<td data-label="Pending"><span class="khata-amount">Rs {r[3]:g}</span></td>'
                f'<td data-label="Paid so far">'
                f'<div class="khata-prog-wrap">'
                f'<div class="khata-prog-track"><div class="khata-prog-fill" style="width: {pct}%"></div></div>'
                f'<span class="khata-prog-pct">{pct}%</span>'
                f'</div>'
                f'</td>'
                f'<td data-label="Due date">{due_html}</td>'
                f'<td data-label="Status"><span class="status-badge">{status_html}</span></td>'
                f'</tr>'
            )
        st.html(
            '<div class="khata-table-wrap">'
            '<table class="khata-ledger">'
            '<thead><tr>'
            '<th>Customer</th>'
            '<th>Pending (Rs)</th>'
            '<th>Paid so far</th>'
            '<th>Due date</th>'
            '<th>Status</th>'
            '</tr></thead>'
            f'<tbody>{"".join(body_rows)}</tbody>'
            '</table>'
            '</div>'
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
        days = days_left(due)
        is_late = (days is not None and days < 0)
        msg_cls = "is-late" if is_late else "is-soon"
        badge_cls = "row-late" if is_late else "row-soon"
        with st.container(border=True):
            st.html(
                f'<div class="reminder-head {badge_cls}">'
                f'<span class="reminder-name">{html.escape(str(name))}</span>'
                f'<div class="reminder-meta">'
                f'<span class="reminder-amt">Rs {remaining:g}</span>'
                f'<span class="status-badge">{html.escape(status(days))}</span>'
                f'</div>'
                f'</div>'
                f'<div class="reminder-msg {msg_cls}">{html.escape(text_msg)}</div>'
            )
            b1, b2 = st.columns(2)
            b1.link_button(
                "📲 WhatsApp pe bhejein",
                "https://wa.me/?text=" + quote(text_msg),
                width="stretch",
            )
            if b2.button("✅ Mark as sent", key=f"sent_{debt_id}", type="secondary", width="stretch"):
                conn = get_connection()
                conn.execute(
                    "INSERT INTO reminders_sent (debt_id, sent_on) VALUES (?, ?)",
                    (debt_id, date.today().isoformat()))
                conn.commit()
                conn.close()
                st.rerun()
    if shown == 0:
        st.caption("No reminders to send today.")

# ---------- tab 5: entries ----------
with tab_entries:
    pending = st.session_state.get("confirm_del")
    if pending:
        kind, rid, label = pending
        with st.container(border=True):
            st.warning(f"Bin mein bhejein? {label}")
            a, b = st.columns(2)
            if a.button("Haan, bin mein bhejo", key="yes_del", type="primary", width="stretch"):
                del st.session_state.confirm_del
                run(delete_debt if kind == "debt" else delete_payment, rid)
            if b.button("Nahi", key="no_del", type="secondary", width="stretch"):
                del st.session_state.confirm_del
                st.rerun()

    conn = get_connection()
    debts = conn.execute("""
        SELECT d.debt_id, c.name, d.total_amount, d.due_date
        FROM debts d JOIN customers c ON c.customer_id = d.customer_id
        WHERE d.deleted = 0 ORDER BY d.debt_id DESC""").fetchall()
    pays = conn.execute("""
        SELECT p.rowid, c.name, p.amount, p.payment_date
        FROM payments p
        JOIN debts d ON d.debt_id = p.debt_id
        JOIN customers c ON c.customer_id = d.customer_id
        WHERE p.deleted = 0 AND d.deleted = 0 ORDER BY p.payment_date DESC""").fetchall()
    conn.close()

    st.write("**Udhaar**")
    for debt_id, name, amount, due in debts:
        c1, c2 = st.columns([6, 1])
        c1.write(f"{name} · Rs {amount:g} · due {due or '-'}")
        if c2.button("🗑️", key=f"dd_{debt_id}", width="stretch"):
            st.session_state.confirm_del = ("debt", debt_id, f"{name}, udhaar Rs {amount:g}")
            st.rerun()

    st.write("**Payments**")
    for pid, name, amount, paid_on in pays:
        c1, c2 = st.columns([6, 1])
        c1.write(f"{name} · Rs {amount:g} diye · {paid_on}")
        if c2.button("🗑️", key=f"dp_{pid}", width="stretch"):
            st.session_state.confirm_del = ("payment", pid, f"{name}, payment Rs {amount:g}")
            st.rerun()

# ---------- tab 6: bin ----------
with tab_bin:
    pending = st.session_state.get("confirm_purge")
    if pending:
        kind, rid, label = pending
        with st.container(border=True):
            st.error(f"Hamesha ke liye delete? {label}. Yeh wapas nahi aayega.")
            a, b = st.columns(2)
            if a.button("Haan, permanently delete", key="yes_purge", type="primary", width="stretch"):
                del st.session_state.confirm_purge
                run(purge_debt if kind == "debt" else purge_payment, rid)
            if b.button("Nahi", key="no_purge", type="secondary", width="stretch"):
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
        c1, c2, c3 = st.columns([5, 1.3, 1.5])
        c1.write(f"{name} · udhaar Rs {amount:g} · {n_pay} payments saath mein · {when}")
        if c2.button("↩️ Restore", key=f"rd_{debt_id}", width="stretch"):
            run(restore_debt, debt_id)
        if c3.button("❌ Forever", key=f"pd_{debt_id}", width="stretch"):
            st.session_state.confirm_purge = ("debt", debt_id, f"{name}, udhaar Rs {amount:g} aur uski payments")
            st.rerun()

    for pid, name, amount, when in bin_pays:
        c1, c2, c3 = st.columns([5, 1.3, 1.5])
        c1.write(f"{name} · payment Rs {amount:g} · {when}")
        if c2.button("↩️ Restore", key=f"rp_{pid}", width="stretch"):
            run(restore_payment, pid)
        if c3.button("❌ Forever", key=f"pp_{pid}", width="stretch"):
            st.session_state.confirm_purge = ("payment", pid, f"{name}, payment Rs {amount:g}")
            st.rerun()
