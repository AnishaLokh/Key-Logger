import streamlit as st
import datetime
import os

# ──────────────────────────────────────────────
#  PAGE CONFIG
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Keyboard Monitor",
    page_icon="⌨️",
    layout="centered"
)

# ──────────────────────────────────────────────
#  CUSTOM CSS
# ──────────────────────────────────────────────
st.markdown("""
<style>
    body { background-color: #0f172a; }
    .stApp { background-color: #0f172a; }
    .log-box {
        background: #1e293b;
        border-radius: 10px;
        padding: 16px;
        font-family: monospace;
        font-size: 0.85rem;
        color: #94a3b8;
        max-height: 320px;
        overflow-y: auto;
        border: 1px solid #334155;
    }
    .log-entry { margin: 2px 0; }
    .log-time { color: #64748b; }
    .log-key  { color: #34d399; font-weight: bold; }
    .log-special { color: #f472b6; font-weight: bold; }
    .stat-card {
        background: #1e293b;
        border-radius: 10px;
        padding: 14px;
        text-align: center;
        border: 1px solid #334155;
    }
</style>
""", unsafe_allow_html=True)

LOG_FILE = "key_log.txt"

# ──────────────────────────────────────────────
#  SESSION STATE — persists across reruns
# ──────────────────────────────────────────────
if "log" not in st.session_state:
    st.session_state.log = []          # list of dicts: {time, key, special}
if "total_keys" not in st.session_state:
    st.session_state.total_keys = 0
if "special_keys" not in st.session_state:
    st.session_state.special_keys = 0

# ──────────────────────────────────────────────
#  HEADER
# ──────────────────────────────────────────────
st.markdown("## ⌨️ Keyboard Activity Monitor")
st.markdown("Type in the box below — every keystroke is logged with a timestamp.")
st.divider()

# ──────────────────────────────────────────────
#  INPUT AREA
# ──────────────────────────────────────────────
# NOTE: Streamlit captures text input, not raw key events.
# We process each character typed and log them individually.

col1, col2 = st.columns([4, 1])
with col1:
    user_input = st.text_input(
        "Type here 👇",
        key="input_box",
        placeholder="Start typing to log keystrokes...",
        label_visibility="collapsed"
    )
with col2:
    log_btn = st.button("📥 Log It", use_container_width=True, type="primary")

# ──────────────────────────────────────────────
#  PROCESS INPUT
# ──────────────────────────────────────────────
if log_btn and user_input:
    for char in user_input:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Detect "special" characters (space, digits, punctuation)
        if char == " ":
            key_name = "[space]"
            is_special = True
        elif not char.isalpha():
            key_name = f"[{char}]"
            is_special = True
        else:
            key_name = char
            is_special = False

        entry = {"time": timestamp, "key": key_name, "special": is_special}
        st.session_state.log.append(entry)
        st.session_state.total_keys += 1
        if is_special:
            st.session_state.special_keys += 1

        # Also write to file
        with open(LOG_FILE, "a") as f:
            f.write(f"{timestamp}  |  Key: {key_name}\n")

    st.toast(f"✅ Logged {len(user_input)} key(s)!", icon="⌨️")

# ──────────────────────────────────────────────
#  STATS ROW
# ──────────────────────────────────────────────
st.divider()
c1, c2, c3 = st.columns(3)
with c1:
    st.metric("Total Keys Logged", st.session_state.total_keys)
with c2:
    st.metric("Special Keys", st.session_state.special_keys)
with c3:
    regular = st.session_state.total_keys - st.session_state.special_keys
    st.metric("Regular Keys", regular)

st.divider()

# ──────────────────────────────────────────────
#  LIVE LOG DISPLAY
# ──────────────────────────────────────────────
st.markdown("### 📄 Live Log")

if st.session_state.log:
    # Build HTML for the log box
    rows = ""
    for entry in reversed(st.session_state.log[-50:]):   # show latest 50
        key_class = "log-special" if entry["special"] else "log-key"
        rows += (
            f'<div class="log-entry">'
            f'<span class="log-time">{entry["time"]}</span>'
            f'  |  Key: '
            f'<span class="{key_class}">{entry["key"]}</span>'
            f'</div>'
        )

    st.markdown(f'<div class="log-box">{rows}</div>', unsafe_allow_html=True)
else:
    st.info("No keys logged yet. Type something above and click **Log It**!")

# ──────────────────────────────────────────────
#  ACTIONS ROW
# ──────────────────────────────────────────────
st.divider()
col_a, col_b, col_c = st.columns(3)

# Download log file
with col_a:
    if st.session_state.log:
        log_text = "\n".join(
            f"{e['time']}  |  Key: {e['key']}" for e in st.session_state.log
        )
        st.download_button(
            "⬇️ Download key_log.txt",
            data=log_text,
            file_name="key_log.txt",
            mime="text/plain",
            use_container_width=True
        )
    else:
        st.button("⬇️ Download key_log.txt", disabled=True, use_container_width=True)

# Clear log (session only)
with col_b:
    if st.button("🗑️ Clear Session Log", use_container_width=True):
        st.session_state.log = []
        st.session_state.total_keys = 0
        st.session_state.special_keys = 0
        st.toast("Session log cleared!", icon="🗑️")
        st.rerun()

# Clear file on disk
with col_c:
    if st.button("🔥 Clear Log File", use_container_width=True):
        if os.path.exists(LOG_FILE):
            os.remove(LOG_FILE)
        st.toast("key_log.txt deleted!", icon="🔥")

# ──────────────────────────────────────────────
#  FOOTER
# ──────────────────────────────────────────────
#st.caption("Built with Python + Streamlit | key_log.txt saved in the same folder")
