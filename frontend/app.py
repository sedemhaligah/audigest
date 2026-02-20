import streamlit as st
import requests
import os
from datetime import datetime
from fpdf import FPDF

# =======================
# Setup
# =======================
st.set_page_config(page_title="Audigest", layout="wide")
BACKEND_BASE = os.getenv("BACKEND_BASE_URL", "http://localhost:8000")
st.caption(f"Backend: {BACKEND_BASE}")

def inject_custom_css(file_path):
    try:
        with open(file_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass

inject_custom_css("style.css")

# =======================
# Session State
# =======================
ss = st.session_state
ss.setdefault("auth_token", None)
ss.setdefault("user_email", None)
ss.setdefault("logged_in", False)
ss.setdefault("selected_session_id", None)
ss.setdefault("transcription", "")
ss.setdefault("translation", "")
ss.setdefault("summary", "")
ss.setdefault("sessions_cache", [])  # list of dicts from /sessions
ss.setdefault("confirm_delete_account", False)

def auth_headers():
    return {"Authorization": f"Bearer {ss.auth_token}"} if ss.logged_in and ss.auth_token else {}

# =======================
# Backend helpers
# =======================
def list_sessions():
    if not ss.logged_in:
        return []
    try:
        r = requests.get(f"{BACKEND_BASE}/api/sessions", headers=auth_headers(), timeout=15)
        if r.status_code == 200:
            data = r.json()
            # sort newest first if created_at exists
            def parsed_dt(x):
                v = x.get("created_at")
                try:
                    return datetime.fromisoformat(v.replace("Z",""))
                except Exception:
                    return datetime.min
            data = sorted(data, key=parsed_dt, reverse=True)
            return data
        else:
            st.sidebar.error("Failed to fetch sessions.")
            print("Failed to fetch sessions:", r.status_code, r.text[:500])
    except requests.RequestException as e:
        st.sidebar.error(f"Network error: {e}")
    return []

def pick_session_from_cache(session_id: int):
    for s in ss.sessions_cache:
        if s.get("id") == session_id:
            ss.selected_session_id = session_id
            ss.transcription = s.get("transcription", "")
            ss.translation = s.get("translation", "")
            ss.summary = s.get("summary", "")
            return True
    return False

def delete_one_session(session_id: int):
    try:
        r = requests.delete(f"{BACKEND_BASE}/api/sessions/{session_id}", headers=auth_headers(), timeout=15)
        if r.status_code in (200, 204):
            # remove from cache
            ss.sessions_cache = [s for s in ss.sessions_cache if s.get("id") != session_id]
            if ss.selected_session_id == session_id:
                ss.selected_session_id = None
                ss.transcription = ""
                ss.translation = ""
                ss.summary = ""
            return True
        else:
            st.sidebar.error(f"Delete failed: {r.text}")
    except requests.RequestException as e:
        st.sidebar.error(f"Network error: {e}")
    return False

def delete_account():
    try:
        r = requests.delete(f"{BACKEND_BASE}/users/me", headers=auth_headers(), timeout=15)
        return r.status_code in (200, 204)
    except requests.RequestException:
        return False

# =======================
# Sidebar (Account + Sessions)
# =======================
with st.sidebar:
    st.header("🔐 Account")

    ss = st.session_state
    ss.setdefault("logged_in", False)
    ss.setdefault("auth_token", None)
    ss.setdefault("user_email", None)
    ss.setdefault("sessions_cache", [])
    ss.setdefault("selected_session_id", None)

    def auth_headers():
        return {"Authorization": f"Bearer {ss.auth_token}"} if ss.auth_token else {}

    def fetch_sessions():
        try:
            r = requests.get(f"{BACKEND_BASE}/api/sessions", headers=auth_headers(), timeout=15)
            if r.status_code == 200:
                data = r.json()  # list of {id, filename, transcription, translation, summary, created_at}
                # newest first (just in case)
                data.sort(key=lambda s: s.get("created_at",""), reverse=True)
                return data
            else:
                st.error(f"Couldn’t load sessions (HTTP {r.status_code}).")
                print("GET /api/sessions failed:", r.status_code, r.text[:500])
        except requests.RequestException as e:
            st.error(f"Network error: {e}")
        return []

    if not ss.logged_in:
        email = st.text_input("Email", value=ss.get("user_email") or "")
        pwd = st.text_input("Password", type="password")
        if st.button("Login", use_container_width=True):
            res = requests.post(
                f"{BACKEND_BASE}/auth/jwt/login",
                data={"username": email, "password": pwd},
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=15,
            )
            if res.status_code == 200 and res.headers.get("content-type","").startswith("application/json"):
                token = res.json().get("access_token")
                if token:
                    ss.auth_token = token
                    ss.user_email = email
                    ss.logged_in = True
                    ss.sessions_cache = fetch_sessions()
                    st.success("Logged in!")
                    st.rerun()   # <<< force sidebar to redraw into logged-in mode
                else:
                    st.error("Login failed: no token returned")
            else:
                st.error("Login failed. Please check your credentials.")
                print("Login failed:", res.status_code, res.text[:500])

        st.markdown("—")
        st.subheader("No account?")
        reg_email = st.text_input("Register Email")
        reg_password = st.text_input("Register Password", type="password")
        if st.button("Register", use_container_width=True):
            r = requests.post(f"{BACKEND_BASE}/auth/register",
                              json={"email": reg_email, "password": reg_password}, timeout=15)
            st.success("Registered. You can now log in.") if r.status_code == 201 else st.error(r.text)

        st.markdown("---")
        st.caption("You can still try the app without logging in.")

    else:
        st.success(f"Logged in as {ss.user_email}")

        # Logout / Delete account
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Logout", use_container_width=True):
                ss.clear()
                ss["logged_in"] = False
                st.rerun()
        with c2:
            if st.button("Delete Account", use_container_width=True):
                try:
                    r = requests.delete(f"{BACKEND_BASE}/users/me", headers=auth_headers(), timeout=15)
                    if r.status_code in (200, 204):
                        st.success("Account deleted.")
                        ss.clear()
                        st.rerun()
                    else:
                        st.error(f"Delete failed: {r.status_code} {r.text[:200]}")
                except requests.RequestException as e:
                    st.error(f"Network error: {e}")

        st.markdown("---")
        st.subheader("🗂️ Sessions")

        # Manual refresh
        cols = st.columns([3,1])
        with cols[1]:
            if st.button("↻", help="Refresh sessions", use_container_width=True):
                ss.sessions_cache = fetch_sessions()

        sessions = ss.get("sessions_cache", [])

        if not sessions:
            st.caption("No sessions yet.")
        else:
            for s in sessions:
                sid = s.get("id")
                title = s.get("filename") or f"Session {sid}"
                created = s.get("created_at") or ""
                preview = (s.get("summary") or s.get("transcription") or "")[:100].strip()

                row = st.columns([6,1])
                with row[0]:
                    if st.button(f"**{title}**  \n<small>{created}</small>\n\n{preview}…",
                                 key=f"open-{sid}", use_container_width=True):
                        ss.selected_session_id = sid
                        ss.transcription = s.get("transcription", "")
                        ss.translation  = s.get("translation", "")
                        ss.summary      = s.get("summary", "")
                with row[1]:
                    if st.button("🗑️", key=f"del-{sid}", help="Delete session", use_container_width=True):
                        try:
                            r = requests.delete(f"{BACKEND_BASE}/api/sessions/{sid}",
                                                headers=auth_headers(), timeout=15)
                            if r.status_code in (200, 204):
                                ss.sessions_cache = [x for x in sessions if x.get("id") != sid]
                                if ss.get("selected_session_id") == sid:
                                    ss.selected_session_id = None
                                    ss.transcription = ss.translation = ss.summary = ""
                                st.rerun()
                            else:
                                st.error("Deleting this session failed.")
                                print("Delete failed:", r.status_code, r.text[:500])
                        except requests.RequestException as e:
                            st.error(f"Network error: {e}")


# =======================
# Main App
# =======================
st.title("Audigest")
st.write("Upload an audio file to transcribe, translate, and summarize.")

with st.container():
    left, right = st.columns([2, 1], gap="large")

    with left:
        uploaded_file = st.file_uploader("Choose an audio file", type=["mp3", "wav", "m4a"])
        languages = {"English": "en", "German": "de", "French": "fr", "Spanish": "es", "Arabic": "ar"}
        selected_language = st.selectbox("Translate into", list(languages.keys()))
        target_lang_code = languages[selected_language]

        if uploaded_file and st.button("Process Audio", type="primary"):
            with st.spinner("Transcribing, translating, and summarizing..."):
                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type or "application/octet-stream",
                    )
                }
                data = {"language": target_lang_code}
                try:
                    response = requests.post(
                        f"{BACKEND_BASE}/api/upload-audio",
                        files=files,
                        data=data,
                        timeout=120,
                        headers=auth_headers(),
                    )
                except requests.RequestException as e:
                    st.error(f"Network error: {e}")
                else:
                    if response.status_code == 200:
                        result = response.json()
                        ss.transcription = result.get("transcription", "")
                        ss.translation = result.get("translation", "")
                        ss.summary = result.get("summary", "")

                        # Refresh sessions list after a successful run (if logged in)
                        if ss.logged_in:
                            ss.sessions_cache = list_sessions()

                        st.success("Done ✅")
                    else:
                        st.error("Something went wrong: " + response.text)

    with right:
        st.markdown("### Tips")
        st.caption(
            "- MP3/WAV/M4A supported.\n"
            "- For best results, upload clear audio.\n"
            "- Logged-in users see saved sessions on the left."
        )

# Results stacked (no tabs)
st.markdown("---")
st.subheader("📝 Transcription")
st.text_area("Transcribed Text", ss.get("transcription", ""), height=220)

st.subheader("🌍 Translation")
st.text_area("Translated Text", ss.get("translation", ""), height=220)

st.subheader("🧩 Summary")
summary_text = ss.get("summary", "")
st.text_area("Summary", summary_text, height=220)

# PDF download
def generate_pdf(txt: str) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 10, txt or "")
    return pdf.output(dest="S").encode("latin1")

if summary_text:
    st.download_button(
        label="📄 Download Summary as PDF",
        data=generate_pdf(summary_text),
        file_name=f"summary_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
        mime="application/pdf",
    )
