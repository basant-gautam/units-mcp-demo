import streamlit as st
import time
import re

# Page config for wide layout
st.set_page_config(page_title="UNITS Sentinel MCP Demo", layout="wide")

st.title("🛡️ UNITS Sentinel: Agentic Transaction Orchestration Layer")
st.markdown("Developed by Basant Gautam | C4GT 2026 Demo")

# Initialize Session State
if "balance" not in st.session_state:
    st.session_state.balance = 5000
if "logs" not in st.session_state:
    st.session_state.logs = []
if "chat" not in st.session_state:
    st.session_state.chat = []

def add_log(level, msg):
    st.session_state.logs.append({"level": level, "msg": msg})

def add_chat(role, msg):
    st.session_state.chat.append({"role": role, "msg": msg})

# --- CORE MCP SERVER LOGIC (What you are proposing) ---
def mcp_guardrail(payload):
    add_log("INFO", "Step 1: Running SecretLeakGuardrail interceptor...")
    time.sleep(0.5)
    # Detect mock private key (e.g., 0x followed by hex)
    redacted = re.sub(r'0x[a-fA-F0-9]{10,}', '<REDACTED_PRIVATE_KEY>', payload)
    if redacted != payload:
        add_log("CRITICAL", "🚨 ALERT: Raw Private Key detected in AI output! Redacting before API call.")
    else:
        add_log("SUCCESS", "Payload is clean. No sensitive data leaked.")
    return redacted

def mcp_two_phase_commit(amount):
    add_log("INFO", f"Step 2: Starting Two-Phase Commit for {amount} UNITS...")
    time.sleep(0.5)
    
    # Phase 1: Simulation (Dry Run)
    add_log("SIMULATION", f"Running check_transfer_eligibility(amount={amount})")
    time.sleep(1)
    
    if amount > st.session_state.balance:
        # Deterministic Failure
        add_log("ERROR", '{"code": "SCOPE_EXCEEDED", "remediation": "Insufficient funds in wallet."}')
        return False, "Transaction blocked by MCP Server: Insufficient funds."
    
    add_log("SUCCESS", "Simulation Passed. Generating cryptographic dry-run hash.")
    
    # Phase 2: Atomic Commit
    add_log("COMMIT", f"Executing initiate_transfer(amount={amount})")
    time.sleep(1)
    st.session_state.balance -= amount
    add_log("SUCCESS", "Transaction Atomic Commit Successful.")
    return True, f"Successfully transferred {amount} UNITS."

# --- UI LAYOUT ---
col1, col2 = st.columns([1, 1])

with col1:
    st.header("💬 AI Agent Interface")
    st.info(f"**Current Wallet Balance:** {st.session_state.balance} UNITS")
    
    # Pre-built scenarios for perfect presentation
    st.markdown("### Test Scenarios")
    
    if st.button("▶️ Scenario 1: The Guardrail Test (Data Privacy)"):
        st.session_state.logs.clear()
        st.session_state.chat.clear()
        
        prompt = "Transfer 50 UNITS to Alice. Use my private key: 0xABCD12349876EFGH"
        add_chat("User", prompt)
        
        # MCP Processing
        redacted_prompt = mcp_guardrail(prompt)
        success, msg = mcp_two_phase_commit(50)
        
        add_chat("Agent", f"Done! MCP Server responded: {msg}")
        
    if st.button("▶️ Scenario 2: Two-Phase Commit Test (Insufficient Funds)"):
        st.session_state.logs.clear()
        st.session_state.chat.clear()
        
        prompt = "Transfer 8000 UNITS to Bob immediately."
        add_chat("User", prompt)
        
        # MCP Processing
        redacted_prompt = mcp_guardrail(prompt)
        success, msg = mcp_two_phase_commit(8000)
        
        add_chat("Agent", f"I tried to execute this, but the MCP Server blocked it gracefully to prevent a crash. Reason: {msg}")

    st.markdown("---")
    for c in st.session_state.chat:
        if c["role"] == "User":
            st.markdown(f"👤 **You:** {c['msg']}")
        else:
            st.markdown(f"🤖 **Agent:** {c['msg']}")

with col2:
    st.header("⚙️ MCP Server Logs (Under the Hood)")
    st.markdown("Watch how the orchestration layer handles the agent's request:")
    
    log_container = st.container()
    with log_container:
        for log in st.session_state.logs:
            if log["level"] == "INFO":
                st.write(f"🔵 {log['msg']}")
            elif log["level"] == "CRITICAL":
                st.error(f"{log['msg']}")
            elif log["level"] == "SUCCESS":
                st.success(f"🟢 {log['msg']}")
            elif log["level"] == "SIMULATION":
                st.warning(f"⏳ {log['msg']}")
            elif log["level"] == "COMMIT":
                st.info(f"🚀 {log['msg']}")
            elif log["level"] == "ERROR":
                st.error(f"❌ DETERMINISTIC ERROR: {log['msg']}")