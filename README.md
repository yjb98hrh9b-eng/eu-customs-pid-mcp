# eu-customs-pid-mcp 1.0.0

Local Shopify and WooCommerce catalog checks, fee estimates and CSV repair previews. MIT open core, Python 3.10+, no runtime dependencies.

[Try the local browser diagnostic](https://yjb98hrh9b-eng.github.io/eu-customs-pid-mcp/) · [Repository](https://github.com/yjb98hrh9b-eng/eu-customs-pid-mcp)

## Quick start

Run from the checkout. The installed console command is also available as eu-customs-pid-mcp.

~~~sh
python3 eu_customs_pid_mcp.py --self-test
python3 eu_customs_pid_mcp.py --validate-gtin 96385074
python3 eu_customs_pid_mcp.py --audit-csv products.csv --origin TR
python3 eu_customs_pid_mcp.py --repair-csv products.csv carrier.csv
python3 eu_customs_pid_mcp.py --calc-fees '[{"HS6":"610910","Origin_ISO2":"TR","SKU":"A"},{"HS6":"610910","Origin_ISO2":"TR","SKU":"B"}]' 150
python3 -m unittest discover -v
~~~

For MCP, launch Python with the absolute script path and no flags. Use trusted clients only. Tools can read local CSV paths and create new CSV files with the process's permissions. See the [skill](skills/eu-customs-pid-audit/SKILL.md) for tool calls.

Use UTF-8 comma-separated CSV, one product per record. Preserve leading zeros as text.

~~~csv
SKU,Vendor,Barcode,NS-PID,M-PID,HS6,Origin_ISO2
A,Example,96385074,DEFAULT,NA,610910,TR
~~~

Variant SKU, Variant Barcode, WooCommerce GTIN, Vendor/Brand and HS Code aliases are supported. Missing origins default to TR. Generated NS-PID and M-PID values are internal proposals. Verify against manufacturer records. The carrier export contains SKU, Origin_ISO2, HS6, S-PID, NS-PID, M-PID, LineKey and Review. It leaves invalid barcodes, missing classifications and unknown manufacturer IDs blank when no usable vendor exists. Review flagged records, confirm carrier mapping and check Y081 eligibility independently. GTIN checksum validation cannot verify assignment.

## Scenario assumptions

The supplied 1 November 2026 scenario references Regulation (EU) 2026/2152. Its legal scope, effective date and mandatory identifier rules have not been independently verified. Confirm with [EUR-Lex](https://eur-lex.europa.eu/) and your broker. For one consignment, compare distinct SKUs within each HS6_origin pair against one line per pair. Missing SKUs count separately. Assume €2 Union handling per line plus €3 duty through €150 inclusive. Above €150 the estimate covers only €2 handling. VAT, ordinary duties, exceptions and other fees are excluded. Monthly estimates repeat the same order.

EU Customs Ops Automated Studio uses AI-assisted development and automated checks. The [storefront](https://yjb98hrh9b-eng.github.io/eu-customs-pid-mcp/) lists optional paid services. Request confirmation before payment. Public issues must contain synthetic examples only.
