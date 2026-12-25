# eu-customs-pid-mcp 1.0.0
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-yjb98hrh9b-eng-eu-customs-pid-mcp-a9589260/badge.svg)](https://www.tensorblock.co/mcp/servers/github-yjb98hrh9b-eng-eu-customs-pid-mcp-a9589260)


Local Shopify and WooCommerce catalog checks, fee estimates and CSV repair previews. MIT, Python 3.10+, no runtime dependencies.

[Technical documentation](https://yjb98hrh9b-eng.github.io/eu-customs-pid-mcp/) · [MIT license](LICENSE)

> MIT open-source technical documentation and offline demo only. This GitHub Pages site does not host a storefront, process orders, or facilitate payments. AI-assisted automated engineering workflow.

## Quick start

Run from the repository directory. The installed console command is also available as eu-customs-pid-mcp.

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

---

## Managed 24h Batch Audits & Commercial Integration (AutoOps Studio)

Need a turnkey 24-hour batch run, custom automation adapter, or zero-macro Excel deliverable built on top of this MIT tool?

**EU Customs Low-Value Parcel PID & Tariff Preflight**

| Fixed-Price Package | Included Deliverable (24h turnaround) |
|---|---|
| **Tier 1 — Express Check ($29 / 24h)** | Preflight check up to 100 shipment CSV rows for format/checksum gaps and duty-scenario flags. |
| **Tier 2 — Batch Audit ($49 / 24h)** | Up to 500 rows cleaned + exception report + itemized EUR 150 parcel scenario table. |
| **Tier 3 — Reusable Register ($129 / 24h)** | Zero-macro formula `.xlsx` EU parcel preflight workbook + integration guide & schema validation. |

- **How ordering works (no upfront risk to either side):**
  1. Open a structured **[24h Commercial Service Request](https://github.com/yjb98hrh9b-eng/eu-customs-pid-mcp/issues/new?template=commercial_service_request.yml)** or email **`24vivo@proton.me`** (`Subject: eu-customs-pid-mcp — Tier`).
  2. Receive written scope confirmation + a locked invoice reference (`A-ORD-...`) supporting **`USDT (TRC20)`** directly or multi-chain **`USDC` (Base / Solana / Arbitrum / Polygon / Ethereum), `BTC`, `ETH`, `SOL`** via non-custodial settlement.
  3. **Custom production starts only after written scope agreement and verified prepayment.**
- **Disclosure:** AutoOps Studio is an async-only, AI-assisted engineering studio delivering deterministic, test-verified outputs (no voice/video calls; no legal/regulatory certification).

### Instant 1-Click Multi-Chain Checkout (Non-Custodial — ATLOS)

Pay directly in **`USDT` / `USDC` / `DAI` / `PYUSD` / `ETH` / `BNB`** (Ethereum, Base, Arbitrum, Polygon, BNB Smart Chain, and TRON where enabled — zero custodial account, direct non-custodial smart-contract checkout via ATLOS):

- **[Buy Ready-Made Pro Pack — $19 USD](https://atlos.io/payment/Yph0njr7p2CkB2)** (`A-SKU-CUSTOMS-19`): EU Customs 2026 Parcel PID & Duty Calculator Pro (4-tab zero-macro `.xlsx`).
- **[Prepay 24h Managed Batch Audit / Custom Integration — $49 USD](https://atlos.io/payment/PJG7iyBjpEWLhE)** (`A-SKU-BATCH-49`): Confirm dataset/scope first via [Commercial Issue Form](https://github.com/yjb98hrh9b-eng/eu-customs-pid-mcp/issues/new?template=commercial_service_request.yml) or `24vivo@proton.me` before custom production starts.
- After checkout completes, email your ATLOS Order/Tx reference to **`24vivo@proton.me`** (`Subject: A-SKU-CUSTOMS-19 Delivery`) for instant pack fulfillment.
