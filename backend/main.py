from uuid import uuid4
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from backend.database import (
    init_db, save_incident, get_incident, list_incidents,
    add_event, get_events, analytics
)
from backend.graph import run_incident, resume_incident

app = FastAPI(
    title="N0CT!S AI",
    description="Autonomous Incident Intelligence Command Center — hackathon demo API",
    version="1.0.0",
)

class IncidentRequest(BaseModel):
    description: str = Field(min_length=8, max_length=2000)

class ApprovalRequest(BaseModel):
    approved: bool

@app.on_event("startup")
def startup():
    init_db()

def state_payload(thread_id: str, status: str, state: dict):
    return {
        "thread_id": thread_id,
        "status": status,
        "incident": state.get("description", ""),
        "investigation": state.get("investigation"),
        "diagnosis": state.get("diagnosis"),
        "recovery_plan": state.get("recovery_plan"),
        "execution": state.get("execution"),
        "verification": state.get("verification"),
        "pending_approval": status == "AWAITING_APPROVAL",
    }

@app.get("/health")
def health():
    init_db()
    return {"status": "ok", "service": "N0CT!S AI", "version": app.version}

@app.post("/incidents")
def create_incident(request: IncidentRequest):
    init_db()
    thread_id = str(uuid4())
    try:
        state = run_incident(thread_id, request.description)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Workflow failed: {exc}")
    payload = state_payload(thread_id, "AWAITING_APPROVAL", state)
    save_incident(thread_id, request.description, "AWAITING_APPROVAL", payload)
    add_event(thread_id, "Investigation Agent", "Collected incident signals and evidence.")
    add_event(thread_id, "Diagnosis Agent", "Produced a probable root-cause hypothesis.")
    add_event(thread_id, "Planning Agent", "Prepared a recovery plan for human review.")
    add_event(thread_id, "Human Approval Gate", "Waiting for an authorized human decision.")
    return payload

@app.get("/incidents")
def incidents():
    init_db()
    return {"items": list_incidents()}

@app.get("/incidents/{thread_id}")
def incident_detail(thread_id: str):
    item = get_incident(thread_id)
    if not item:
        raise HTTPException(status_code=404, detail="Incident not found")
    return {"incident": item["payload"], "events": get_events(thread_id)}

@app.post("/incidents/{thread_id}/resume")
def approve_incident(thread_id: str, request: ApprovalRequest):
    item = get_incident(thread_id)
    if not item:
        raise HTTPException(status_code=404, detail="Incident not found")
    if item["status"] != "AWAITING_APPROVAL":
        raise HTTPException(status_code=409, detail="Incident is not awaiting approval")
    if not request.approved:
        payload = dict(item["payload"])
        payload.update({"status": "REJECTED", "pending_approval": False})
        save_incident(thread_id, item["description"], "REJECTED", payload)
        add_event(thread_id, "Human Approval Gate", "Recovery plan rejected by human reviewer.")
        return payload
    try:
        state = resume_incident(thread_id)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Resume failed: {exc}")
    payload = state_payload(thread_id, "RESOLVED", state)
    save_incident(thread_id, item["description"], "RESOLVED", payload)
    add_event(thread_id, "Execution Agent", "Ran the approved recovery plan in simulation mode.")
    add_event(thread_id, "Verification Agent", "Completed simulated workflow verification.")
    return payload

@app.get("/analytics")
def get_analytics():
    init_db()
    return analytics()
