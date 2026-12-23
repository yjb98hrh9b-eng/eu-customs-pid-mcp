"""Offline catalog diagnostics and simplified EU parcel fee estimator.

Primary EU acts cited for pre-filing reference:
- Regulation (EU) 2026/2108 and Commission Delegated Regulation (EU) 2026/2152
  (EUR 2 non-refundable Union Handling Fee per import declaration tariff line from 1 Nov 2026).
- Temporary EUR 3 flat customs duty on B2C consignments <= EUR 150 from 1 Jul 2026.

Technical diagnostics only: HS6 + Origin_ISO2 grouping is a simplified estimator,
synthetic NS-PID/M-PID proposals are internal placeholders (never official manufacturer IDs
without supplier verification), and checks do NOT constitute legal advice, customs broker
sign-off, guaranteed compliance, or customs clearance approval.
"""
import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path

VERSION = "1.0.0"
BAD = set("N/A NA 0 000 NONE NULL - DEFAULT TEST".split()) | {""}


def validate_gtin_spid(code):
    """Check a string GTIN, preserving leading zeros."""
    code = code.strip()
    if code.upper() in ("", "NO-BARCODE", "NO BARCODE"):
        return dict(valid=False, issue="NO_BARCODE", note="Verify Y081 exemption eligibility.")
    shape = len(code) in (8, 12, 13, 14) and code.isascii() and code.isdigit()
    if shape:
        digit = -sum(int(c) * (3 if i % 2 == 0 else 1)
                     for i, c in enumerate(code[-2::-1])) % 10
        if digit == int(code[-1]):
            return dict(valid=True, issue=None)
    return dict(valid=False, issue="INVALID_S_PID_CHECK_DIGIT")


def norm(s):
    return re.sub("[^A-Z0-9]", "", s.upper())


def get(row, aliases):
    fields = {norm(k): str(v).strip() for k, v in row.items()}
    return next((fields[k] for k in aliases.split() if fields.get(k)), "")


def country(value):
    value = value.strip().upper()
    if not re.fullmatch("[A-Z]{2}", value):
        raise ValueError("Expected two-letter origin")
    return value


def calculate_eu_parcel_fees(items, consignment_eur):
    """Estimate grouped versus per-SKU fees for one parcel."""
    if type(consignment_eur) not in (int, float) or not math.isfinite(consignment_eur) or consignment_eur < 0:
        raise ValueError("Invalid consignment value")
    keys, skus = set(), set()
    for i, item in enumerate(items):
        hs = get(item, "HS6 HSCODE")
        if not re.fullmatch("[0-9]{6}", hs):
            raise ValueError("Expected six-digit HS6")
        key = hs + "_" + country(get(item, "ORIGINISO2 ORIGIN COUNTRYOFORIGIN"))
        keys.add(key)
        skus.add((key, get(item, "SKU VARIANTSKU") or i))
    rate = 5 if consignment_eur <= 150 else 2
    saved = rate * (len(skus) - len(keys))
    return dict(line_keys=sorted(keys), tariff_lines=len(keys), naive_lines=len(skus),
                rate_eur=rate, grouped_eur=rate * len(keys), naive_eur=rate * len(skus),
                savings_eur=saved, monthly_100_eur=100 * saved, monthly_1000_eur=1000 * saved)


def scan(csv_path, origin_iso2, target=None):
    fallback = country(origin_iso2)
    if Path(csv_path).suffix.lower() != ".csv":
        raise ValueError("Expected .csv input")
    rows = []
    with open(csv_path, encoding="utf-8-sig", newline="") as src:
        reader = csv.DictReader(src, strict=True)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("Missing or duplicate CSV headers")
        for i, row in enumerate(reader, 1):
            if None in row or None in row.values():
                raise ValueError(f"Bad CSV width at record {i}")
            sku = get(row, "VARIANTSKU SKU ID HANDLE") or str(i)
            vendor = norm(get(row, "VENDOR BRAND BRANDS MANUFACTURER"))
            iso = country(get(row, "ORIGINISO2 ORIGIN COUNTRYOFORIGIN VARIANTCOUNTRYOFORIGIN") or fallback)
            hs = get(row, "HS6 HSCODE VARIANTHSCODE HARMONIZEDSYSTEMCODE")
            sp = get(row, "SPID VARIANTBARCODE BARCODE GTIN GTINUPCEANORISBN EAN UPC")
            ns, mp = get(row, "NSPID"), get(row, "MPID")
            check = validate_gtin_spid(sp)
            issues = [] if check["valid"] else [check["issue"]]
            if ns.upper() in BAD:
                issues.append("BLACKLISTED_NS_PID")
                ns = f"NS-{(vendor+'XXX')[:3]}-{norm(sku) or i}-{i}"
            if mp.upper() in BAD:
                issues.append("BLACKLISTED_M_PID")
                mp = f"MPID-{iso}-{vendor}" if vendor and vendor not in BAD else ""
            if not re.fullmatch("[0-9]{6}", hs):
                issues.append("MISSING_HS6")
                hs = ""
            preview = {"SKU": sku, "Origin_ISO2": iso, "HS6": hs,
                       "S-PID": sp if check["valid"] else "", "NS-PID": ns,
                       "M-PID": mp, "LineKey": hs + "_" + iso if hs else "",
                       "Review": "|".join(issues)}
            rows.append(dict(record=i, issues=issues, preview=preview, note=check.get("note", "")))
    if target is not None:
        if Path(target).suffix.lower() != ".csv" or not rows:
            raise ValueError("Require .csv destination and nonempty catalog")
        with open(target, "x", encoding="utf-8", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=list(rows[0]["preview"]))
            writer.writeheader()
            for row in rows:
                writer.writerow({k: "'" + v if v.startswith(("=", "+", "-", "@")) else v
                                 for k, v in row["preview"].items()})
    return dict(total_rows=len(rows), flagged_rows=sum(bool(r["issues"]) for r in rows), rows=rows)


def audit_catalog_pids_csv(csv_path, origin_iso2="TR"):
    """Audit local CSV and preview proposed identifier repairs."""
    return scan(csv_path, origin_iso2)


def repair_carrier_csv(csv_path, output_csv_path, origin_iso2="TR"):
    """Create new carrier CSV. Review proposed IDs and unresolved fields before use."""
    report = scan(csv_path, origin_iso2, output_csv_path)
    return dict(output_csv_path=output_csv_path, total_rows=report["total_rows"],
                flagged_rows=report["flagged_rows"])


TOOLS = [validate_gtin_spid, audit_catalog_pids_csv, calculate_eu_parcel_fees, repair_carrier_csv]


def schema(fn):
    names = fn.__code__.co_varnames[:fn.__code__.co_argcount]
    props = {k: {"type": "string"} for k in names}
    if "items" in props:
        props = {"items": {"type": "array", "items": {"type": "object",
                 "properties": {k: {"type": "string"} for k in ("HS6", "Origin_ISO2", "SKU")},
                 "required": ["HS6", "Origin_ISO2"]}}, "consignment_eur": {"type": "number", "minimum": 0}}
    return dict(name=fn.__name__, description=fn.__doc__, inputSchema=dict(
        type="object", properties=props, required=[k for k in names if k != "origin_iso2"],
        additionalProperties=False))


def rpc(req):
    reply = {"jsonrpc": "2.0", "id": req.get("id") if isinstance(req, dict) else None}

    def error(code, message):
        return dict(reply, error=dict(code=code, message=message))

    if not isinstance(req, dict) or req.get("jsonrpc") != "2.0" or not isinstance(req.get("method"), str):
        return error(-32600, "Invalid Request")
    if "id" not in req:
        return None
    method, p = req["method"], req.get("params", {})
    if not isinstance(p, dict):
        return error(-32602, "Invalid params")
    if method == "initialize":
        version = p.get("protocolVersion")
        result = dict(protocolVersion=version if version in ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25") else "2025-06-18",
                      capabilities={"tools": {}}, serverInfo=dict(name="eu-customs-pid-mcp", version=VERSION))
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = dict(tools=list(map(schema, TOOLS)))
    elif method == "tools/call":
        fn = next((f for f in TOOLS if f.__name__ == p.get("name")), None)
        args = p.get("arguments", {})
        if not fn or not isinstance(args, dict):
            return error(-32602, "Unknown tool or invalid arguments")
        try:
            if any(not isinstance(v, str) for k, v in args.items() if k not in ("items", "consignment_eur")):
                raise TypeError("Expected string")
            if "items" in args and not isinstance(args["items"], list):
                raise TypeError("Expected array")
            data = fn(**args)
            result = dict(content=[dict(type="text", text=json.dumps(data))], isError=False)
        except (TypeError, AttributeError, OverflowError):
            return error(-32602, "Invalid arguments")
        except (ValueError, OSError, csv.Error) as exc:
            result = dict(content=[dict(type="text", text=str(exc))], isError=True)
    else:
        return error(-32601, "Method not found")
    return dict(reply, result=result)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--origin", default="TR")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--self-test", action="store_true")
    group.add_argument("--validate-gtin")
    group.add_argument("--audit-csv")
    group.add_argument("--repair-csv", nargs=2, metavar=("INPUT", "OUTPUT"))
    group.add_argument("--calc-fees", nargs=2, metavar=("ITEMS_JSON", "EUR"))
    a = parser.parse_args()
    try:
        if a.self_test:
            if not validate_gtin_spid("4006381333931")["valid"] or validate_gtin_spid("4006381333932")["valid"]:
                raise ValueError("GTIN test failed")
            result = {"self_test": "PASS"}
        elif a.validate_gtin is not None:
            result = validate_gtin_spid(a.validate_gtin)
        elif a.audit_csv:
            result = audit_catalog_pids_csv(a.audit_csv, a.origin)
        elif a.repair_csv:
            result = repair_carrier_csv(*a.repair_csv, a.origin)
        elif a.calc_fees:
            result = calculate_eu_parcel_fees(json.loads(a.calc_fees[0]), float(a.calc_fees[1]))
        else:
            for line in sys.stdin:
                try:
                    reply = rpc(json.loads(line))
                except (ValueError, RecursionError):
                    reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
                if reply is not None:
                    print(json.dumps(reply), flush=True)
            return
        print(json.dumps(result, indent=2))
    except (ValueError, OSError, csv.Error, AttributeError, TypeError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
