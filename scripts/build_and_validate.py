#!/usr/bin/env python3
"""Build and strictly validate Loon remote rule lists from per-service sources."""

from __future__ import annotations

import argparse
import concurrent.futures
import ipaddress
import json
import re
import sys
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

# Representative prefixes for suffix live-audit probing (non-exhaustive best-effort)
LIVE_PROBE_PREFIXES = ("", "www.", "api.", "api2.", "api-web.", "static.", "img.", "cdn.", "s1.", "payments.", "pay.", "newshare.")

BUNDLES = [
    {
        "output": RULES_DIR / "UK_Crypto_Wallet.list",
        "title": "UK Crypto, Wallet & PayPal Rules (英国自选)",
        "policy_hint": "英国自选",
        "services": [
            ("Bitget Wallet (BitKeep)", "BitgetWallet.list"),
            ("Krak & Kraken", "Krak_Kraken.list"),
            ("PayPal (UK / Europe & Core)", "PayPal.list"),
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


def validate_domain(domain: str, source: str, lineno: int) -> None:
    if len(domain) > 253 or domain != domain.lower():
        raise ValueError(f"{source}:{lineno}: invalid domain {domain!r}")
    labels = domain.split(".")
    if len(labels) < 2:
        raise ValueError(f"{source}:{lineno}: domain must have at least 2 labels: {domain!r}")
    for label in labels:
        if not LABEL_RE.match(label):
            raise ValueError(f"{source}:{lineno}: invalid RFC 1035 label {label!r} in {domain!r}")
    if not TLD_RE.match(labels[-1]):
        raise ValueError(f"{source}:{lineno}: invalid or numeric TLD {labels[-1]!r} in {domain!r}")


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
        validate_domain(value, source, lineno)
    else:
        if len(parts) != 3 or parts[2] != "no-resolve":
            raise ValueError(
                f"{source}:{lineno}: {rule_type} must explicitly specify 'no-resolve': {line!r}"
            )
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
        if net.prefixlen == 0 or not net.is_global:
            raise ValueError(
                f"{source}:{lineno}: non-global or wildcard {rule_type} is forbidden: {line!r}"
            )
        option = parts[2]

    return RuleEntry(rule_type, value, option, service, source, lineno)


def parse_service_file(path: Path, service_label: str) -> list[RuleEntry]:
    raw_bytes = path.read_bytes()
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        raise ValueError(f"{path}: UTF-8 BOM is not allowed")
    if b"\r" in raw_bytes:
        raise ValueError(f"{path}: CRLF line endings are not allowed; use LF")

    source = str(path.relative_to(ROOT))
    entries: list[RuleEntry] = []
    seen_keys: dict[tuple[str, str], int] = {}

    for lineno, raw_line in enumerate(raw_bytes.decode("utf-8").split("\n"), start=1):
        if raw_line == "" or raw_line.startswith("#"):
            continue
        entry = validate_rule_line(raw_line, service_label, source, lineno)
        key = (entry.rule_type, entry.value)
        if key in seen_keys:
            raise ValueError(
                f"{source}:{lineno}: duplicate rule {entry.raw!r} (first seen at line {seen_keys[key]})"
            )
        seen_keys[key] = lineno
        entries.append(entry)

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


def check_orphan_files() -> None:
    registered_services = {filename for bundle in BUNDLES for _, filename in bundle["services"]}
    actual_services = {p.name for p in SERVICES_DIR.glob("*.list")}
    orphan_services = sorted(actual_services - registered_services)
    missing_services = sorted(registered_services - actual_services)
    if orphan_services:
        raise ValueError(f"Unregistered orphan service files in rules/services/: {orphan_services}")
    if missing_services:
        raise FileNotFoundError(f"Missing registered service files in rules/services/: {missing_services}")

    expected_bundles = {bundle["output"].name for bundle in BUNDLES}
    actual_bundles = {p.name for p in RULES_DIR.glob("*.list")}
    orphan_bundles = sorted(actual_bundles - expected_bundles)
    if orphan_bundles:
        raise ValueError(f"Unregistered orphan bundle files in rules/: {orphan_bundles}")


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


def doh_has_address(hostname: str) -> bool:
    for rtype in ("A", "AAAA"):
        url = f"https://cloudflare-dns.com/dns-query?name={hostname}&type={rtype}"
        req = urllib.request.Request(
            url,
            headers={"Accept": "application/dns-json", "User-Agent": "loon-rule-auditor/1.0"},
        )
        try:
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if data.get("Status") == 0 and any(
                    ans.get("type") in {1, 5, 28} for ans in data.get("Answer", [])
                ):
                    return True
        except Exception:
            continue
    return False


def probe_entry_live(entry: RuleEntry) -> tuple[RuleEntry, str | None]:
    if entry.rule_type == "DOMAIN":
        return entry, entry.value if doh_has_address(entry.value) else None
    if entry.rule_type == "DOMAIN-SUFFIX":
        for prefix in LIVE_PROBE_PREFIXES:
            host = f"{prefix}{entry.value}"
            if doh_has_address(host):
                return entry, host
        return entry, None
    return entry, entry.value


def run_live_audit(bundle_entries: dict[str, list[RuleEntry]]) -> int:
    all_entries = [e for entries in bundle_entries.values() for e in entries]
    dead: list[RuleEntry] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        for entry, matched_host in pool.map(probe_entry_live, all_entries):
            if matched_host:
                print(f"LIVE  {entry.raw:38s} -> {matched_host}")
            else:
                print(f"DEAD? {entry.raw:38s} ({entry.source}:{entry.lineno})")
                dead.append(entry)
    if dead:
        print(f"LIVE_AUDIT_FAILED ({len(dead)} unreachable rules)", file=sys.stderr)
        return 1
    print(f"LIVE_AUDIT_PASSED ({len(all_entries)}/{len(all_entries)} live)")
    return 0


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
            entries.extend(parse_service_file(SERVICES_DIR / filename, label))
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
        tmp_path = output_path.with_suffix(output_path.suffix + ".tmp")
        tmp_path.write_bytes(content_bytes)
        tmp_path.replace(output_path)
        print(f"BUILT {output_path.relative_to(ROOT)} ({count} rules)")

    print("ALL_CHECKS_PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
