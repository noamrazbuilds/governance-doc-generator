"""Governance Document Generator - Streamlit Frontend."""

import os

import requests
import streamlit as st

API_BASE_URL = os.environ.get("GDG_API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Governance Document Generator",
    page_icon="📋",
    layout="wide",
)


def api_request(method: str, path: str, **kwargs) -> requests.Response:
    """Send a request to the backend API.

    Returns the Response object. Raises on HTTP errors so callers
    can catch and display user-friendly messages.
    """
    url = f"{API_BASE_URL}{path}"
    resp = requests.request(method, url, timeout=30, **kwargs)
    resp.raise_for_status()
    return resp


st.sidebar.title("Governance Doc Generator")
st.sidebar.markdown("---")
st.sidebar.markdown(
    "Navigate using the pages in the sidebar to generate documents, "
    "browse the repository, or manage governance calendar events."
)

# --- Shutdown button ---
st.sidebar.markdown("---")
if st.sidebar.button("Shutdown App", type="secondary"):
    try:
        requests.post(f"{API_BASE_URL}/api/shutdown", timeout=5)
    except Exception:
        pass
    # Replace the entire page with a static shutdown message.
    # This takes over the parent document before Streamlit detects the lost
    # connection, suppressing the reconnection toast / "Please wait" UI.
    shutdown_html = """
    <script>
    (function() {
        var doc = window.parent.document;
        doc.open();
        doc.write(
            '<!DOCTYPE html><html><head><title>App Shut Down</title>' +
            '<style>' +
            'body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;' +
            'display:flex;align-items:center;justify-content:center;min-height:100vh;' +
            'margin:0;background:#f8f9fa;color:#333;}' +
            '.box{text-align:center;padding:3rem;border-radius:12px;' +
            'background:#fff;box-shadow:0 2px 12px rgba(0,0,0,.08);}' +
            'h1{margin:0 0 .5rem;font-size:1.5rem;}' +
            'p{margin:0;color:#666;font-size:1.1rem;}' +
            '</style></head><body>' +
            '<div class="box">' +
            '<h1>App has been shut down.</h1>' +
            '<p>You can close this tab.</p>' +
            '</div></body></html>'
        );
        doc.close();
    })();
    </script>
    """
    import streamlit.components.v1 as components

    components.html(shutdown_html, height=0)
    st.stop()

st.title("Governance Document Generator")
st.markdown(
    "Welcome! Use the sidebar to navigate between pages:\n\n"
    "- **Generate Document** - Create new governance documents\n"
    "- **Document Repository** - Browse and manage existing documents\n"
    "- **Governance Calendar** - Track governance events and deadlines"
)
