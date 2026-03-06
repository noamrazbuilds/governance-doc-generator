"""Document Repository page - browse, filter, and manage documents."""

import pandas as pd
import streamlit as st

from gdg_frontend.app import API_BASE_URL, api_request

st.set_page_config(page_title="Document Repository", page_icon="📁", layout="wide")
st.title("Document Repository")

# --- Filter bar ---
col1, col2, col3 = st.columns(3)

DOC_TYPE_OPTIONS = {
    "All": None,
    "Board Resolution": "board_resolution",
    "Written Consent": "written_consent",
    "Meeting Minutes": "meeting_minutes",
    "Officer Letter": "officer_letter",
    "Stock Option Grant": "stock_option_grant",
    "Compliance Certification": "compliance_certification",
}
STATUS_OPTIONS = {"All": None, "Draft": "draft", "Approved": "approved", "Executed": "executed"}

filter_type = col1.selectbox("Document Type", list(DOC_TYPE_OPTIONS.keys()), key="repo_type")
filter_entity = col2.text_input("Entity Name", key="repo_entity")
filter_status = col3.selectbox("Status", list(STATUS_OPTIONS.keys()), key="repo_status")

# --- Fetch documents ---
params: dict = {}
if DOC_TYPE_OPTIONS[filter_type]:
    params["document_type"] = DOC_TYPE_OPTIONS[filter_type]
if filter_entity:
    params["entity_name"] = filter_entity
if STATUS_OPTIONS[filter_status]:
    params["status"] = STATUS_OPTIONS[filter_status]

try:
    resp = api_request("GET", "/api/repository/", params=params)
    data = resp.json()
except Exception as exc:
    st.error(f"Failed to load documents: {exc}")
    st.stop()

documents = data.get("documents", [])
total = data.get("total", 0)

st.markdown(f"**{total}** document(s) found.")

if not documents:
    st.info("No documents match the current filters.")
    st.stop()

# --- Document table ---
rows = []
for doc in documents:
    rows.append({
        "Title": doc["title"],
        "Type": doc["document_type"].replace("_", " ").title(),
        "Entity": doc["entity_name"],
        "Date": doc["created_at"][:10],
        "Status": doc["status"].title(),
        "ID": doc["id"],
    })

df = pd.DataFrame(rows)
st.dataframe(
    df[["Title", "Type", "Entity", "Date", "Status"]],
    use_container_width=True,
    hide_index=True,
)

# --- Document details ---
st.markdown("---")
st.subheader("Document Details")

doc_ids = {f"{doc['title']} ({doc['id'][:8]}...)": doc["id"] for doc in documents}
selected_label = st.selectbox("Select a document", list(doc_ids.keys()), key="repo_select")

if selected_label:
    selected_id = doc_ids[selected_label]
    selected_doc = next(d for d in documents if d["id"] == selected_id)

    col_info, col_actions = st.columns([2, 1])

    with col_info:
        st.markdown(f"**Title:** {selected_doc['title']}")
        st.markdown(f"**Type:** {selected_doc['document_type'].replace('_', ' ').title()}")
        st.markdown(f"**Entity:** {selected_doc['entity_name']}")
        st.markdown(f"**Status:** {selected_doc['status'].title()}")
        st.markdown(f"**File:** {selected_doc['file_name']}")
        st.markdown(f"**Created:** {selected_doc['created_at'][:10]}")

        download_url = f"{API_BASE_URL}/api/repository/{selected_id}/download"
        st.markdown(f"[Download Document]({download_url})")

    with col_actions:
        st.markdown("**Update Status**")
        new_status = st.selectbox(
            "New Status",
            ["draft", "approved", "executed"],
            index=["draft", "approved", "executed"].index(selected_doc["status"]),
            key="repo_new_status",
        )
        if st.button("Update Status", key="repo_update_status"):
            try:
                api_request(
                    "PATCH",
                    f"/api/repository/{selected_id}/status",
                    json={"status": new_status},
                )
                st.success(f"Status updated to **{new_status}**.")
                st.rerun()
            except Exception as exc:
                st.error(f"Failed to update status: {exc}")

        st.markdown("---")
        st.markdown("**Delete Document**")
        if st.button("Delete Document", key="repo_delete", type="secondary"):
            st.session_state.confirm_delete = selected_id

        if st.session_state.get("confirm_delete") == selected_id:
            st.warning("Are you sure? This cannot be undone.")
            col_yes, col_no = st.columns(2)
            if col_yes.button("Yes, delete", key="repo_confirm_yes"):
                try:
                    api_request("DELETE", f"/api/repository/{selected_id}")
                    st.success("Document deleted.")
                    st.session_state.pop("confirm_delete", None)
                    st.rerun()
                except Exception as exc:
                    st.error(f"Failed to delete: {exc}")
            if col_no.button("Cancel", key="repo_confirm_no"):
                st.session_state.pop("confirm_delete", None)
                st.rerun()
