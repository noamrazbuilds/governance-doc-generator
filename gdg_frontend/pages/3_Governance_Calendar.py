"""Governance Calendar page - view, add, edit, and complete events."""

from datetime import date

import pandas as pd
import streamlit as st

from gdg_frontend.app import API_BASE_URL, api_request

st.set_page_config(page_title="Governance Calendar", page_icon="📅", layout="wide")
st.title("Governance Calendar")

# --- Overdue alert banner ---
try:
    overdue_resp = api_request("GET", "/api/calendar/overdue")
    overdue_data = overdue_resp.json()
    overdue_count = overdue_data.get("total", 0)
    if overdue_count > 0:
        st.error(
            f"**{overdue_count} overdue event(s)!** "
            "Please review and take action on past-due governance items."
        )
except Exception:
    pass

# --- Upcoming events summary ---
try:
    upcoming_resp = api_request("GET", "/api/calendar/upcoming")
    upcoming_data = upcoming_resp.json()
    upcoming_count = upcoming_data.get("total", 0)
    if upcoming_count > 0:
        st.info(f"**{upcoming_count} upcoming event(s)** in the next 30 days.")
except Exception:
    pass

st.markdown("---")

# --- Events table ---
st.subheader("All Events")

try:
    resp = api_request("GET", "/api/calendar/")
    data = resp.json()
except Exception as exc:
    st.error(f"Failed to load calendar events: {exc}")
    st.stop()

events = data.get("events", [])

if not events:
    st.info("No calendar events found. Add one below!")
else:
    rows = []
    for ev in events:
        if ev.get("is_overdue"):
            status_display = "Overdue"
        elif ev.get("is_upcoming"):
            status_display = "Upcoming"
        elif ev["status"] == "completed":
            status_display = "Completed"
        else:
            status_display = "Pending"

        rows.append({
            "Title": ev["title"],
            "Entity": ev["entity_name"],
            "Type": ev["event_type"].replace("_", " ").title(),
            "Due Date": ev["due_date"],
            "Status": status_display,
            "Recurrence": ev["recurrence"].title(),
            "ID": ev["id"],
        })

    df = pd.DataFrame(rows)

    def _color_status(val: str) -> str:
        colors = {
            "Completed": "background-color: #d4edda",
            "Upcoming": "background-color: #fff3cd",
            "Overdue": "background-color: #f8d7da",
        }
        return colors.get(val, "")

    styled = df[["Title", "Entity", "Type", "Due Date", "Status", "Recurrence"]].style.map(
        _color_status, subset=["Status"]
    )
    st.dataframe(styled, use_container_width=True, hide_index=True)

    # --- Event details / edit ---
    st.markdown("---")
    st.subheader("Event Details")

    event_ids = {f"{ev['title']} ({ev['id'][:8]}...)": ev["id"] for ev in events}
    selected_label = st.selectbox("Select an event", list(event_ids.keys()), key="cal_select")

    if selected_label:
        selected_id = event_ids[selected_label]
        selected_event = next(e for e in events if e["id"] == selected_id)

        col_info, col_actions = st.columns([2, 1])

        with col_info:
            st.markdown(f"**Title:** {selected_event['title']}")
            st.markdown(f"**Entity:** {selected_event['entity_name']}")
            st.markdown(f"**Type:** {selected_event['event_type'].replace('_', ' ').title()}")
            st.markdown(f"**Due Date:** {selected_event['due_date']}")
            st.markdown(f"**Status:** {selected_event['status'].title()}")
            st.markdown(f"**Recurrence:** {selected_event['recurrence'].title()}")
            if selected_event.get("description"):
                st.markdown(f"**Description:** {selected_event['description']}")

        with col_actions:
            if selected_event["status"] == "pending":
                if st.button("Mark Complete", key="cal_complete"):
                    try:
                        api_request("PATCH", f"/api/calendar/{selected_id}/complete")
                        st.success("Event marked as completed.")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Failed to complete event: {exc}")

            if st.button("Delete Event", key="cal_delete", type="secondary"):
                st.session_state.confirm_delete_event = selected_id

            if st.session_state.get("confirm_delete_event") == selected_id:
                st.warning("Are you sure? This cannot be undone.")
                col_yes, col_no = st.columns(2)
                if col_yes.button("Yes, delete", key="cal_confirm_yes"):
                    try:
                        api_request("DELETE", f"/api/calendar/{selected_id}")
                        st.success("Event deleted.")
                        st.session_state.pop("confirm_delete_event", None)
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Failed to delete event: {exc}")
                if col_no.button("Cancel", key="cal_confirm_no"):
                    st.session_state.pop("confirm_delete_event", None)
                    st.rerun()

        # --- Edit event ---
        with st.expander("Edit Event"):
            edit_title = st.text_input("Title", value=selected_event["title"], key="cal_edit_title")
            edit_entity = st.text_input("Entity Name", value=selected_event["entity_name"], key="cal_edit_entity")
            EVENT_TYPES = ["board_meeting", "annual_meeting", "filing_deadline", "certification_due", "custom"]
            edit_type = st.selectbox(
                "Event Type",
                EVENT_TYPES,
                index=EVENT_TYPES.index(selected_event["event_type"]),
                key="cal_edit_type",
            )
            edit_due = st.date_input(
                "Due Date",
                value=date.fromisoformat(selected_event["due_date"]),
                key="cal_edit_due",
            )
            edit_desc = st.text_area(
                "Description", value=selected_event.get("description") or "", key="cal_edit_desc"
            )
            edit_reminder = st.number_input(
                "Reminder Days", min_value=0, value=selected_event["reminder_days"], key="cal_edit_reminder"
            )
            RECURRENCE_OPTIONS = ["none", "monthly", "quarterly", "annually"]
            edit_recurrence = st.selectbox(
                "Recurrence",
                RECURRENCE_OPTIONS,
                index=RECURRENCE_OPTIONS.index(selected_event["recurrence"]),
                key="cal_edit_recurrence",
            )

            if st.button("Save Changes", key="cal_edit_save"):
                update_payload: dict = {}
                if edit_title != selected_event["title"]:
                    update_payload["title"] = edit_title
                if edit_entity != selected_event["entity_name"]:
                    update_payload["entity_name"] = edit_entity
                if edit_type != selected_event["event_type"]:
                    update_payload["event_type"] = edit_type
                if str(edit_due) != selected_event["due_date"]:
                    update_payload["due_date"] = str(edit_due)
                if (edit_desc or None) != (selected_event.get("description") or None):
                    update_payload["description"] = edit_desc or None
                if edit_reminder != selected_event["reminder_days"]:
                    update_payload["reminder_days"] = edit_reminder
                if edit_recurrence != selected_event["recurrence"]:
                    update_payload["recurrence"] = edit_recurrence

                if not update_payload:
                    st.info("No changes detected.")
                else:
                    try:
                        api_request("PATCH", f"/api/calendar/{selected_id}", json=update_payload)
                        st.success("Event updated.")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Failed to update event: {exc}")

# --- Add event form ---
st.markdown("---")
with st.expander("Add New Event"):
    new_entity = st.text_input("Entity Name", key="cal_new_entity")
    EVENT_TYPE_OPTIONS = ["board_meeting", "annual_meeting", "filing_deadline", "certification_due", "custom"]
    new_type = st.selectbox("Event Type", EVENT_TYPE_OPTIONS, key="cal_new_type")
    new_title = st.text_input("Title", key="cal_new_title")
    new_desc = st.text_area("Description (optional)", key="cal_new_desc")
    new_due = st.date_input("Due Date", value=date.today(), key="cal_new_due")
    new_reminder = st.number_input("Reminder Days Before", min_value=0, value=14, key="cal_new_reminder")
    RECURRENCE_ADD = ["none", "monthly", "quarterly", "annually"]
    new_recurrence = st.selectbox("Recurrence", RECURRENCE_ADD, key="cal_new_recurrence")

    if st.button("Add Event", key="cal_new_submit"):
        if not new_entity or not new_title:
            st.error("Entity Name and Title are required.")
        else:
            payload = {
                "entity_name": new_entity,
                "event_type": new_type,
                "title": new_title,
                "due_date": str(new_due),
                "reminder_days": new_reminder,
                "recurrence": new_recurrence,
            }
            if new_desc:
                payload["description"] = new_desc
            try:
                api_request("POST", "/api/calendar/", json=payload)
                st.success("Event created!")
                st.rerun()
            except Exception as exc:
                st.error(f"Failed to create event: {exc}")
