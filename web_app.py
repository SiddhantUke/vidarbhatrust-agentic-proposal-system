"""FastAPI and HTML frontend.

New client cases enter through raw RFQ text or guided bank
details. Ready RFQ messages are available in one click. The
verified workflow pauses for approval by James, then the final
proposal packet can be downloaded.
"""

import os
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from langgraph.types import Command
from pydantic import BaseModel, Field

from agents.packet import run_packet
from data.catalog import SERVICES
from workflow.graph import build_workflow

CHECKPOINT_PATH = "output/workflow_checkpoints.sqlite"

app = FastAPI(title="VidarbhaTrust Agentic Proposal System")
graph = build_workflow(checkpoint_path=CHECKPOINT_PATH)
sessions: dict[str, dict] = {}


class RawRfqRequest(BaseModel):
    rfq_text: str = Field(min_length=1)


class GuidedRfqRequest(BaseModel):
    rfq_id: str
    client_name: str
    need: str
    branches: int = Field(gt=0)
    services_requested: list[str] = Field(min_length=1)
    reply_within_days: int = Field(gt=0)
    compliance: list[str]


class DecisionRequest(BaseModel):
    session_id: str
    decision: str
    note: str = ""


def start_session(workflow_input: dict) -> dict:
    if not os.getenv("GROQ_API_KEY"):
        raise HTTPException(status_code=503, detail="GROQ_API_KEY is not set in this environment.")
    session_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": session_id}}
    try:
        paused = graph.invoke(workflow_input, config)
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    request = paused["__interrupt__"][0].value
    sessions[session_id] = {"config": config}
    return {"session_id": session_id, "request": request}


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "groq_key_set": bool(os.getenv("GROQ_API_KEY"))}


@app.get("/api/services")
def services() -> list[dict]:
    return SERVICES


@app.post("/api/start/raw")
def start_raw(payload: RawRfqRequest) -> dict:
    return start_session({"rfq_text": payload.rfq_text})


@app.post("/api/start/guided")
def start_guided(payload: GuidedRfqRequest) -> dict:
    rfq = {
        "id": payload.rfq_id,
        "from": payload.client_name,
        "need": payload.need,
        "branches": payload.branches,
        "services_requested": payload.services_requested,
        "reply_within_days": payload.reply_within_days,
        "compliance": payload.compliance,
    }
    return start_session({"rfq": rfq})


@app.post("/api/decision")
def decision(payload: DecisionRequest) -> dict:
    session = sessions.get(payload.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    final = graph.invoke(
        Command(resume={"decision": payload.decision, "approver": "James", "note": payload.note}),
        session["config"],
    )
    approval = final["approval"]
    result = {"final_status": approval.final_status, "ready_to_send": approval.ready_to_send, "download_url": None}
    if approval.ready_to_send:
        packet = run_packet(final["proposal"], final["verification"], approval, draft_text=final["draft"].draft_text)
        session["packet_path"] = packet.file_path
        result["download_url"] = f"/api/download/{payload.session_id}"
    return result


@app.get("/api/download/{session_id}")
def download(session_id: str) -> FileResponse:
    session = sessions.get(session_id)
    if not session or "packet_path" not in session:
        raise HTTPException(status_code=404, detail="Final packet not found.")
    path = Path(session["packet_path"])
    return FileResponse(path, filename=path.name, media_type="text/markdown")


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return HTML_PAGE


HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>VidarbhaTrust Agentic Proposal System</title>
<style>
:root { --ink:#10231a; --muted:#5b6b62; --green:#14532d; --green2:#1b7a43; --bg:#eef3f0; --card:#ffffff; --line:#d9e4dc; }
* { box-sizing:border-box; }
body { font-family: Inter, Arial, sans-serif; margin:0; background:linear-gradient(180deg,#e8f2ec 0,#f7faf8 340px); color:var(--ink); }
main { max-width:1080px; margin:0 auto; padding:40px 20px 64px; }
.hero { background:linear-gradient(135deg,#0d3b21,#17663a); color:white; border-radius:22px; padding:38px 34px; box-shadow:0 18px 40px rgba(13,59,33,.22); }
.eyebrow { letter-spacing:.14em; text-transform:uppercase; font-size:12px; font-weight:800; opacity:.85; }
h1 { margin:10px 0 10px; font-size:40px; line-height:1.12; }
.caption { color:#d9ecdf; font-size:17px; margin:0; }
.badges { display:flex; flex-wrap:wrap; gap:10px; margin-top:22px; }
.badge { background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.35); padding:8px 12px; border-radius:999px; font-weight:700; font-size:13px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:18px; padding:26px; margin:20px 0; box-shadow:0 8px 24px rgba(16,35,26,.07); }
.card h2 { margin-top:0; font-size:24px; }
.card p { line-height:1.65; color:#2c3d34; }
label { display:block; font-weight:800; margin:16px 0 7px; }
input, textarea, select { width:100%; padding:12px 13px; border:1px solid #c4d2c9; border-radius:10px; font:inherit; background:#fbfdfc; }
input:focus, textarea:focus, select:focus { outline:3px solid rgba(27,122,67,.18); border-color:var(--green2); }
button { margin-top:16px; margin-right:8px; padding:13px 20px; border:0; border-radius:10px; background:var(--green); color:white; font-weight:800; cursor:pointer; box-shadow:0 8px 18px rgba(20,83,45,.22); }
button:hover { background:var(--green2); }
button.secondary { background:#e7f0ea; color:var(--ink); box-shadow:none; border:1px solid var(--line); }
button:disabled { background:#8aa79a; cursor:wait; }
.metrics { display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:14px; }
.metric { background:#eef6f1; border:1px solid #dcebe1; border-radius:14px; padding:17px; line-height:1.5; }
.metric strong { display:block; font-size:22px; margin:6px 0; color:var(--green); }
.hidden { display:none; }
.error { color:#991b1b; font-weight:800; }
.success { color:var(--green); font-weight:800; }
a.download { display:inline-block; margin-top:16px; padding:13px 20px; border-radius:10px; background:var(--green); color:white; text-decoration:none; font-weight:800; }
footer { text-align:center; color:var(--muted); padding:18px; font-size:14px; }
.topbar { display:flex; justify-content:space-between; align-items:center; padding:14px 4px 20px; }
.logo { font-weight:900; font-size:20px; color:var(--green); }
.logo span { color:var(--ink); }
.navlinks { display:flex; gap:18px; font-weight:700; color:var(--muted); font-size:14px; }
.stats { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:14px; margin-top:26px; }
.stat { background:rgba(255,255,255,.13); border:1px solid rgba(255,255,255,.3); border-radius:14px; padding:16px; }
.stat strong { display:block; font-size:26px; }
.stat small { opacity:.88; }
.flow { display:flex; flex-wrap:wrap; gap:8px; align-items:center; font-weight:800; color:var(--green); }
.flow span { background:#e7f0ea; border:1px solid var(--line); padding:9px 12px; border-radius:999px; }
.flow i { color:var(--muted); font-style:normal; }
table { width:100%; border-collapse:collapse; margin-top:10px; }
th, td { text-align:left; padding:12px; border-bottom:1px solid var(--line); }
th { color:var(--green); }
@media (max-width:640px) { h1{font-size:30px} .hero{padding:28px 22px} }
</style>
</head>
<body>
<main>
<div class="topbar"><div class="logo">Vidarbha<span>Trust</span> Solutions</div><nav class="navlinks"><span>Services</span><span>Workflow</span><span>Pricing</span><span>Approval</span></nav></div>
<header class="hero">
<div class="eyebrow">VidarbhaTrust Solutions · Amravati</div>
<h1>Agentic Proposal System</h1>
<p class="caption">Groq handles language. Fixed rules handle numbers. James handles approval.</p>
<div class="stats"><div class="stat"><strong>8</strong><small>Specialized agents</small></div><div class="stat"><strong>17</strong><small>Verification checks</small></div><div class="stat"><strong>100%</strong><small>Rule-based pricing</small></div><div class="stat"><strong>1</strong><small>Human approval gate</small></div></div>
<div class="badges"><span class="badge">Bank RFQ intake</span><span class="badge">Verified pricing</span><span class="badge">Human approval</span><span class="badge">Final packet download</span></div>
</header>

<section class="card">
<h2>What this project is</h2>
<p>VidarbhaTrust Solutions supplies document processing automation, AI chatbot, and software support services to banks and co-operative banks. When a bank sends a Request for Quotation, this system reads the requirement, maps it to the correct services, calculates effort and price through fixed business rules, drafts the proposal, verifies every number and claim, and pauses for approval by James before the final proposal packet is created.</p>
</section>

<section class="card">
<h2>Why we built this</h2>
<p>Preparing a bank proposal manually takes days and creates risk: a compliance rule can be missed, branch effort can be miscalculated, pricing can differ between proposals, and a deadline can be lost. This system prepares a complete, verified proposal in minutes with consistent pricing, so James spends his time reviewing and approving instead of calculating and rewriting.</p>
</section>

<section class="card">
<h2>How it works</h2>
<div class="metrics">
<div class="metric">1. Intake<strong>Read RFQ</strong>Groq extracts bank, branches, services, deadline, and compliance rules.</div>
<div class="metric">2. Retrieval<strong>Past proposals</strong>The system finds the closest previous bank proposals.</div>
<div class="metric">3. Solution<strong>Service mapping</strong>Requirements are mapped to VidarbhaTrust services with effort per branch.</div>
<div class="metric">4. Pricing<strong>Fixed rate card</strong>Effort, base amount, GST, and total are calculated by deterministic rules.</div>
<div class="metric">5. Drafting<strong>Proposal language</strong>Groq drafts polished proposal language from verified facts only.</div>
<div class="metric">6. Verification<strong>Every claim checked</strong>Prices, effort, services, compliance rules, and references are verified.</div>
<div class="metric">7. Approval<strong>James decides</strong>Nothing is ready to send until James approves.</div>
<div class="metric">8. Final packet<strong>Ready to submit</strong>The approved proposal, verification summary, and approval record are downloaded together.</div>
</div>
</section>

<section class="card">
<h2>Core principle</h2>
<p><strong>Groq handles language. Fixed rules handle numbers. James handles approval.</strong> The language model never invents prices. Every amount comes from the rate card, every effort value comes from the service catalog, and the final decision remains with James.</p>
</section>

<section class="card">
<h2>What happens in the backend</h2>
<p>The frontend sends the bank RFQ to a FastAPI backend. A LangGraph workflow then runs specialized agents in sequence. Each agent has one responsibility, and the workflow state is saved in SQLite checkpoints, so an approval can pause and resume safely.</p>
<div class="metrics">
<div class="metric">FastAPI<strong>Web backend</strong>Receives raw RFQ text or guided bank details and returns the verified proposal summary.</div>
<div class="metric">Groq<strong>Language model</strong>Reads raw RFQ messages and drafts polished proposal language from verified facts.</div>
<div class="metric">LangGraph<strong>Agent workflow</strong>Runs Intake, Retrieval, Solution, Pricing, Proposal, Verifier, Drafting, and Approval in order.</div>
<div class="metric">Pydantic<strong>Data validation</strong>Every agent output is validated before the next agent uses it.</div>
<div class="metric">Rate card<strong>Deterministic pricing</strong>Effort, base amount, GST, and total come from fixed business rules, never from the language model.</div>
<div class="metric">Verifier<strong>Claim checking</strong>Checks prices, effort, services, compliance rules, and reference proposals before approval.</div>
<div class="metric">SQLite<strong>Persistent checkpoints</strong>Workflow state is saved, so James can approve after a pause or restart.</div>
<div class="metric">Approval gate<strong>Human decision</strong>The workflow interrupts and waits for James to approve, request changes, or reject.</div>
</div>
<p><strong>Backend flow:</strong> RFQ message or bank details → Intake → Retrieval → Solution → Pricing → Proposal → Verification → Groq drafting → James approval → Final proposal packet download.</p>
<p><strong>Security rule:</strong> The Groq API key stays only in environment variables. It is never stored in code, shown in the frontend, or included in the final packet.</p>
</section>

<section class="card">
<h2>Services and rate card</h2>
<p>Every proposal is priced from this fixed catalog. Effort scales with branch count; the rate never changes inside a proposal.</p>
<table>
<tr><th>Service</th><th>What it covers</th><th>Effort per branch</th></tr>
<tr><td><strong>Document Processing Automation</strong></td><td>KYC and loan document extraction, validation, and summary drafting</td><td>4 person-days</td></tr>
<tr><td><strong>AI Chatbot for Bank Customer Support</strong></td><td>Customer support answers from bank help articles with citations</td><td>3 person-days</td></tr>
<tr><td><strong>Software Support and Maintenance (AMC)</strong></td><td>Annual maintenance, SLA support tiers, and minor enhancements</td><td>1 person-day</td></tr>
</table>
<p><strong>Rate card:</strong> INR 8,000 per person-day + 18% GST. Example: 15 branches with document automation and chatbot = 105 person-days = INR 991,200 total.</p>
</section>

<section class="card">
<h2>Proposal workflow</h2>
<div class="flow"><span>RFQ Intake</span><i>→</i><span>Retrieval</span><i>→</i><span>Solution</span><i>→</i><span>Pricing</span><i>→</i><span>Drafting</span><i>→</i><span>Verification</span><i>→</i><span>James Approval</span><i>→</i><span>Final Packet</span></div>
<p>Nothing reaches the client until verification passes and James approves. Every amount traces back to the catalog and rate card above.</p>
</section>

<section class="card">
<h2>Paste raw RFQ message</h2>
<label for="rfqText">Client RFQ message</label>
<textarea id="rfqText" rows="14">Subject: Request for Quotation RFQ-2026-004

Dear VidarbhaTrust Solutions team,

We are Western Co-operative Bank with 15 branches. We require
document processing automation for KYC and loan documents,
along with a customer support chatbot that answers from our
help articles with citations.

Please submit your proposal within 7 days.

Compliance requirements:
- Data stays within India
- Human review before any customer-facing output

Regards,
Western Co-operative Bank</textarea>
<button type="button" class="secondary" onclick="loadRawCase('western')">Western Bank: 15 branches</button>
<button type="button" class="secondary" onclick="loadRawCase('sunrise')">Sunrise Bank: 20 branches</button>
<button type="button" class="secondary" onclick="loadRawCase('riverdale')">Riverdale Bank: 8 branches</button>
<br>
<button id="rawButton" onclick="startRaw()">Generate proposal from message</button>
</section>

<section class="card">
<h2>Enter bank details</h2>
<label>RFQ id</label><input id="rfqId" value="RFQ-2026-004">
<label>Bank name</label><input id="clientName" value="Western Co-operative Bank">
<label>Requirement</label>
<textarea id="need" rows="3">Document processing automation for KYC and loan documents, along with a customer support chatbot that answers from bank help articles with citations for all branches.</textarea>
<label>Number of branches</label><input id="branches" type="number" min="1" value="15">
<label>Services</label>
<select id="services" multiple size="3"></select>
<label>Reply within days</label><input id="replyDays" type="number" min="1" value="7">
<label>Compliance rules, one per line</label>
<textarea id="compliance" rows="3">Data stays within India
Human review before any customer-facing output</textarea>
<button type="button" class="secondary" onclick="loadGuidedCase()">Fill Western Bank details</button>
<br>
<button id="guidedButton" onclick="startGuided()">Generate proposal from details</button>
</section>

<p id="message"></p>

<section id="approvalCard" class="card hidden">
<h2>Proposal ready for approval</h2>
<div class="metrics">
<div class="metric">Client<strong id="mClient"></strong></div>
<div class="metric">Effort (person-days)<strong id="mEffort"></strong></div>
<div class="metric">Total with GST (INR)<strong id="mTotal"></strong></div>
<div class="metric">Verification<strong id="mChecks"></strong></div>
</div>
<p id="mRfq"></p>
<label>James decision</label>
<select id="decision">
<option value="approve">approve</option>
<option value="request_changes">request_changes</option>
<option value="reject">reject</option>
</select>
<label>Approval note</label>
<input id="note" value="Approved for client submission.">
<button id="decisionButton" onclick="submitDecision()">Submit decision</button>
<p id="finalStatus" class="success"></p>
<a id="downloadLink" class="download hidden" href="#">Download final proposal packet</a>
</section>
<footer>VidarbhaTrust Solutions — document automation, AI chatbot, and software support for banks and co-operative banks.</footer>
</main>
<script>
let sessionId = null;
const message = document.getElementById("message");
const rawCases = {
  western: `Subject: Request for Quotation RFQ-2026-004

Dear VidarbhaTrust Solutions team,

We are Western Co-operative Bank with 15 branches. We require
document processing automation for KYC and loan documents,
along with a customer support chatbot that answers from our
help articles with citations.

Please submit your proposal within 7 days.

Compliance requirements:
- Data stays within India
- Human review before any customer-facing output

Regards,
Western Co-operative Bank`,
  sunrise: `Subject: Request for Quotation RFQ-2026-002

Dear VidarbhaTrust Solutions team,

We are Sunrise Co-operative Bank with 20 branches. We require
document automation and annual software support and
maintenance for all branches.

Please submit your proposal within 10 days.

Compliance requirements:
- Data stays within India
- Human review before any customer-facing output

Regards,
Sunrise Co-operative Bank`,
  riverdale: `Subject: Request for Quotation RFQ-2026-003

Dear VidarbhaTrust Solutions team,

We are Riverdale Co-operative Bank with 8 branches. We require
a customer support chatbot that answers from our help articles
with citations for all branches.

Please submit your proposal within 5 days.

Compliance requirements:
- Data stays within India
- Human review before any customer-facing output

Regards,
Riverdale Co-operative Bank`
};
function loadRawCase(name) {
  document.getElementById("rfqText").value = rawCases[name];
  message.className = "success";
  message.textContent = "Ready RFQ message loaded. Review it, then generate the proposal.";
}
function loadGuidedCase() {
  document.getElementById("rfqId").value = "RFQ-2026-004";
  document.getElementById("clientName").value = "Western Co-operative Bank";
  document.getElementById("need").value = "Document automation and customer support chatbot for all branches";
  document.getElementById("branches").value = 15;
  document.getElementById("replyDays").value = 7;
  document.getElementById("compliance").value = "Data stays within India\\nHuman review before any customer-facing output";
  Array.from(document.getElementById("services").options).forEach(option => {
    option.selected = ["doc-automation", "ai-chatbot"].includes(option.value);
  });
  message.className = "success";
  message.textContent = "Guided bank details loaded. Review them, then generate the proposal.";
}
async function loadServices() {
  const response = await fetch("/api/services");
  const services = await response.json();
  const select = document.getElementById("services");
  services.forEach(service => {
    const option = document.createElement("option");
    option.value = service.id;
    option.textContent = service.name;
    option.selected = ["doc-automation", "ai-chatbot"].includes(service.id);
    select.appendChild(option);
  });
}
loadServices();
function setBusy(busy, text) {
  ["rawButton", "guidedButton", "decisionButton"].forEach(id => {
    document.getElementById(id).disabled = busy;
  });
  message.className = "";
  message.textContent = busy ? text : "";
}
async function postJson(url, body) {
  const response = await fetch(url, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(body)
  });
  const data = await response.json();
  if (!response.ok) {
    const detail = Array.isArray(data.detail) ? data.detail.map(item => item.msg).join(", ") : data.detail;
    throw new Error(detail || "Request failed");
  }
  return data;
}
function showRequest(data) {
  sessionId = data.session_id;
  const request = data.request;
  document.getElementById("mClient").textContent = request.client_name;
  document.getElementById("mEffort").textContent = request.effort_person_days;
  document.getElementById("mTotal").textContent = request.total_amount_inr;
  document.getElementById("mChecks").textContent = request.checks_passed + " passed / " + request.issues_found + " issues";
  document.getElementById("mRfq").textContent = "RFQ: " + request.rfq_id;
  document.getElementById("approvalCard").classList.remove("hidden");
  document.getElementById("approvalCard").scrollIntoView({behavior: "smooth"});
}
async function startRaw() {
  setBusy(true, "Reading RFQ and preparing verified proposal...");
  try {
    const data = await postJson("/api/start/raw", {rfq_text: document.getElementById("rfqText").value});
    showRequest(data);
    setBusy(false, "");
  } catch (error) {
    setBusy(false, "");
    message.className = "error";
    message.textContent = error.message;
  }
}
async function startGuided() {
  setBusy(true, "Preparing verified proposal...");
  try {
    const services = Array.from(document.getElementById("services").selectedOptions).map(option => option.value);
    const data = await postJson("/api/start/guided", {
      rfq_id: document.getElementById("rfqId").value,
      client_name: document.getElementById("clientName").value,
      need: document.getElementById("need").value,
      branches: Number(document.getElementById("branches").value),
      services_requested: services,
      reply_within_days: Number(document.getElementById("replyDays").value),
      compliance: document.getElementById("compliance").value.split("\\n").map(rule => rule.trim()).filter(Boolean)
    });
    showRequest(data);
    setBusy(false, "");
  } catch (error) {
    setBusy(false, "");
    message.className = "error";
    message.textContent = error.message;
  }
}
async function submitDecision() {
  setBusy(true, "Recording decision...");
  try {
    const data = await postJson("/api/decision", {
      session_id: sessionId,
      decision: document.getElementById("decision").value,
      note: document.getElementById("note").value
    });
    document.getElementById("finalStatus").textContent = data.final_status;
    const link = document.getElementById("downloadLink");
    if (data.download_url) {
      link.href = data.download_url;
      link.classList.remove("hidden");
    } else {
      link.classList.add("hidden");
    }
    setBusy(false, "");
  } catch (error) {
    setBusy(false, "");
    message.className = "error";
    message.textContent = error.message;
  }
}
</script>
</body>
</html>
"""
