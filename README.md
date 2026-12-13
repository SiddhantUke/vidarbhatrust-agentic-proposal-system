# VidarbhaTrust Agentic Proposal System

An agentic AI system for VidarbhaTrust Solutions that converts a
client Request for Quotation (RFQ) into a verified, approved,
client-ready proposal.

VidarbhaTrust Solutions provides IT and software services to banks
and co-operative banks: document processing automation, AI
chatbot for bank customer support, and software support and
maintenance.

## Architecture

Intake -> Retrieval -> Solution -> Pricing -> Proposal ->
Verifier -> Drafting -> Approval by James -> Final Proposal Packet

- **Intake** reads a raw client RFQ message with Groq and
  extracts structured fields. Validation checks every field
  against the service catalog.
- **Retrieval** ranks past proposals by matched services and
  closest branch count.
- **Solution** maps requested services to the catalog and
  calculates effort with fixed rules.
- **Pricing** applies the rate card and GST with deterministic
  calculation. The language model never invents numbers.
- **Proposal** assembles the structured proposal with
  cross-checks between solution and pricing.
- **Verifier** runs 17 checks across identity, effort, amounts,
  services, compliance rules, and reference proposals.
- **Drafting** uses Groq to write polished proposal language
  from verified facts. Locked numbers must survive unchanged.
- **Approval** pauses the workflow with a LangGraph interrupt.
  James approves, requests changes, or rejects. Nothing is sent
  without explicit human approval.
- **Final Proposal Packet** writes one client-ready file with
  the proposal, verification summary, and approval record.

Workflow checkpoints are stored in SQLite, so a paused approval
survives program restart.

## Core Principle

Groq handles language. Fixed rules handle numbers.
James handles approval.

## Setup

Create and activate the project environment, then install the
pinned libraries:

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt

Set the Groq key in the terminal session only. Never save the
key in code and never share it in chat:

    $env:GROQ_API_KEY = "paste-your-key-here"
    $env:LLM_PROVIDER = "groq"
    $env:LLM_MODEL = "openai/gpt-oss-120b"

## Run the Complete Journey

    python check_complete.py

Expected result: the workflow pauses for approval with
84 person-days, INR 792960 total with GST, 17 verification
checks passed, and 0 issues. After approval, the final packet
is written to:

    output/final_proposal_RFQ-2026-001.md

## Persistent Approval

    python check_persistence.py

A fresh workflow instance resumes the paused approval from the
SQLite checkpoint file:

    output/workflow_checkpoints.sqlite

## Quality Checks

    python -m pytest tests -q

Expected result: 9 passed. These checks protect pricing
mathematics, retrieval ranking, verification, approval, and
packet guards without calling Groq.

## Business Data

Service catalog, rate card, past proposals, and the current
client RFQ are defined in `data/catalog.py`. When current
business values are updated, only values change. Code structure
and architecture remain the same.

Current rate card: INR 8000 per person-day plus 18 percent GST.

## Security Rules

- API keys live only in terminal environment variables.
- Only explicitly named result types can be restored from
  workflow checkpoints.
- A proposal that fails verification cannot be approved.
- A rejected proposal cannot become a final packet.
- No proposal reaches a client without approval by James.