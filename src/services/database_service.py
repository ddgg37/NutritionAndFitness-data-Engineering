import duckdb
import streamlit as st

def get_db_connection(db_path):

    db_path = str(db_path)

    if (
        "db_conn" not in st.session_state
        or st.session_state.get("db_path") != db_path
    ):
        old_conn = st.session_state.get("db_conn")

        if old_conn is not None:
            old_conn.close()

        st.session_state.db_conn = duckdb.connect(
            db_path,
            read_only=False
        )

        st.session_state.db_path = db_path

    return st.session_state.db_conn