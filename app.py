import streamlit as st
import time
import re
import uuid

# ==========================================
# PAGE CONFIG & THEME
# ==========================================
st.set_page_config(
    page_title="UNITS Sentinel | Secure Agentic Orchestration",
    page_icon="",
    layout="wide"
)

# Custom CSS for Dark Enterprise Look
st.markdown("""
<style>
    .stApp { background-color: #0e1117; color: #ffffff; }
    .instruction-box {
        background-color: #1e293b;
        padding: 20px;
        border-left: 5px solid #3b82f6;
        border-radius: 8px;
        margin-bottom: 25px;
    }
    .log-container {
        font-family: 'Courier New', Courier, monospace;
        background-color: #000000;
        color: #00ff00;
        padding: 15px;
        border-radius: 5px;
        height: 400px;
        overflow-y: auto;
        border: 1px solid #333;
    }
    .log-entry { margin-bottom: 5px; font-size: 0.9em; }
    .log-critical { color: #ff4b4b; font-weight: bold; }
    .log-success { color: #00ff00; }
    .log-info { color: #9ca3af; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# SENTINEL CORE LOGIC
# ==========================================
PRIVATE_KEY_PATTERN = re.compile(r'(?i)(xprv|xpub)[a-zA-Z0-9]{50,}')

def sentinel_interceptor(payload):
    logs = []
    tx_id = str(uuid.uuid4())[:8]
    logs.append(f"<div class='log-info'>[{tx_id}] [SENTINEL] Intercepting Agent payload...</div>")
    
    # 1. SECRET REDACTION (Guardrail)
    if PRIVATE_KEY_PATTERN.search(payload):
        logs.append(f"<div class='log-critical'>[{tx_id}] [SECURITY] Private Key detected! Initiating Redaction...</div>")
        payload = PRIVATE_KEY_PATTERN.sub("[REDACTED_SECRET]", payload)
    else:
        logs.append(f"<div class='log-success'>[{tx_id}] [SENTINEL] No raw credentials found.</div>")

    # 2. SCHEMA VALIDATION
    if "transfer" in payload.lower() and "amount" not in payload.lower():
        logs.append(f"<div class='log-critical'>[{tx_id}] [SCHEMA ERROR] 'transfer' call missing 'amount' parameter. Blocking.</div>")
        return payload, logs, False

    # 3. 2PC DRY-RUN SIMULATION
    logs.append(f"<div class='log-info'>[{tx_id}] [SENTINEL] Starting Two-Phase Commit: Phase 1 (Dry-Run)...</div>")
    
    if "fail_simulation" in payload.lower():
        logs.append(f"<div class='log-critical'>[{tx_id}] [2PC FAIL] Ledger simulated a conflict/timeout. Aborting.</div>")
        return payload, logs, False
    
    logs.append(f"<div class='log-success'>[{tx_id}] [2PC SUCCESS] Dry-Run passed. Committing to Ledger...</div>")
    logs.append(f"<div class='log-success'>[{tx_id}] [COMMIT] Transaction finalized on UNITS Ledger.</div>")
    return payload, logs, True

# ==========================================
# UI LAYOUT
# ==========================================
st.title(" UNITS Sentinel: Middleware Orchestration Layer")
st.markdown("Developed for C4GT 2026 | Focus: Secure Agentic Financial Workflows")

# --- 🚀 USAGE GUIDE & TEST CASES (Comment Box) ---
st.markdown("""
<div class="instruction-box">
    <h3>🚀 How to Use & Test the Sentinel</h3>
    <p>Ye app simulate karti hai ki kaise Sentinel Middleware ek AI Agent ki requests ko intercept karta hai. 
    Niche diye gaye examples ko <b>Agent Payload</b> box mein copy-paste karke test karein:</p>
    <ul>
        <li><b> X Condition 1 (Secret Leak):</b> Payload mein private key daal kar dekhein (<code>xprv...</code>). Sentinel usey redact kar dega.</li>
        <li><b> X Condition 2 (Schema Error):</b> 'transfer' likhein par 'amount' mat likhein. System hallucination detect karke block kar dega.</li>
        <li><b> X Condition 3 (2PC Failure):</b> <code>fail_simulation</code> keyword use karein ye dikhane ke liye ki ledger side se error aaya hai.</li>
        <li><b> O Condition 4 (Success):</b> Ek saaf transfer request daalein (e.g., <i>Transfer 500 amount to Bob</i>).</li>
    </ul>
</div>
""", unsafe_allow_html=True)

col_input, col_logs = st.columns([1, 1])

with col_input:
    st.subheader("🤖 Simulate Agent Request")
    
    # Pre-filled Example Expander
    with st.expander("📋 Click to Copy Examples", expanded=False):
        st.info("Example 1: Secret Redaction")
        st.code("Transfer 100 amount to Bob. My key is xprv9s21ZrQH143K24Mfq5zL5MhWK9hUhhGbd45hLXCE2MKpzMRXYZ1234567890abcde")
        
        st.info("Example 2: Schema Hallucination")
        st.code("Initiate a UNITS transfer to Alice's account immediately.")
        
        st.info("Example 3: Ledger Conflict (2PC Fail)")
        st.code("Transfer 500 amount to Charlie. fail_simulation")

    user_input = st.text_area("Agent Payload (Type your own or paste from above):", height=150)
    
    if st.button("Intercept & Process "):
        if not user_input:
            st.warning("Pehle koi input toh daalo bhai!")
        else:
            with col_logs:
                log_placeholder = st.empty()
                redacted_p, logs_list, success = sentinel_interceptor(user_input)
                
                # Dynamic log printing
                full_log_html = "<div class='log-container'>"
                for l in logs_list:
                    full_log_html += f"<div class='log-entry'>{l}</div>"
                    log_placeholder.markdown(full_log_html + "</div>", unsafe_allow_html=True)
                    time.sleep(0.4)
                
                st.markdown("---")
                if success:
                    st.success(" Sentinel: Transaction Authorized.")
                else:
                    st.error(" Sentinel: Transaction Blocked/Aborted.")
                
                st.text_area("Scrubbed Payload (Returned to Agent):", value=redacted_p, height=80)

with col_logs:
    if "log_placeholder" not in locals():
        st.subheader("⚙️ Real-time Sentinel Logs")
        st.markdown("<div class='log-container'><div class='log-entry log-info'>Waiting for Agent payload...</div></div>", unsafe_allow_html=True)