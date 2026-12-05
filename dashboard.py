"""Independent live dashboard. Run: streamlit run dashboard.py"""
import math

import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Firewall Monitor", page_icon="🛡️", layout="wide")
st.title("🛡️ Firewall Action Monitor")
st.caption("Live model predictions • Educational demo • Not a real network firewall")
api_url = st.sidebar.text_input("API address", "http://127.0.0.1:8000").rstrip("/")
live = st.sidebar.checkbox("Live refresh (every 2 seconds)", value=True)


def get_data(path, **params):
    response = requests.get(api_url + path, params=params, timeout=5)
    response.raise_for_status()
    return response.json()


def show_logs(group, title, key):
    st.subheader(title)
    page_size = 50
    # Obtain the first page to know the current number of available records.
    first_page = get_data("/logs", group=group, page=1, limit=page_size)
    pages = max(1, math.ceil(first_page["total"] / page_size))
    page = st.number_input("Page (newest first)", min_value=1, max_value=pages,
                           step=1, key=f"page_{key}")
    result = first_page if page == 1 else get_data("/logs", group=group, page=page, limit=page_size)
    st.caption(f"{result['total']:,} records • Page {page} of {pages} • Scroll horizontally for all 11 features")
    if not result["records"]:
        st.info("No matching requests yet. Start Locust to send traffic.")
        return
    rows = []
    for record in result["records"]:
        features = record.pop("features")
        rows.append({**record, **features})
    table = pd.DataFrame(rows)
    st.dataframe(table, use_container_width=True, hide_index=True)
    st.download_button("Download this page as CSV", table.to_csv(index=False),
                       file_name=f"{key}_page_{page}.csv", mime="text/csv", key=f"download_{key}")


@st.fragment(run_every="2s" if live else None)
def monitor():
    if not live:
        st.button("Refresh now")
    try:
        stats = get_data("/stats")
        counts = stats["counts"]
        a, b, c, d = st.columns(4)
        a.metric("Total requests", f"{stats['total']:,}")
        b.metric("Allowed", f"{counts['allow']:,}")
        c.metric("Denied", f"{counts['deny']:,}")
        d.metric("Dropped", f"{counts['drop']:,}")
        st.bar_chart(pd.DataFrame({"Requests": counts}))
        if stats["labeled"]:
            st.caption(f"Demo agreement with dataset labels: {stats['correct'] / stats['labeled']:.2%} "
                       f"({stats['correct']:,}/{stats['labeled']:,} labeled requests). "
                       "Repeated load-test samples are not a new independent test set.")
        allowed, rejected = st.tabs(["Allowed requests", "Rejected requests (Deny / Drop)"])
        with allowed:
            show_logs("allow", "Allowed connections", "allowed")
        with rejected:
            group = st.selectbox("Action", ["rejected", "deny", "drop"],
                                 format_func=lambda x: {"rejected": "All rejected", "deny": "Deny", "drop": "Drop"}[x])
            show_logs(group, "Rejected connections", f"rejected_{group}")
    except (requests.RequestException, ValueError) as error:
        st.error(f"Cannot read the Firewall API. Start app.py and check its address. ({error})")


monitor()
