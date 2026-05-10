"""
DeviceLens CLI Entry Point
DeviceLens 命令行入口
"""

import sys
import argparse

from devicelens import __version__
from devicelens.scanner import DeviceScanner
from devicelens.formatter import OutputFormatter
from devicelens.health import HealthChecker


def build_parser():
    """Build CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="devicelens",
        description="🔍 DeviceLens - Cross-Platform Hardware Peripheral Intelligent Detection Engine",
        epilog="Examples:\n"
               "  devicelens                    # Scan all devices\n"
               "  devicelens usb                # Scan USB devices only\n"
               "  devicelens --format json      # Output as JSON\n"
               "  devicelens --health           # Include health assessment\n"
               "  devicelens --watch            # Monitor device changes\n"
               "  devicelens usb --tree         # Tree view for USB devices",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-V", "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "category",
        nargs="?",
        default="all",
        choices=["all", "usb", "display", "audio", "network", "bluetooth", "storage"],
        help="Device category to scan (default: all)",
    )
    parser.add_argument(
        "-f", "--format",
        default="table",
        choices=["table", "json", "tree", "csv", "markdown"],
        help="Output format (default: table)",
    )
    parser.add_argument(
        "--health",
        action="store_true",
        help="Include device health assessment",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Watch for device changes in real-time",
    )
    parser.add_argument(
        "-i", "--interval",
        type=int,
        default=3,
        help="Watch interval in seconds (default: 3)",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show detailed device information",
    )
    parser.add_argument(
        "--export",
        metavar="FILE",
        help="Export results to file (JSON/CSV)",
    )
    return parser


def main():
    """Main entry point."""
    parser = build_parser()
    args = parser.parse_args()

    scanner = DeviceScanner(verbose=args.verbose)
    formatter = OutputFormatter(
        format_type=args.format,
        color=not args.no_color,
        verbose=args.verbose,
    )

    if args.watch:
        _watch_mode(scanner, formatter, args)
    else:
        _scan_once(scanner, formatter, args)


def _scan_once(scanner, formatter, args):
    """Perform a single scan and output results."""
    devices = scanner.scan(args.category)

    if args.health:
        checker = HealthChecker()
        devices = checker.assess(devices)

    output = formatter.format(devices, category=args.category)

    if args.export:
        _export_results(devices, args.export, args.format)
        print(f"✅ Results exported to: {args.export}")
    else:
        print(output)

    # Summary
    print(f"\n📊 Total: {len(devices)} device(s) found")


def _watch_mode(scanner, formatter, args):
    """Watch for device changes."""
    import time

    print(f"👀 Watching for device changes (interval: {args.interval}s, Ctrl+C to stop)...\n")

    prev_snapshot = set()
    try:
        while True:
            devices = scanner.scan(args.category)
            curr_snapshot = {(d["device_type"], d.get("name", ""), d.get("address", "")) for d in devices}

            added = curr_snapshot - prev_snapshot
            removed = prev_snapshot - curr_snapshot

            if added:
                for item in added:
                    print(f"  🟢 [+] {item[0]}: {item[1] or item[2]}")
            if removed:
                for item in removed:
                    print(f"  🔴 [-] {item[0]}: {item[1] or item[2]}")

            if added or removed:
                print(f"  📊 Total: {len(devices)} device(s)\n")

            prev_snapshot = curr_snapshot
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n👋 Watch mode stopped.")


def _export_results(devices, filepath, format_type):
    """Export scan results to file."""
    import json
    import csv

    if filepath.endswith(".json") or format_type == "json":
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(devices, f, indent=2, ensure_ascii=False, default=str)
    elif filepath.endswith(".csv") or format_type == "csv":
        if not devices:
            return
        keys = list(devices[0].keys())
        with open(filepath, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(devices)
    else:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(devices, f, indent=2, ensure_ascii=False, default=str)


if __name__ == "__main__":
    main()
