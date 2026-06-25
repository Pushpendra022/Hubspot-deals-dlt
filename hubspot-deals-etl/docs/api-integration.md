# HubSpot Deals API Integration (CRM API v3)

## Overview

This service extracts Deals from HubSpot CRM using the CRM API v3 endpoint:

`GET /crm/v3/objects/deals`

## Authentication

Use a HubSpot Private App access token.

### How to obtain the token

1. HubSpot Developer portal: Settings → Integrations → Private Apps
2. Create a private app named `DLT Deals Extractor`
3. Required scope: `crm.objects.deals.read`
4. Generate an access token

### How to use

Send the token in the `Authorization` header:

- Header name: `Authorization`
- Value: `Bearer <access_token>`

## Deals endpoint

### URL

`/crm/v3/objects/deals`

### Query parameters

- `limit` (number): page size, max supported by API
- `after` (string): pagination cursor
- `properties` (string): comma-separated list of deal properties
- `archived` (boolean): include archived records

Example request:

`GET https://api.hubapi.com/crm/v3/objects/deals?limit=100&after=CURSOR&archived=false&properties=dealname,dealstage,dealtype,amount,closedate`

## Response structure

The API returns JSON with `results` and a pagination `paging` object.

Example (abridged):

```json
{
  "id": "123",
  "properties": {
    "dealname": "New Business",
    "dealstage": "qualified",
    "amount": "25000",
    "closedate": "2024-04-15T00:00:00Z"
  },
  "createdAt": 1710000000000,
  "updatedAt": 1710100000000
}
```

Paginated list shape:

```json
{
  "results": [
    {
      "id": "123",
      "properties": {
        "dealname": "New Business",
        "dealstage": "qualified",
        "amount": "25000",
        "closedate": "2024-04-15T00:00:00Z"
      },
      "createdAt": 1710000000000,
      "updatedAt": 1710100000000
    }
  ],
  "paging": {
    "next": {
      "after": "CURSOR_TOKEN"
    }
  }
}
```

## Rate limits and retry strategy

HubSpot limits are account and plan dependent. This service assumes a conservative strategy:

- Target: 150 requests / 10 seconds
- On `429 Too Many Requests` and transient `5xx` errors:
  - Exponential backoff with jitter
  - Retry a limited number of times

Suggested backoff:

- 1s, 2s, 4s, 8s (max 4 retries)

## Error handling

Handle:

- 401/403: invalid token or insufficient scopes
- 429: rate limit exceeded
- 5xx: transient errors
- 4xx: malformed request

For all errors, log:

- HTTP status code
- request URL
- request correlation (scan id)
- response body (redact sensitive data)

## Deal properties

The service requests a configurable set of deal properties from:

`/crm/v3/objects/deals`

Typical deal properties (may vary by portal configuration):

- `dealname`
- `dealstage`
- `dealtype`
- `amount`
- `closedate`
- `description`

If a property is not available in the portal, the service should still ingest the deal with missing fields.

