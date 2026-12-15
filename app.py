import streamlit as st
from extract import extract_and_resolve
from ledger import get_connection
from save import add_debt, add_payment
from reminders import pending_debts, message
from datetime import date

st.title("Khata Assistant")

text = st.text_input("Type the entry in Hinglish")
if st.button("Read entry") and text:
    with st.spinner("Reading..."):
        st.session_state.entries = extract_and_resolve(text)["entries"]

entries = st.session_state.get("entries")
if entries:
    st.table(entries)
    if any("UNCLEAR" in str(e) for e in entries):
        st.warning("A date is unclear. Please retype the entry.")
    elif st.button("Confirm and save"):
        conn = get_connection()
        for e in entries:
            action = add_payment if e["type"] == "payment" else add_debt
            st.info(action(conn, e))
        conn.commit()
        conn.close()
        del st.session_state.entries   # stops saving twice

st.header("Reminders")
for name, due, remaining in pending_debts():
    reminder = message(name, remaining, due, date.today())
    if reminder:
        st.code(reminder, language=None)