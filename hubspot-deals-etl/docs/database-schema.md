# Database Schema (PostgreSQL) - HubSpot Deals

## Overview

This service stores extracted deals in a multi-tenant PostgreSQL schema.

## Table: public.hubspot_deals

### Columns

- `id` (text, primary key): HubSpot deal id
- `tenant_id` (text, not null): tenant isolation key

Deal fields:

- `dealname` (text)
- `dealstage` (text)
- `dealtype` (text)
- `amount` (numeric)
- `currency` (text)
- `closedate` (timestamptz)
- `description` (text)

ETL metadata:

- `_extracted_at` (timestamptz, not null): time the record was extracted
- `_scan_id` (text, not null): id of the scan run

### Indexes

- `idx_hubspot_deals_tenant` on (`tenant_id`)
- `idx_hubspot_deals_closedate` on (`closedate`)
- `idx_hubspot_deals_stage` on (`dealstage`)

### Type mapping (HubSpot → PostgreSQL)

- `id` → `text`
- `amount` (HubSpot returns as string) → `numeric`
- `closedate` (ISO string) → `timestamptz`
- `createdAt/updatedAt` (ms epoch or ISO depending on usage) → `timestamptz` (if captured)

## CREATE TABLE

```sql
CREATE TABLE IF NOT EXISTS public.hubspot_deals (
  id TEXT NOT NULL,
  tenant_id TEXT NOT NULL,
  dealname TEXT,
  dealstage TEXT,
  dealtype TEXT,
  amount NUMERIC,
  currency TEXT,
  closedate TIMESTAMPTZ,
  description TEXT,
  _extracted_at TIMESTAMPTZ NOT NULL,
  _scan_id TEXT NOT NULL,
  PRIMARY KEY (id, tenant_id)
);

CREATE INDEX IF NOT EXISTS idx_hubspot_deals_tenant
  ON public.hubspot_deals (tenant_id);

CREATE INDEX IF NOT EXISTS idx_hubspot_deals_closedate
  ON public.hubspot_deals (closedate);

CREATE INDEX IF NOT EXISTS idx_hubspot_deals_stage
  ON public.hubspot_deals (dealstage);
```

## Multi-tenant isolation design

Isolation is achieved by including `tenant_id` in the primary key and indexing `tenant_id`.

All extraction runs must write `tenant_id`-scoped records only.

