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

## Primary-source regulatory context & qualifications

Reference acts consulted on EUR-Lex / European Commission portals:
- **Regulation (EU) 2026/2108** & **Commission Delegated Regulation (EU) 2026/2152** — establish the **EUR 2 non-refundable Union Handling Fee** per import customs declaration tariff line item from **1 November 2026** (no value threshold).
- Temporary **EUR 3 flat customs duty** applies to B2C consignments valued `<= EUR 150` from **1 July 2026**.

**Important qualifications (no legal certification):**
- Grouping by `HS6_origin` is a **simplified technical pre-filing estimator** only. Actual customs declaration tariff-line grouping depends on full 8/10-digit CN/TARIC code, customs procedure code, H7/IOSS vs H1 schema, and member-state/carrier/broker filing rules.
- Generated `NS-PID` and `M-PID` strings are **internal placeholders only** — never official manufacturer identifiers unless verified against supplier documentation.
- Missing SKUs count separately. Assume €2 Union handling per line plus €3 duty through €150 inclusive; above €150 only €2 handling is modeled. VAT, ordinary duties, exemptions, and other carrier/broker fees are excluded. Monthly estimates repeat the same parcel.
- Passing local checksum or CSV checks **does NOT constitute legal advice, customs broker sign-off, guaranteed compliance, or customs clearance approval**. Confirm with [EUR-Lex](https://eur-lex.europa.eu/) and your licensed customs broker before filing.

EU Customs Ops Automated Studio uses AI-assisted development and automated checks. The [storefront](https://yjb98hrh9b-eng.github.io/eu-customs-pid-mcp/) lists optional paid services. **Payment-first policy:** confirm scope first; custom production starts only after verified advance USDT (TRC20) payment (the browser CSV check is free). Public issues must contain synthetic examples only.
