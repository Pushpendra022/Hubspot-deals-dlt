from __future__ import annotations

from typing import Optional
import os

import dlt

from app.config import DATABASE_URL, DLT_PIPELINE_NAME, DLT_SCHEMA_NAME, API_TOKEN
from app.hubspot_api_service import HubSpotAPIService
from app.data_source import hubspot_deals_resource


class ExtractionService:
    def __init__(self):
        self._hubspot = HubSpotAPIService()

    def validate_api_token(self, token: str) -> bool:
        return token == API_TOKEN

    def start_scan(
        self,
        tenant_id: str,
        scan_id: str,
        hubspot_access_token: str,
        properties: str,
        limit: int,
        archived: bool,
        checkpoint_every_pages: int,
    ) -> str:
        prop_list = [p.strip() for p in (properties or "").split(",") if p.strip()]
        if not prop_list:
            prop_list = ["dealname", "dealstage", "dealtype", "amount", "currency", "closedate", "description"]

        if not self._hubspot.validate_token(hubspot_access_token):
            raise ValueError("Invalid HubSpot access token")

        pipeline = dlt.pipeline(
            pipeline_name=DLT_PIPELINE_NAME,
            destination="postgres",
            dataset_name=tenant_id,
            full_refresh=False,
            import_schema_path=None,
        )

        pipeline.run(
            hubspot_deals_resource(
                access_token=hubspot_access_token,
                tenant_id=tenant_id,
                scan_id=scan_id,
                properties=prop_list,
                limit=limit,
                archived=archived,
                checkpoint_every_pages=checkpoint_every_pages,
            ),
            write_disposition="append",
        )

        return "completed"

    def get_results(self, scan_id: str, tenant_id: str) -> Optional[dict]:
        # In this minimal implementation, consider a scan completed if at least one row exists.
        # DLT will create tables automatically when schema is inferred.
        try:
            import psycopg2

            conn = psycopg2.connect(DATABASE_URL.replace("+psycopg2", ""))
            cur = conn.cursor()
            cur.execute(
                """
                SELECT COUNT(*)
                FROM public.hubspot_deals
                WHERE tenant_id = %s AND _scan_id = %s
                """,
                (tenant_id, scan_id),
            )
            count = cur.fetchone()[0]
            cur.close()
            conn.close()
            if count == 0:
                return None
            return {"scan_id": scan_id, "tenant_id": tenant_id, "status": "completed", "deals_extracted": int(count)}
        except Exception:
            return None

