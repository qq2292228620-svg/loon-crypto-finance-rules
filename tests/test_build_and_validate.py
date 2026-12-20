#!/usr/bin/env python3
"""Unit tests for scripts/build_and_validate.py (zero external dependencies)."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_and_validate as bv  # noqa: E402


class TestDomainAndRuleValidation(unittest.TestCase):
    def test_valid_domain_and_suffix(self) -> None:
        e1 = bv.validate_rule_line("DOMAIN,api.okx.com", "OKX", "OKX.list", 1)
        e2 = bv.validate_rule_line("DOMAIN-SUFFIX,paypal.co.uk", "PayPal", "PayPal.list", 2)
        self.assertEqual(e1.raw, "DOMAIN,api.okx.com")
        self.assertEqual(e2.raw, "DOMAIN-SUFFIX,paypal.co.uk")

    def test_rejects_public_suffixes(self) -> None:
        for suffix in (
            "co.uk",
            "com.cn",
            "github.io",
            "onelink.me",
            "ghost.io",
            "ada.support",
            "app.link",
            "smooch.io",
            "salesforce-scrt.com",
            "statuspage.io",
            "sjv.io",
            "firebaseio.com",
            "gonexuslite.com",
            "aliyuncs.com",
            "oss-accelerate.aliyuncs.com",
            "udesk.cn",
            "geetest.com",
            "sumsub.com",
            "stripe.com",
        ):
            with self.subTest(suffix=suffix):
                with self.assertRaises(ValueError):
                    bv.validate_rule_line(f"DOMAIN-SUFFIX,{suffix}", "Test", "Test.list", 1)

    def test_rejects_forbidden_rule_types(self) -> None:
        for line in ("DOMAIN-KEYWORD,paypal", "USER-AGENT,PayPal*"):
            with self.subTest(line=line):
                with self.assertRaises(ValueError):
                    bv.validate_rule_line(line, "Test", "Test.list", 1)

    def test_rejects_invalid_domains_and_punycode(self) -> None:
        bad_domains = [
            "EXAMPLE.COM",
            "1.2",
            "example.123",
            "a" * 64 + ".com",
            "example.xn--a--b",
            "example.xn--9999999",
            "example.xn--",
            "-bad.com",
            "singlelabel",
        ]
        for dom in bad_domains:
            with self.subTest(domain=dom):
                with self.assertRaises(ValueError):
                    bv.validate_rule_line(f"DOMAIN-SUFFIX,{dom}", "Test", "Test.list", 1)

    def test_valid_punycode_accepted(self) -> None:
        # "münchen" -> "xn--mnchen-3ya"
        e = bv.validate_rule_line("DOMAIN-SUFFIX,xn--mnchen-3ya.de", "Test", "Test.list", 1)
        self.assertEqual(e.value, "xn--mnchen-3ya.de")

    def test_rejects_hardcoded_policy_or_whitespace(self) -> None:
        for line in (
            "DOMAIN-SUFFIX,okx.com,PROXY",
            " DOMAIN-SUFFIX,okx.com",
            "DOMAIN-SUFFIX, okx.com",
        ):
            with self.subTest(line=line):
                with self.assertRaises(ValueError):
                    bv.validate_rule_line(line, "OKX", "OKX.list", 1)


class TestIpCidrValidation(unittest.TestCase):
    def test_valid_global_cidr_requires_no_resolve(self) -> None:
        e4 = bv.validate_rule_line("IP-CIDR,1.1.1.0/24,no-resolve", "CF", "CF.list", 1)
        e6 = bv.validate_rule_line("IP-CIDR6,2606:4700:4700::/48,no-resolve", "CF", "CF.list", 2)
        self.assertEqual(e4.option, "no-resolve")
        self.assertEqual(e6.option, "no-resolve")

    def test_rejects_dangerous_and_malformed_cidrs(self) -> None:
        bad_rules = [
            "IP-CIDR,8.8.8.8/32",  # missing no-resolve
            "IP-CIDR,0.0.0.0/0,no-resolve",
            "IP-CIDR,0.0.0.0/1,no-resolve",
            "IP-CIDR,128.0.0.0/1,no-resolve",
            "IP-CIDR,10.0.0.0/8,no-resolve",
            "IP-CIDR,100.64.0.0/10,no-resolve",
            "IP-CIDR,127.0.0.1/32,no-resolve",
            "IP-CIDR,224.0.0.0/4,no-resolve",
            "IP-CIDR,239.255.255.250/32,no-resolve",
            "IP-CIDR,1.2.3.4/24,no-resolve",  # host bits set
            "IP-CIDR,999.999.999.999/32,no-resolve",
            "IP-CIDR6,2000::/3,no-resolve",  # overly broad
            "IP-CIDR6,ff02::1/128,no-resolve",  # multicast
            "IP-CIDR6,::ffff:8.8.8.8/128,no-resolve",  # mapped
            "IP-CIDR6,2606:4700:4700::0000/48,no-resolve",  # non-canonical
            "IP-CIDR6,2001:db8::/32,no-resolve",  # documentation bogon
        ]
        for rule in bad_rules:
            with self.subTest(rule=rule):
                with self.assertRaises(ValueError):
                    bv.validate_rule_line(rule, "Net", "Net.list", 1)


class TestFileParsingAndConflicts(unittest.TestCase):
    def test_rejects_bom_crlf_missing_trailing_lf_and_bad_utf8(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            cases = [
                ("bom.list", b"\xef\xbb\xbf# Target Policy Group: UK\nDOMAIN-SUFFIX,okx.com\n"),
                ("crlf.list", b"# Target Policy Group: UK\r\nDOMAIN-SUFFIX,okx.com\r\n"),
                ("nolf.list", b"# Target Policy Group: UK\nDOMAIN-SUFFIX,okx.com"),
                ("badutf8.list", b"# Target Policy Group: UK\n\xff\xfe\n"),
            ]
            for name, payload in cases:
                with self.subTest(name=name):
                    p = base / name
                    p.write_bytes(payload)
                    with self.assertRaises(ValueError):
                        bv.parse_service_file(p, "Test", expected_policy="UK")

    def test_policy_header_mismatch_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "svc.list"
            p.write_bytes(b"# Target Policy Group: EU\nDOMAIN-SUFFIX,okx.com\n")
            with self.assertRaises(ValueError):
                bv.parse_service_file(p, "Test", expected_policy="UK")

    def test_intra_and_cross_bundle_overlaps_rejected(self) -> None:
        a = bv.RuleEntry("DOMAIN", "api.maya.ph", None, "A", "A.list", 1)
        b = bv.RuleEntry("DOMAIN-SUFFIX", "maya.ph", None, "B", "B.list", 1)
        with self.assertRaises(ValueError):
            bv.check_intra_bundle_redundancy("Bundle", [a, b])
        with self.assertRaises(ValueError):
            bv.check_cross_bundle_conflicts({"G1": [a], "G2": [b]})

    def test_orphan_detection_catches_non_list_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rules_dir = Path(td) / "rules"
            services_dir = rules_dir / "services"
            services_dir.mkdir(parents=True)
            (services_dir / "OKX.list").write_bytes(b"# Target Policy Group: EU\nDOMAIN-SUFFIX,okx.com\n")
            (services_dir / "stray.txt").write_bytes(b"oops\n")
            bundles = [{"output": rules_dir / "EU.list", "policy_hint": "EU", "services": [("OKX", "OKX.list")]}]
            with self.assertRaises(ValueError):
                bv.check_orphan_files(rules_dir=rules_dir, services_dir=services_dir, bundles=bundles)


class TestLiveAuditSemantics(unittest.TestCase):
    def _mock_doh_factory(self, payload: dict):
        raw = json.dumps(payload).encode("utf-8")

        def _factory(*_args, **_kwargs) -> mock.MagicMock:
            cm = mock.MagicMock()
            cm.__enter__.return_value = io.BytesIO(raw)
            cm.__exit__.return_value = False
            return cm

        return _factory

    def test_dangling_cname_only_is_not_live(self) -> None:
        # type=5 is CNAME without any type=1 (A) or type=28 (AAAA)
        payload = {"Status": 0, "Answer": [{"type": 5, "data": "dead.invalid."}]}
        with mock.patch("urllib.request.urlopen", side_effect=self._mock_doh_factory(payload)):
            status, ips = bv.doh_resolve_ips("dangling.example.com")
        self.assertEqual(status, "NXDOMAIN")
        self.assertEqual(ips, [])

    def test_known_parking_ip_flagged_as_parked(self) -> None:
        payload = {"Status": 0, "Answer": [{"type": 1, "data": "99.83.224.181"}]}
        with mock.patch("urllib.request.urlopen", side_effect=self._mock_doh_factory(payload)):
            status, ips = bv.doh_resolve_ips("parked.example.com")
        self.assertEqual(status, "PARKED")
        self.assertEqual(ips, ["99.83.224.181"])

    def test_timeout_reports_network_error_not_nxdomain(self) -> None:
        with mock.patch("urllib.request.urlopen", side_effect=TimeoutError("timed out")):
            status, ips = bv.doh_resolve_ips("paypal.com")
        self.assertEqual(status, "NETWORK_ERROR")
        self.assertEqual(ips, [])

    def test_partial_a_failure_with_empty_aaaa_reports_network_error(self) -> None:
        # First query (A) fails twice, second query (AAAA) returns empty NOERROR -> must not misreport NXDOMAIN
        empty_aaaa = self._mock_doh_factory({"Status": 0, "Answer": []})()
        with mock.patch(
            "urllib.request.urlopen",
            side_effect=[TimeoutError("a1"), TimeoutError("a2"), empty_aaaa],
        ):
            status, ips = bv.doh_resolve_ips("ipv4only.example.com")
        self.assertEqual(status, "NETWORK_ERROR")
        self.assertEqual(ips, [])


if __name__ == "__main__":
    unittest.main()
