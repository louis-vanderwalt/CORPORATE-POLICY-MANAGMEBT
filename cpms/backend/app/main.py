from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db import init_db
from .routers import policies, workflows, approvals, training, audit, evidence, compliance, jurisdictions, users
from .services.workflow_engine import register_default_templates

app = FastAPI(title="CPMS", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router, prefix="/api/users", tags=["users"]) 
app.include_router(policies.router, prefix="/api/policies", tags=["policies"]) 
app.include_router(workflows.router, prefix="/api/workflows", tags=["workflows"]) 
app.include_router(approvals.router, prefix="/api/approvals", tags=["approvals"]) 
app.include_router(training.router, prefix="/api/training", tags=["training"]) 
app.include_router(audit.router, prefix="/api/audit", tags=["audit"]) 
app.include_router(evidence.router, prefix="/api/evidence", tags=["evidence"]) 
app.include_router(compliance.router, prefix="/api/compliance", tags=["compliance"]) 
app.include_router(jurisdictions.router, prefix="/api/jurisdictions", tags=["jurisdictions"]) 


@app.on_event("startup")
async def on_startup() -> None:
    register_default_templates()
    await init_db()


@app.get("/healthz")
async def healthz() -> dict:
    return {"status": "ok"}