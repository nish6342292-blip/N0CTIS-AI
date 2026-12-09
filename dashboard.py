import os
import requests
import streamlit as st

API = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
st.set_page_config(page_title="N0CT!S AI | Command Center", page_icon="🌙", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.8rem;}
.hero {padding: 1.2rem 1.4rem; border: 1px solid #344054; border-radius: 14px; margin-bottom: 1rem;}
.muted {opacity: .72;}
</style>
""", unsafe_allow_html=True)

st.title("🌙 N0CT!S AI")
st.caption("THINK. INVESTIGATE. ACT. VERIFY. — Autonomous Incident Intelligence Command Center")
st.markdown('<div class="hero"><b>MISSION CONTROL</b><br><span class="muted">Investigate incidents, review evidence, approve simulated recovery, and verify workflow completion.</span></div>', unsafe_allow_html=True)

def api_get(path):
    try:
        response = requests.get(f"{API}{path}", timeout=8)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f"API connection failed: {exc}. Start the backend first.")
        return None

def api_post(path, body):
    try:
        response = requests.post(f"{API}{path}", json=body, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f"API request failed: {exc}")
        return None

health = api_get("/health")
if health:
    st.success(f"Backend online · API v{health.get('version', '?')}")

metrics = api_get("/analytics") or {}
a, b, c = st.columns(3)
a.metric("Total incidents", metrics.get("total", 0))
b.metric("Awaiting approval", metrics.get("awaiting_approval", 0))
c.metric("Resolved", metrics.get("resolved", 0))

st.divider()
left, right = st.columns([1, 1])
with left:
    st.subheader("Create incident")
    description = st.text_area(
        "Incident description",
        value="CPU usage is 95%, response time is 850 ms, error rate is 12%, and the service dependency is intermittently unavailable.",
        height=140,
    )
    if st.button("Investigate incident", type="primary", use_container_width=True):
        if len(description.strip()) < 8:
            st.warning("Enter at least 8 characters.")
        else:
            result = api_post("/incidents", {"description": description.strip()})
            if result:
                st.session_state["selected_thread"] = result["thread_id"]
                st.success("Investigation complete. Review the plan below and approve or reject it.")

with right:
    st.subheader("Incident history")
    history = api_get("/incidents") or {"items": []}
    items = history.get("items", [])
    if items:
        options = {f"{x['description'][:55]} · {x['status']} · {x['thread_id'][:8]}": x["thread_id"] for x in items}
        selected_label = st.selectbox("Select an incident", list(options.keys()))
        if st.button("Load selected incident", use_container_width=True):
            st.session_state["selected_thread"] = options[selected_label]
    else:
        st.info("No incidents yet.")

thread_id = st.session_state.get("selected_thread")
if thread_id:
    st.divider()
    detail = api_get(f"/incidents/{thread_id}")
    if detail:
        incident = detail["incident"]
        st.subheader("Incident workspace")
        st.caption(f"Thread: `{thread_id}`")
        st.write("**Status:**", incident.get("status", "UNKNOWN"))
        st.write("**Incident:**", incident.get("incident", ""))
        diagnosis = incident.get("diagnosis") or {}
        if diagnosis:
            x, y = st.columns(2)
            x.metric("Diagnosis confidence", f"{diagnosis.get('confidence', 0)*100:.0f}%")
            y.metric("Evidence items", diagnosis.get("evidence_count", 0))
            st.write("**Probable root cause:**", diagnosis.get("root_cause"))
        investigation = incident.get("investigation") or {}
        if investigation:
            with st.expander("Investigation evidence", expanded=True):
                st.json(investigation)
        plan = incident.get("recovery_plan") or []
        if plan:
            st.markdown("**Proposed recovery plan**")
            for i, step in enumerate(plan, 1):
                st.write(f"{i}. {step}")
        if incident.get("pending_approval"):
            st.warning("Human approval required. Execution is simulated and does not modify production systems.")
            p, q = st.columns(2)
            if p.button("Approve simulated recovery", type="primary", use_container_width=True):
                result = api_post(f"/incidents/{thread_id}/resume", {"approved": True})
                if result:
                    st.session_state["last_result"] = result
                    st.rerun()
            if q.button("Reject plan", use_container_width=True):
                result = api_post(f"/incidents/{thread_id}/resume", {"approved": False})
                if result:
                    st.session_state["last_result"] = result
                    st.rerun()
        if incident.get("execution"):
            st.markdown("**Execution report**")
            st.json(incident["execution"])
        if incident.get("verification"):
            st.markdown("**Verification report**")
            st.json(incident["verification"])
        with st.expander("Agent activity timeline"):
            for event in detail.get("events", []):
                st.write(f"`{event['created_at']}` · **{event['agent']}** — {event['message']}")

st.divider()
st.caption("Hackathon prototype. Recovery actions are simulated; connect real observability and infrastructure tools only with appropriate security controls and authorization.")
