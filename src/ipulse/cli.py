"""Command-line interface for looking up public IP address information."""

from __future__ import annotations

import argparse
import ipaddress
import json
import os
import sys
from typing import Any

import requests
from . import __version__

DEFAULT_API_URL = "https://ipapi.co/{ip}/json/"
TIMEOUT_SECONDS = 10


class LookupError(Exception):
    """Raised when the IP lookup service cannot return usable information."""


def lookup_ip(ip: str, api_url: str = DEFAULT_API_URL) -> dict[str, Any]:
    """Look up an IP address using the ipapi.co JSON API."""
    try:
        address = ipaddress.ip_address(ip)
    except ValueError as exc:
        raise LookupError(f"Invalid IP address: {ip!r}") from exc
    if not address.is_global:
        raise LookupError("Only public IPv4 and IPv6 addresses can be looked up.")

    try:
        response = requests.get(
            api_url.format(ip=str(address)),
            headers={"User-Agent": f"IPulse/{__version__}"},
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
    except requests.Timeout as exc:
        raise LookupError("The geolocation service timed out. Please try again.") from exc
    except requests.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        raise LookupError(f"The geolocation service returned HTTP {status}.") from exc
    except requests.RequestException as exc:
        raise LookupError(f"Could not reach the geolocation service: {exc}") from exc

    try:
        data = response.json()
    except (json.JSONDecodeError, requests.exceptions.JSONDecodeError) as exc:
        raise LookupError("The geolocation service returned invalid JSON.") from exc
    if not isinstance(data, dict):
        raise LookupError("The geolocation service returned an unexpected response.")
    if data.get("error"):
        reason = data.get("reason") or data.get("message") or "request rejected"
        raise LookupError(f"The geolocation service reported an error: {reason}")
    return data


def _display(value: Any) -> str:
    return str(value) if value not in (None, "") else "N/A"


def _coordinates(data: dict[str, Any]) -> str | None:
    latitude, longitude = data.get("latitude"), data.get("longitude")
    if latitude is None or longitude is None:
        return None
    return f"{latitude}, {longitude}"


def print_result(data: dict[str, Any]) -> None:
    """Print the lookup result in a readable format."""
    organization = data.get("org")
    if data.get("asn") and organization:
        organization = f"{data['asn']} — {organization}"
    rows = (
        ("IP address", data.get("ip")),
        ("Version", data.get("version")),
        ("Country", data.get("country_name") or data.get("country")),
        ("Region", data.get("region")),
        ("City", data.get("city")),
        ("ISP / organization", organization),
        ("Coordinates", _coordinates(data)),
        ("Timezone", data.get("timezone")),
    )
    print("\nIP Information")
    print("=" * 40)
    for label, value in rows:
        print(f"{label:<22} {_display(value)}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ipulse",
        description="Look up location and network information for a public IP address.",
    )
    parser.add_argument("ip", nargs="?", help="Public IPv4 or IPv6 address")
    parser.add_argument(
        "--api-url",
        default=os.environ.get("IP_LOOKUP_API_URL", DEFAULT_API_URL),
        help="API URL template containing {ip} (or set IP_LOOKUP_API_URL)",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        ip = args.ip or input("Enter a public IPv4 or IPv6 address: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.", file=sys.stderr)
        return 130
    if not ip:
        parser.error("an IP address is required")
    if "{ip}" not in args.api_url:
        parser.error("--api-url must contain the {ip} placeholder")
    try:
        print_result(lookup_ip(ip, args.api_url))
    except LookupError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
