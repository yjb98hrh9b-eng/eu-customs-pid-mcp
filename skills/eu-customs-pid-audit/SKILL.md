---
name: eu-customs-pid-audit
description: Audit Shopify or WooCommerce CSV identifiers, preview repairs and estimate grouped EU parcel fees locally.
---

Use Python 3.10+ and preserve identifiers as strings. Work only on authorized CSVs. Start with a read-only audit.

~~~sh
python3 eu_customs_pid_mcp.py --audit-csv products.csv --origin TR
python3 eu_customs_pid_mcp.py --repair-csv products.csv reviewed.csv
~~~

Launch the script without arguments for stdio MCP. After initialization, send one JSON object per line.

~~~json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"validate_gtin_spid","arguments":{"code":"96385074"}}}
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"audit_catalog_pids_csv","arguments":{"csv_path":"products.csv"}}}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"calculate_eu_parcel_fees","arguments":{"items":[{"SKU":"A","HS6":"610910","Origin_ISO2":"TR"}],"consignment_eur":120}}}
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"repair_carrier_csv","arguments":{"csv_path":"products.csv","output_csv_path":"reviewed.csv"}}}
~~~

Report issues, proposed IDs and unresolved fields. Confirm origin, Y081 eligibility, real supplier/manufacturer identifiers, and full 8/10-digit CN/TARIC classification and procedure code before filing (HS6+origin grouping is only a simplified estimator). Reference acts: Regulation (EU) 2026/2108 and Delegated Regulation (EU) 2026/2152 (EUR 2 non-refundable Union Handling Fee from 1 Nov 2026; temporary EUR 3 B2C duty <= EUR 150 from 1 Jul 2026). Calculate each parcel separately. Never infer legal compliance, broker approval, or customs clearance guarantee from checksum or CSV check success.
