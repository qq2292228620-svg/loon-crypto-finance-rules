#!/usr/bin/env python3
"""Build and strictly validate Loon remote rule lists from per-service sources."""

from __future__ import annotations

import argparse
import concurrent.futures
import ipaddress
import json
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVICES_DIR = ROOT / "rules" / "services"
RULES_DIR = ROOT / "rules"

ALLOWED_TYPES = ("DOMAIN", "DOMAIN-SUFFIX", "IP-CIDR", "IP-CIDR6")
TYPE_ORDER = {rule_type: idx for idx, rule_type in enumerate(ALLOWED_TYPES)}
DISALLOWED_REASON = {
    "DOMAIN-KEYWORD": "broad substring match risks false positives and phishing hijack",
    "USER-AGENT": "ineffective on HTTPS without MitM and breaks SSL-pinned financial apps",
}

LABEL_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
TLD_RE = re.compile(r"^(?:[a-z]{2,63}|xn--[a-z0-9-]{1,59})$")
POLICY_HEADER_RE = re.compile(r"^# Target Policy Group: (.+)$")

DISALLOWED_PUBLIC_SUFFIXES = frozenset(
    {
        "co.uk",
        "org.uk",
        "ac.uk",
        "gov.uk",
        "me.uk",
        "com.cn",
        "net.cn",
        "org.cn",
        "gov.cn",
        "com.au",
        "co.jp",
        "com.hk",
        "com.sg",
        "com.tw",
        "com.ph",
        "com.br",
        "co.kr",
        "co.nz",
        "co.in",
        "com.mx",
        "com.tr",
        "github.io",
        "pages.dev",
        "vercel.app",
        "netlify.app",
        "herokuapp.com",
        "appspot.com",
        "amazonaws.com",
        "cloudfront.net",
        "workers.dev",
        "ghost.io",
        "onelink.me",
        "zendesk.com",
        "ada.support",
        "statuspage.io",
        "pxf.io",
        "s3.amazonaws.com",
        "intercom.io",
        "helpshift.com",
        "freshdesk.com",
        "customlinks.appsflyer.com",
        "app.link",
        "gitbook.io",
        "smooch.io",
        "firebaseapp.com",
        "r2.cloudflarestorage.com",
        "salesforce.com",
        "salesforce-scrt.com",
        "my.site.com",
        "force.com",
        "sjv.io",
        "firebaseio.com",
        "gonexuslite.com",
        "aliyuncs.com",
        "oss-accelerate.aliyuncs.com",
        "oss-ap-southeast-1.aliyuncs.com",
        "oss-cn-hangzhou.aliyuncs.com",
        "udesk.cn",
        "geetest.com",
        "qq.com",
        "wechatpay.cn",
        "jsdelivr.net",
        "unpkg.com",
        "mas.gov.sg",
        "gov.sg",
        "stripe.com",
        "adyen.com",
        "checkout.com",
        "sumsub.com",
        "onfido.com",
        "jumio.com",
        "sentry.io",
        "sensorsdata.cn",
        "appsflyer.com",
    }
)

BOGON_V4 = (
    ipaddress.IPv4Network("0.0.0.0/8"),
    ipaddress.IPv4Network("10.0.0.0/8"),
    ipaddress.IPv4Network("100.64.0.0/10"),
    ipaddress.IPv4Network("127.0.0.0/8"),
    ipaddress.IPv4Network("169.254.0.0/16"),
    ipaddress.IPv4Network("172.16.0.0/12"),
    ipaddress.IPv4Network("192.0.0.0/24"),
    ipaddress.IPv4Network("192.0.2.0/24"),
    ipaddress.IPv4Network("192.168.0.0/16"),
    ipaddress.IPv4Network("198.18.0.0/15"),
    ipaddress.IPv4Network("198.51.100.0/24"),
    ipaddress.IPv4Network("203.0.113.0/24"),
    ipaddress.IPv4Network("224.0.0.0/4"),
    ipaddress.IPv4Network("240.0.0.0/4"),
)

BOGON_V6 = (
    ipaddress.IPv6Network("::/128"),
    ipaddress.IPv6Network("::1/128"),
    ipaddress.IPv6Network("::ffff:0:0/96"),
    ipaddress.IPv6Network("100::/64"),
    ipaddress.IPv6Network("2001:db8::/32"),
    ipaddress.IPv6Network("fc00::/7"),
    ipaddress.IPv6Network("fe80::/10"),
    ipaddress.IPv6Network("ff00::/8"),
)

KNOWN_PARKING_IPS = frozenset(
    {
        "3.33.130.190",
        "3.33.139.32",
        "15.197.148.33",
        "99.83.176.46",
        "99.83.224.181",
        "166.117.53.61",
        "170.33.12.185",
    }
)

# Representative prefixes for suffix live-audit probing (prioritize active service hosts first)
LIVE_PROBE_PREFIXES = (
    "api.",
    "www.",
    "",
    "api2.",
    "api3.",
    "api-web.",
    "api-app-slow.",
    "conf.",
    "ant.",
    "tiger.",
    "log.",
    "link.",
    "web3.",
    "sc-datasink.",
    "static.",
    "static-web.",
    "img.",
    "cdn.",
    "s1.",
    "rpc.",
    "oauth.",
    "node.",
    "share.",
    "my.",
    "epl.",
    "payments.",
    "pay.",
    "wallet.",
    "ton-connect-bridge.",
    "newshare.",
)

BUNDLES = [
    {
        "output": RULES_DIR / "UK_Crypto_Wallet.list",
        "title": "UK Crypto, Wallet, PayPal & Banking Rules (英国自选)",
        "policy_hint": "英国自选",
        "services": [
            ("Altery", "Altery.list"),
            ("Bitget Wallet (BitKeep)", "BitgetWallet.list"),
            ("Krak & Kraken", "Krak_Kraken.list"),
            ("Lloyds Bank", "LloydsBank.list"),
            ("PayPal (UK & Core)", "PayPal.list"),
            ("Zopa Bank", "Zopa.list"),
        ],
    },
    {
        "output": RULES_DIR / "EU_Exchanges.list",
        "title": "EU MiCA Exchanges Rules (欧盟自选)",
        "policy_hint": "欧盟自选",
        "services": [
            ("OKX", "OKX.list"),
            ("Bybit", "Bybit.list"),
        ],
    },
    {
        "output": RULES_DIR / "Niche_Finance.list",
        "title": "Niche Finance Rules (小众)",
        "policy_hint": "小众",
        "services": [
            ("Maya (Philippines Bank / PayMaya)", "Maya.list"),
            ("Ethena Pay", "EthenaPay.list"),
        ],
    },
    {
        "output": RULES_DIR / "SG_Finance.list",
        "title": "Singapore Finance Rules (新加坡自选)",
        "policy_hint": "新加坡自选",
        "services": [
            ("Starryblu", "Starryblu.list"),
        ],
    },
    {
        "output": RULES_DIR / "Binance.list",
        "title": "Binance Rules (币安自选)",
        "policy_hint": "币安自选",
        "services": [
            ("Binance", "Binance.list"),
        ],
    },
]


@dataclass(frozen=True)
class RuleEntry:
    rule_type: str
    value: str
    option: str | None
    service: str
    source: str
    lineno: int

    @property
    def raw(self) -> str:
        if self.option:
            return f"{self.rule_type},{self.value},{self.option}"
        return f"{self.rule_type},{self.value}"


def validate_domain(domain: str, rule_type: str, source: str, lineno: int) -> None:
    if len(domain) > 253 or domain != domain.lower():
        raise ValueError(f"{source}:{lineno}: invalid domain {domain!r}")
    labels = domain.split(".")
    if len(labels) < 2:
        raise ValueError(f"{source}:{lineno}: domain must have at least 2 labels: {domain!r}")
    for label in labels:
        if not LABEL_RE.match(label):
            raise ValueError(f"{source}:{lineno}: invalid RFC 1035 label {label!r} in {domain!r}")
        if label.startswith("xn--"):
            payload = label[4:]
            if not payload:
                raise ValueError(f"{source}:{lineno}: empty punycode label {label!r} in {domain!r}")
            try:
                decoded = payload.encode("ascii").decode("punycode")
            except UnicodeError as exc:
                raise ValueError(
                    f"{source}:{lineno}: invalid punycode label {label!r} in {domain!r}: {exc}"
                ) from exc
            if decoded.encode("punycode").decode("ascii").lower() != payload:
                raise ValueError(
                    f"{source}:{lineno}: non-canonical punycode label {label!r} in {domain!r}"
                )
    if not TLD_RE.match(labels[-1]):
        raise ValueError(f"{source}:{lineno}: invalid or numeric TLD {labels[-1]!r} in {domain!r}")
    if rule_type == "DOMAIN-SUFFIX" and domain in DISALLOWED_PUBLIC_SUFFIXES:
        raise ValueError(
            f"{source}:{lineno}: bare public suffix is forbidden as DOMAIN-SUFFIX: {domain!r}"
        )


def validate_ip_cidr(rule_type: str, value: str, source: str, lineno: int, line: str) -> None:
    if "/" not in value:
        raise ValueError(f"{source}:{lineno}: IP CIDR must include prefix length: {line!r}")
    try:
        net = (
            ipaddress.IPv4Network(value, strict=True)
            if rule_type == "IP-CIDR"
            else ipaddress.IPv6Network(value, strict=True)
        )
    except ValueError as exc:
        raise ValueError(f"{source}:{lineno}: invalid {rule_type} {value!r}: {exc}") from exc

    if str(net) != value:
        raise ValueError(
            f"{source}:{lineno}: non-canonical {rule_type} {value!r} (expected {str(net)!r})"
        )

    min_prefix = 8 if rule_type == "IP-CIDR" else 32
    if net.prefixlen < min_prefix:
        raise ValueError(
            f"{source}:{lineno}: overly broad {rule_type} (/{net.prefixlen} < /{min_prefix}): {line!r}"
        )

    if (
        not net.is_global
        or net.is_multicast
        or net.is_private
        or net.is_reserved
        or net.is_loopback
        or net.is_link_local
        or net.is_unspecified
    ):
        raise ValueError(
            f"{source}:{lineno}: non-global, multicast, or reserved {rule_type} is forbidden: {line!r}"
        )

    bogons = BOGON_V4 if rule_type == "IP-CIDR" else BOGON_V6
    if any(net.overlaps(bogon) for bogon in bogons):
        raise ValueError(
            f"{source}:{lineno}: {rule_type} overlaps reserved bogon range: {line!r}"
        )


def validate_rule_line(line: str, service: str, source: str, lineno: int) -> RuleEntry:
    if line != line.strip():
        raise ValueError(f"{source}:{lineno}: leading or trailing whitespace not allowed")
    parts = line.split(",")
    if len(parts) < 2:
        raise ValueError(f"{source}:{lineno}: invalid rule syntax: {line!r}")
    if any(p != p.strip() or not p for p in parts):
        raise ValueError(f"{source}:{lineno}: empty token or extra whitespace: {line!r}")

    rule_type, value = parts[0], parts[1]
    if rule_type in DISALLOWED_REASON:
        raise ValueError(
            f"{source}:{lineno}: {rule_type} is forbidden ({DISALLOWED_REASON[rule_type]}): {line!r}"
        )
    if rule_type not in ALLOWED_TYPES:
        raise ValueError(f"{source}:{lineno}: unsupported rule type {rule_type!r}")

    option: str | None = None
    if rule_type in {"DOMAIN", "DOMAIN-SUFFIX"}:
        if len(parts) != 2:
            raise ValueError(f"{source}:{lineno}: remote rule must not hardcode policy: {line!r}")
        validate_domain(value, rule_type, source, lineno)
    else:
        if len(parts) != 3 or parts[2] != "no-resolve":
            raise ValueError(
                f"{source}:{lineno}: {rule_type} must explicitly specify 'no-resolve': {line!r}"
            )
        validate_ip_cidr(rule_type, value, source, lineno, line)
        option = parts[2]

    return RuleEntry(rule_type, value, option, service, source, lineno)


def parse_service_file(
    path: Path, service_label: str, expected_policy: str | None = None
) -> list[RuleEntry]:
    source = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    raw_bytes = path.read_bytes()
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        raise ValueError(f"{source}: UTF-8 BOM is not allowed")
    if b"\r" in raw_bytes:
        raise ValueError(f"{source}: CRLF line endings are not allowed; use LF")
    if not raw_bytes.endswith(b"\n"):
        raise ValueError(f"{source}: file must end with a trailing LF newline")

    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{source}: invalid UTF-8 encoding: {exc}") from exc

    entries: list[RuleEntry] = []
    seen_keys: dict[tuple[str, str], int] = {}
    declared_policy: str | None = None

    for lineno, raw_line in enumerate(text.split("\n")[:-1], start=1):
        if raw_line == "":
            continue
        if raw_line.startswith("#"):
            match = POLICY_HEADER_RE.match(raw_line)
            if match:
                declared_policy = match.group(1).strip()
            continue
        entry = validate_rule_line(raw_line, service_label, source, lineno)
        key = (entry.rule_type, entry.value)
        if key in seen_keys:
            raise ValueError(
                f"{source}:{lineno}: duplicate rule {entry.raw!r} (first seen at line {seen_keys[key]})"
            )
        seen_keys[key] = lineno
        entries.append(entry)

    if expected_policy is not None and declared_policy != expected_policy:
        raise ValueError(
            f"{source}: '# Target Policy Group:' mismatch "
            f"(declared {declared_policy!r}, expected {expected_policy!r})"
        )

    if not entries:
        raise ValueError(f"{source}: contains no active rules")
    return entries


def domain_matches_suffix(domain: str, suffix: str) -> bool:
    return domain == suffix or domain.endswith("." + suffix)


def entries_overlap(a: RuleEntry, b: RuleEntry) -> bool:
    if a.rule_type == "DOMAIN" and b.rule_type == "DOMAIN":
        return a.value == b.value
    if a.rule_type == "DOMAIN" and b.rule_type == "DOMAIN-SUFFIX":
        return domain_matches_suffix(a.value, b.value)
    if a.rule_type == "DOMAIN-SUFFIX" and b.rule_type == "DOMAIN":
        return domain_matches_suffix(b.value, a.value)
    if a.rule_type == "DOMAIN-SUFFIX" and b.rule_type == "DOMAIN-SUFFIX":
        return domain_matches_suffix(a.value, b.value) or domain_matches_suffix(b.value, a.value)
    if a.rule_type == b.rule_type and a.rule_type in {"IP-CIDR", "IP-CIDR6"}:
        net_cls = ipaddress.IPv4Network if a.rule_type == "IP-CIDR" else ipaddress.IPv6Network
        return net_cls(a.value, strict=True).overlaps(net_cls(b.value, strict=True))
    return False


def check_orphan_files(
    rules_dir: Path = RULES_DIR, services_dir: Path = SERVICES_DIR, bundles: list[dict] = BUNDLES
) -> None:
    registered_services = {filename for bundle in bundles for _, filename in bundle["services"]}
    actual_service_entries = {p.name for p in services_dir.iterdir()}
    orphan_services = sorted(actual_service_entries - registered_services)
    missing_services = sorted(registered_services - actual_service_entries)
    if orphan_services:
        raise ValueError(f"Unregistered orphan entries in rules/services/: {orphan_services}")
    if missing_services:
        raise FileNotFoundError(f"Missing registered service files in rules/services/: {missing_services}")

    expected_top = {bundle["output"].name for bundle in bundles} | {services_dir.name}
    actual_top = {p.name for p in rules_dir.iterdir()}
    orphan_top = sorted(actual_top - expected_top)
    if orphan_top:
        raise ValueError(f"Unregistered orphan entries in rules/: {orphan_top}")


def check_intra_bundle_redundancy(bundle_name: str, entries: list[RuleEntry]) -> None:
    for i in range(len(entries)):
        for j in range(i + 1, len(entries)):
            a, b = entries[i], entries[j]
            if entries_overlap(a, b):
                raise ValueError(
                    f"Redundant or overlapping rules in {bundle_name}: "
                    f"{a.raw!r} ({a.source}:{a.lineno}) vs {b.raw!r} ({b.source}:{b.lineno})"
                )


def check_cross_bundle_conflicts(bundle_entries: dict[str, list[RuleEntry]]) -> None:
    names = list(bundle_entries.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            name_a, name_b = names[i], names[j]
            for a in bundle_entries[name_a]:
                for b in bundle_entries[name_b]:
                    if entries_overlap(a, b):
                        raise ValueError(
                            f"Cross-group conflict between {name_a} and {name_b}: "
                            f"{a.raw!r} ({a.source}:{a.lineno}) overlaps "
                            f"{b.raw!r} ({b.source}:{b.lineno})"
                        )


def render_bundle(bundle: dict, entries: list[RuleEntry]) -> bytes:
    ordered = sorted(entries, key=lambda e: (TYPE_ORDER[e.rule_type], e.service, e.value))
    lines = [
        f"# {bundle['title']}",
        f"# Recommended Loon Policy Group: {bundle['policy_hint']}",
        f"# Total Rules: {len(ordered)}",
        "# Format: Loon Remote Rule (.list) - auto-generated from rules/services/*.list",
        "# Layer Order: DOMAIN -> DOMAIN-SUFFIX -> IP-CIDR -> IP-CIDR6",
        "",
    ]

    for rule_type in ALLOWED_TYPES:
        layer = [e for e in ordered if e.rule_type == rule_type]
        if not layer:
            continue
        lines.append(f"# === {rule_type} ({len(layer)}) ===")
        current_service: str | None = None
        for entry in layer:
            if entry.service != current_service:
                current_service = entry.service
                lines.append(f"# {current_service}")
            lines.append(entry.raw)
        lines.append("")

    return ("\n".join(lines).rstrip() + "\n").encode("utf-8")


def doh_resolve_ips(hostname: str) -> tuple[str, list[str]]:
    """Return (status, ips) where status in {'LIVE', 'PARKED', 'NXDOMAIN', 'NETWORK_ERROR'}."""
    ips: list[str] = []
    had_error = False
    for rtype in ("A", "AAAA"):
        url = f"https://cloudflare-dns.com/dns-query?name={hostname}&type={rtype}"
        req = urllib.request.Request(
            url,
            headers={"Accept": "application/dns-json", "User-Agent": "loon-rule-auditor/2.0"},
        )
        data = None
        for _attempt in range(2):
            try:
                with urllib.request.urlopen(req, timeout=4) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                break
            except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
                continue
        if data is None:
            had_error = True
            continue
        status_code = data.get("Status")
        if status_code not in {0, 3}:
            had_error = True
            continue
        if status_code == 0:
            for ans in data.get("Answer", []):
                if ans.get("type") in {1, 28} and ans.get("data"):
                    ips.append(str(ans["data"]))

    ips = list(dict.fromkeys(ips))
    if not ips:
        return ("NETWORK_ERROR" if had_error else "NXDOMAIN", [])
    if all(ip in KNOWN_PARKING_IPS for ip in ips):
        return ("PARKED", ips)
    return ("LIVE", ips)


def probe_entry_live(entry: RuleEntry) -> tuple[RuleEntry, str, str]:
    if entry.rule_type == "DOMAIN":
        status, ips = doh_resolve_ips(entry.value)
        detail = f"{entry.value} ({ips[0]})" if ips else entry.value
        return (entry, status, detail)
    if entry.rule_type == "DOMAIN-SUFFIX":
        saw_network_error = False
        saw_parked = False
        parked_detail = ""
        for prefix in LIVE_PROBE_PREFIXES:
            host = f"{prefix}{entry.value}"
            status, ips = doh_resolve_ips(host)
            if status == "LIVE":
                return (entry, "LIVE", f"{host} ({ips[0]})")
            if status == "PARKED":
                saw_parked = True
                parked_detail = f"{host} ({ips[0]})"
            elif status == "NETWORK_ERROR":
                saw_network_error = True
        if saw_parked:
            return (entry, "PARKED", parked_detail)
        if saw_network_error:
            return (entry, "NETWORK_ERROR", entry.value)
        return (entry, "NXDOMAIN", entry.value)
    return (entry, "LIVE", entry.value)


def run_live_audit(bundle_entries: dict[str, list[RuleEntry]]) -> int:
    all_entries = [e for entries in bundle_entries.values() for e in entries]
    failures: list[tuple[RuleEntry, str, str]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=24) as pool:
        futures = [pool.submit(probe_entry_live, e) for e in all_entries]
        for fut in concurrent.futures.as_completed(futures):
            entry, status, detail = fut.result()
            if status == "LIVE":
                print(f"LIVE          {entry.raw:44s} -> {detail}", flush=True)
            else:
                print(
                    f"{status:13s} {entry.raw:44s} ({entry.source}:{entry.lineno}) [{detail}]",
                    flush=True,
                )
                failures.append((entry, status, detail))
    if failures:
        print(f"LIVE_AUDIT_FAILED ({len(failures)} non-live rules)", file=sys.stderr, flush=True)
        return 1
    print(f"LIVE_AUDIT_PASSED ({len(all_entries)}/{len(all_entries)} live)", flush=True)
    return 0


def atomic_write_bytes(output_path: Path, content_bytes: bytes) -> None:
    tmp_path = output_path.with_suffix(output_path.suffix + ".tmp")
    try:
        tmp_path.write_bytes(content_bytes)
        tmp_path.replace(output_path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description="Build and validate Loon remote rule lists.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate sources and verify generated files are up to date without writing.",
    )
    parser.add_argument(
        "--live-audit",
        action="store_true",
        help="Run optional DoH liveness probing against all domain rules without writing.",
    )
    args = parser.parse_args()

    # Phase 1: Validate everything in memory before touching disk.
    check_orphan_files()
    bundle_entries: dict[str, list[RuleEntry]] = {}
    rendered_outputs: list[tuple[Path, bytes, int]] = []

    for bundle in BUNDLES:
        entries: list[RuleEntry] = []
        for label, filename in bundle["services"]:
            entries.extend(
                parse_service_file(
                    SERVICES_DIR / filename, label, expected_policy=bundle["policy_hint"]
                )
            )
        bundle_name = bundle["output"].name
        check_intra_bundle_redundancy(bundle_name, entries)
        bundle_entries[bundle_name] = entries
        rendered_outputs.append((bundle["output"], render_bundle(bundle, entries), len(entries)))

    check_cross_bundle_conflicts(bundle_entries)

    # Phase 2: Either verify disk parity (--check) or commit atomically (unless --live-audit only).
    if args.check:
        for output_path, expected_bytes, count in rendered_outputs:
            if not output_path.exists() or output_path.read_bytes() != expected_bytes:
                raise ValueError(
                    f"Out-of-sync generated file: {output_path.relative_to(ROOT)} "
                    "(run `python scripts/build_and_validate.py`)"
                )
            print(f"UP_TO_DATE {output_path.relative_to(ROOT)} ({count} rules)")
        print("CHECK_PASSED")
        if args.live_audit:
            return run_live_audit(bundle_entries)
        return 0

    if args.live_audit:
        return run_live_audit(bundle_entries)

    for output_path, content_bytes, count in rendered_outputs:
        atomic_write_bytes(output_path, content_bytes)
        print(f"BUILT {output_path.relative_to(ROOT)} ({count} rules)")

    print("ALL_CHECKS_PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
