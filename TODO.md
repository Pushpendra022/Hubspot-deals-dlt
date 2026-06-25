# TODO - HubSpot DLT Deals ETL

- [ ] Create generated service structure (server, services, extraction, docs)
- [ ] Create docs templates:
  - [ ] docs/api-integration.md
  - [ ] docs/database-schema.md
  - [ ] docs/api-documentation.md
- [ ] Implement HubSpot API service (services/hubspot_api_service.py)
- [ ] Implement HubSpot deals data source with checkpointing (services/data_source.py)
- [ ] Implement extraction service orchestration (extraction_service.py or main app wiring)
- [ ] Add Docker + docker-compose for dev/stage/prod ports
- [ ] Add health endpoint + scan endpoints
- [ ] Add PostgreSQL schema + migration SQL
- [ ] Add environment config templates (.env.example)
- [ ] Add minimal README with setup/run instructions

