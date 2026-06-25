# HubSpot Deals ETL (DLT)

This repository contains an ETL service that extracts HubSpot Deals from CRM API v3 and stores them in PostgreSQL.

## Quick start

1) Create environment file

Copy `.env.example` to `.env` and fill values for PostgreSQL and HubSpot.

2) Start services

- Dev: `docker compose up --build`

3) Health

- `http://localhost:5200/health`

## Notes

- Never commit HubSpot access tokens.
- Configure your HubSpot private app with scope `crm.objects.deals.read`.

