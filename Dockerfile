FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY agents ./agents
COPY data ./data
COPY llm ./llm
COPY tools ./tools
COPY workflow ./workflow
COPY tests ./tests
COPY app.py .
COPY web_app.py .
COPY check_approval.py .
COPY check_complete.py .
COPY check_data.py .
COPY check_drafting.py .
COPY check_groq.py .
COPY check_intake.py .
COPY check_intake_text.py .
COPY check_packet.py .
COPY check_persistence.py .
COPY check_pricing.py .
COPY check_pricing_agent.py .
COPY check_proposal.py .
COPY check_retrieval.py .
COPY check_solution.py .
COPY check_verifier.py .
COPY check_workflow.py .
COPY check_workflow_text.py .
COPY README.md .
RUN mkdir -p output
EXPOSE 7860
CMD ["sh", "-c", "uvicorn web_app:app --host 0.0.0.0 --port ${PORT:-7860}"]
