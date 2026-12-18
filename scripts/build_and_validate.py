#!/usr/bin/env python3
"""Merge per-service Loon rules into policy-group rule lists and validate syntax."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVICES_DIR = ROOT / "rules" / "services"
RULES_DIR = ROOT / "rules"

ALLOWED_TYPES = {
    "DOMAIN",
    "DOMAIN-SUFFIX",
    "DOMAIN-KEYWORD",
    "USER-AGENT",
    "IP-CIDR",
    "IP-CIDR6",
}

DOMAIN_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+$")
KEYWORD_RE = re.compile(r"^[a-z0-9._-]+$")
UA_RE = re.compile(r"^[A-Za-z0-9._/*-]+$")

BUNDLES = [
    {
        "output": RULES_DIR / "Europe_Crypto_Wallet.list",
        "title": "Europe Crypto & Wallet Rules (欧洲自选)",
        "policy_hint": "欧洲自选",
        "services": [
            ("Bitget Wallet (BitKeep)", "BitgetWallet.list"),
            ("Krak & Kraken", "Krak_Kraken.list"),
            ("OKX", "OKX.list"),
            ("Bybit", "Bybit.list"),
            ("PayPal", "PayPal.list"),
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


def validate_rule_line(line: str, source: str, lineno: int) -> tuple[str, str]:
    parts = line.split(",")
    if len(parts) < 2:
        raise ValueError(f"{source}:{lineno}: invalid rule format: {line!r}")

    rule_type = parts[0]
    value = parts[1]

    if rule_type != rule_type.strip() or value != value.strip():
        raise ValueError(f"{source}:{lineno}: unexpected whitespace: {line!r}")

    if rule_type not in ALLOWED_TYPES:
        raise ValueError(f"{source}:{lineno}: unsupported rule type {rule_type!r}")

    if rule_type in {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "USER-AGENT"}:
        if len(parts) != 2:
            raise ValueError(
                f"{source}:{lineno}: remote rule must not hardcode policy name: {line!r}"
            )
    else:
        if len(parts) not in {2, 3} or (len(parts) == 3 and parts[2] != "no-resolve"):
            raise ValueError(f"{source}:{lineno}: invalid IP rule options: {line!r}")

    if rule_type in {"DOMAIN", "DOMAIN-SUFFIX"}:
        if not DOMAIN_RE.match(value):
            raise ValueError(f"{source}:{lineno}: invalid domain {value!r}")
    elif rule_type == "DOMAIN-KEYWORD":
        if not KEYWORD_RE.match(value):
            raise ValueError(f"{source}:{lineno}: invalid keyword {value!r}")
    elif rule_type == "USER-AGENT":
        if not UA_RE.match(value):
            raise ValueError(f"{source}:{lineno}: invalid user-agent {value!r}")

    return rule_type, value


def parse_service_file(path: Path) -> list[str]:
    raw_bytes = path.read_bytes()
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        raise ValueError(f"{path}: UTF-8 BOM is not allowed")

    text = raw_bytes.decode("utf-8")
    rules: list[str] = []
    seen_local: set[str] = set()

    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        validate_rule_line(line, str(path.relative_to(ROOT)), lineno)
        if line not in seen_local:
            seen_local.add(line)
            rules.append(line)

    if not rules:
        raise ValueError(f"{path}: contains no active rules")
    return rules


def main() -> int:
    bundle_sets: dict[str, set[str]] = {}

    for bundle in BUNDLES:
        seen_in_bundle: set[str] = set()
        sections: list[tuple[str, list[str]]] = []
        total_rules = 0

        for label, filename in bundle["services"]:
            service_path = SERVICES_DIR / filename
            if not service_path.exists():
                raise FileNotFoundError(f"Missing service rule file: {service_path}")
            service_rules = parse_service_file(service_path)
            deduped: list[str] = []
            for rule in service_rules:
                if rule not in seen_in_bundle:
                    seen_in_bundle.add(rule)
                    deduped.append(rule)
            sections.append((label, deduped))
            total_rules += len(deduped)

        header = [
            f"# {bundle['title']}",
            f"# Recommended Loon Policy Group: {bundle['policy_hint']}",
            f"# Total Rules: {total_rules}",
            "# Format: Loon Remote Rule (.list) - auto-generated from rules/services/*.list",
            "",
        ]
        body: list[str] = []
        for label, rules in sections:
            body.append(f"# --- {label} ({len(rules)}) ---")
            body.extend(rules)
            body.append("")

        output_path: Path = bundle["output"]
        output_text = "\n".join(header + body).rstrip() + "\n"
        output_path.write_bytes(output_text.encode("utf-8"))
        bundle_sets[output_path.name] = seen_in_bundle
        print(f"BUILT {output_path.relative_to(ROOT)} ({total_rules} rules)")

    # Cross-bundle conflict check
    names = list(bundle_sets.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            overlap = sorted(bundle_sets[names[i]] & bundle_sets[names[j]])
            if overlap:
                raise ValueError(
                    f"Cross-group conflict between {names[i]} and {names[j]}: {overlap}"
                )

    # Re-validate generated outputs
    for bundle in BUNDLES:
        parsed = parse_service_file(bundle["output"])
        print(f"VERIFIED {bundle['output'].relative_to(ROOT)} ({len(parsed)} valid Loon rules)")

    print("ALL_CHECKS_PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
