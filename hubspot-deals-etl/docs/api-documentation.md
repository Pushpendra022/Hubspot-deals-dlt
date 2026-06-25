# API Documentation (Service)

## Overview

This service exposes endpoints to start a HubSpot deals extraction scan and retrieve results.

All requests are protected by an API token.

## Authentication

Send `Authorization: Bearer <API_TOKEN>`.

## Base URL

- Dev: `http://localhost:5200`

## Endpoints

### Health

`GET /health`

Response:

```json
{
  "status": "ok"
}
```

### Start scan

`POST /scans/start`

Request body:

```json
{
  "tenant_id": "tenant_a",
  "scan_id": "scan_001",
  "hubspot_access_token": "<private_token>",
  "properties": "dealname,dealstage,dealtype,amount,currency,closedate,description",
  "limit": 100,
  "archived": false
}
```

Response:

```json
{
  "scan_id": "scan_001",
  "status": "running"
}
```

Notes:

- This example includes `hubspot_access_token` in the request body for testing.
- Production should fetch tokens server-side and never accept raw secrets in client requests.

### Get scan results

`GET /scans/results?scan_id=scan_001&tenant_id=tenant_a`

Response:

```json
{
  "scan_id": "scan_001",
  "tenant_id": "tenant_a",
  "status": "completed",
  "deals_extracted": 5
}
```

### Error responses

- `401` Unauthorized
- `403` Forbidden
- `400` Bad Request
- `500` Internal Server Error

Body example:

```json
{
  "error": "invalid_request",
  "message": "Missing tenant_id"
}
```

