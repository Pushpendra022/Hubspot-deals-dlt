from fastapi import FastAPI
from fastapi import Header, HTTPException
from pydantic import BaseModel
import os
import uuid
from app.extraction_service import ExtractionService

app = FastAPI()

service = ExtractionService()


class StartScanRequest(BaseModel):
    tenant_id: str
    scan_id: str | None = None
    hubspot_access_token: str
    properties: str | None = "dealname,dealstage,dealtype,amount,currency,closedate,description"
    limit: int = 100
    archived: bool = False
    checkpoint_every_pages: int = 5


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/scans/start")
def start_scan(req: StartScanRequest, authorization: str | None = Header(default=None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization")

    token = authorization.removeprefix("Bearer ").strip()
    if not service.validate_api_token(token):
        raise HTTPException(status_code=401, detail="Invalid token")

    scan_id = req.scan_id or f"scan_{uuid.uuid4().hex[:12]}"
    status = service.start_scan(
        tenant_id=req.tenant_id,
        scan_id=scan_id,
        hubspot_access_token=req.hubspot_access_token,
        properties=req.properties,
        limit=req.limit,
        archived=req.archived,
        checkpoint_every_pages=req.checkpoint_every_pages,
    )
    return {"scan_id": scan_id, "status": status}


@app.get("/scans/results")
def scan_results(scan_id: str, tenant_id: str, authorization: str | None = Header(default=None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization")

    token = authorization.removeprefix("Bearer ").strip()
    if not service.validate_api_token(token):
        raise HTTPException(status_code=401, detail="Invalid token")

    result = service.get_results(scan_id=scan_id, tenant_id=tenant_id)
    if not result:
        raise HTTPException(status_code=404, detail="Scan not found")
    return result

