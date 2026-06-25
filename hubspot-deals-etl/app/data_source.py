from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Iterator
import os
import json

from app.hubspot_api_service import HubSpotAPIService
from app.config import DLT_SCHEMA_NAME, DLT_PIPELINE_NAME


@dataclass
class CheckpointState:
    after: str | None
    pages_completed: int


def _now_utc():
    return datetime.now(timezone.utc).isoformat()


def _checkpoint_path(scan_id: str, tenant_id: str) -> str:
    base = os.path.join("./state", tenant_id, scan_id)
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, "checkpoint.json")


def load_checkpoint(scan_id: str, tenant_id: str) -> CheckpointState:
    path = _checkpoint_path(scan_id, tenant_id)
    if not os.path.exists(path):
        return CheckpointState(after=None, pages_completed=0)
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return CheckpointState(after=data.get("after"), pages_completed=int(data.get("pages_completed", 0)))


def save_checkpoint(scan_id: str, tenant_id: str, after: str | None, pages_completed: int):
    path = _checkpoint_path(scan_id, tenant_id)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"after": after, "pages_completed": pages_completed}, f)


def parse_amount(value: str | None):
    if value is None or value == "":
        return None
    try:
        return float(value)
    except Exception:
        return None


def parse_closedate(value: str | None):
    if value is None or value == "":
        return None
    try:
        if value.endswith("Z"):
            value = value.replace("Z", "+00:00")
        return datetime.fromisoformat(value)
    except Exception:
        return None


def hubspot_deals_resource(
    access_token: str,
    tenant_id: str,
    scan_id: str,
    properties: list[str],
    limit: int,
    archived: bool,
    checkpoint_every_pages: int,
) -> Iterator[dict]:
    api = HubSpotAPIService()
    state = load_checkpoint(scan_id=scan_id, tenant_id=tenant_id)

    after = state.after
    pages = state.pages_completed

    while True:
        payload = api.get_deals(
            access_token=access_token,
            properties=properties,
            limit=limit,
            archived=archived,
            after=after,
        )

        results = payload.get("results", [])
        for item in results:
            props = item.get("properties", {}) or {}
            yield {
                "id": item.get("id"),
                "tenant_id": tenant_id,
                "dealname": props.get("dealname"),
                "dealstage": props.get("dealstage"),
                "dealtype": props.get("dealtype"),
                "amount": parse_amount(props.get("amount")),
                "currency": props.get("currency"),
                "closedate": parse_closedate(props.get("closedate")),
                "description": props.get("description"),
                "_extracted_at": _now_utc(),
                "_scan_id": scan_id,
            }

        paging = payload.get("paging", {}) or {}
        next_obj = paging.get("next", {}) or {}
        after = next_obj.get("after")
        pages += 1

        if checkpoint_every_pages > 0 and pages % checkpoint_every_pages == 0:
            save_checkpoint(scan_id=scan_id, tenant_id=tenant_id, after=after, pages_completed=pages)

        if not after:
            break

    save_checkpoint(scan_id=scan_id, tenant_id=tenant_id, after=None, pages_completed=pages)

