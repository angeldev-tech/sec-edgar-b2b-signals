# SEC EDGAR Form D & 8-K B2B Funding & Trigger Signals (+ MCP Server)

Production B2B intelligence Apify Actor and Model Context Protocol (MCP) server that extracts real-time private placement funding rounds (**Form D**) and material corporate trigger events (**Form 8-K**) directly from official SEC EDGAR APIs (`efts.sec.gov` and `data.sec.gov`) with zero proxy or third-party API key requirements.

## Key Capabilities

1. **Form D Private Placement Extraction**: Parses SEC `primary_doc.xml` to extract issuer metadata (CIK, entity type, incorporation state, jurisdiction), total offering amount, amount sold, remaining amount, first sale date, industry group, and executive/related-person contacts.
2. **Form 8-K B2B Trigger Classification**: Maps SEC 8-K item codes (`1.01` Material Agreement, `2.01` Acquisition/Disposition, `5.02` Executive/Director Change, `7.01` Reg FD, `8.01` Other Events) to actionable B2B sales & investment triggers.
3. **Pay-Per-Event (PPE) Instrumentation**:
   - `actor-start`: `$0.005` per run
   - `signal-record`: `$0.004` per normalized B2B signal record (`$4.00 / 1,000` records)
4. **Native MCP Server (`stdio` JSON-RPC 2.0)**: Exposes 4 typed tools for AI agents:
   - `search_sec_funding_signals`
   - `search_sec_material_events`
   - `get_company_filings`
   - `parse_form_d_xml`

## Local Usage

### Run the Actor CLI
```bash
python3 -m src.actor --input '{"formTypes": ["D", "8-K"], "query": "software", "maxRecords": 10}' --output out/signals.json
```

### Run the MCP Server (stdio)
```bash
python3 -m src.mcp_server
```

### Run Automated Tests
```bash
python3 -m pytest -v
```
