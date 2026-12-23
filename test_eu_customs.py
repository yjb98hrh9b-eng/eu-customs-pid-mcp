import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import eu_customs_pid_mcp as m


class Tests(unittest.TestCase):
    def test_gtins(self):
        for code in ["96385074", "036000291452", "4006381333931", "10012345000017"]:
            self.assertTrue(m.validate_gtin_spid(code)["valid"])
            self.assertFalse(m.validate_gtin_spid(code[:-1]+"0")["valid"])
        self.assertIn("Y081", m.validate_gtin_spid("")["note"])

    def test_rates(self):
        items = [dict(HS6="123456", Origin_ISO2=x, SKU=str(i)) for i, x in enumerate(["TR", "TR", "FR"])]
        for amount, rate in [(150, 5), (150.01, 2)]:
            out = m.calculate_eu_parcel_fees(items + items, amount)
            self.assertEqual((out["grouped_eur"], out["naive_eur"], out["monthly_100_eur"],
                              out["monthly_1000_eur"]), (2*rate, 3*rate, 100*rate, 1000*rate))

    def test_bad_hs(self):
        with self.assertRaises(ValueError):
            m.calculate_eu_parcel_fees([{"HS6": "123", "Origin_ISO2": "TR"}], 10)

    def test_repair(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d:
            src, dst = Path(d)/"in.csv", Path(d)/"out.csv"
            src.write_text('Variant SKU,Vendor,Variant Barcode,NS-PID,M-PID,Variant HS Code\nX,"Ace, Co",96385075,test,000,\n')
            row = m.audit_catalog_pids_csv(src)["rows"][0]
            self.assertEqual(len(row["issues"]), 4)
            m.repair_carrier_csv(src, dst)
            with dst.open() as f:
                out = next(csv.DictReader(f))
            self.assertEqual(out, row["preview"])
            self.assertEqual((out["NS-PID"], out["M-PID"], out["S-PID"]), ("NS-ACE-X-1", "MPID-TR-ACECO", ""))
            with self.assertRaises(FileExistsError):
                m.repair_carrier_csv(src, dst)

    def test_woo(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d:
            src = Path(d)/"woo.csv"
            src.write_text('SKU,"GTIN, UPC, EAN, or ISBN",NS-PID,M-PID,HS6\nA,96385074,AB,CD,012345\n')
            self.assertEqual(m.audit_catalog_pids_csv(src)["flagged_rows"], 0)

    def test_stdio(self):
        methods = ["initialize", "notifications/initialized", "ping", "tools/list", "tools/call", "unknown"]
        messages = [dict(jsonrpc="2.0", method=name, id=i) for i, name in enumerate(methods)]
        del messages[1]["id"]
        messages[4]["params"] = dict(name="validate_gtin_spid", arguments=dict(code="96385074"))
        data = "{\n" + "\n".join(map(json.dumps, messages))
        output = subprocess.check_output([sys.executable, "-B", m.__file__], input=data, text=True)
        replies = list(map(json.loads, output.splitlines()))
        self.assertEqual([x["id"] for x in replies], [None, 0, 2, 3, 4, 5])
        self.assertEqual(replies[0]["error"]["code"], -32700)
        self.assertEqual(replies[1]["result"]["serverInfo"]["version"], "1.0.0")
        self.assertEqual(len(replies[3]["result"]["tools"]), 4)
        self.assertTrue(json.loads(replies[4]["result"]["content"][0]["text"])["valid"])
        self.assertEqual(replies[5]["error"]["code"], -32601)
