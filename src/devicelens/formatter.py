"""
Output Formatter Module
输出格式化模块 - 支持表格/JSON/树状/CSV/Markdown多种输出格式
"""

import json
from typing import List, Dict, Any


class OutputFormatter:
    """Format device scan results in various output styles."""

    CATEGORY_ICONS = {
        "usb": "🔌",
        "display": "🖥️",
        "audio": "🔊",
        "network": "🌐",
        "bluetooth": "📡",
        "storage": "💾",
    }

    CATEGORY_TITLES = {
        "usb": "USB Devices",
        "display": "Display Devices",
        "audio": "Audio Devices",
        "network": "Network Adapters",
        "bluetooth": "Bluetooth Devices",
        "storage": "Storage Devices",
    }

    CATEGORY_FIELDS = {
        "usb": ["name", "manufacturer", "vendor_id", "product_id", "speed", "device_class", "status"],
        "display": ["name", "manufacturer", "resolution", "refresh_rate", "connection", "status"],
        "audio": ["name", "manufacturer", "audio_type", "sample_rate", "channels", "status"],
        "network": ["name", "manufacturer", "mac_address", "ip_address", "speed", "status"],
        "bluetooth": ["name", "manufacturer", "address", "bluetooth_version", "paired", "connected"],
        "storage": ["name", "manufacturer", "size", "storage_type", "interface", "removable"],
    }

    FIELD_LABELS = {
        "name": "Name",
        "manufacturer": "Manufacturer",
        "vendor_id": "Vendor ID",
        "product_id": "Product ID",
        "speed": "Speed",
        "device_class": "Class",
        "status": "Status",
        "address": "Address",
        "resolution": "Resolution",
        "refresh_rate": "Refresh Rate",
        "connection": "Connection",
        "audio_type": "Type",
        "sample_rate": "Sample Rate",
        "channels": "Channels",
        "mac_address": "MAC Address",
        "ip_address": "IP Address",
        "bluetooth_version": "BT Version",
        "paired": "Paired",
        "connected": "Connected",
        "size": "Size",
        "storage_type": "Type",
        "interface": "Interface",
        "removable": "Removable",
        "health_score": "Health",
        "health_issues": "Issues",
    }

    def __init__(self, format_type: str = "table", color: bool = True, verbose: bool = False):
        self.format_type = format_type
        self.color = color
        self.verbose = verbose

    def format(self, devices: List[Dict[str, Any]], category: str = "all") -> str:
        """Format devices according to the selected output format."""
        if not devices:
            return "📭 No devices found."

        if category == "all":
            return self._format_all(devices)
        else:
            return self._format_category(devices, category)

    def _format_all(self, devices: List[Dict[str, Any]]) -> str:
        """Format all device categories."""
        grouped = {}
        for dev in devices:
            cat = dev.get("device_type", "unknown")
            if cat not in grouped:
                grouped[cat] = []
            grouped[cat].append(dev)

        lines = []
        lines.append("🔍 DeviceLens - Hardware Peripheral Scan Report")
        lines.append("=" * 60)

        for cat in ["usb", "display", "audio", "network", "bluetooth", "storage"]:
            if cat in grouped:
                lines.append("")
                lines.append(self._format_category(grouped[cat], cat))

        return "\n".join(lines)

    def _format_category(self, devices: List[Dict[str, Any]], category: str) -> str:
        """Format devices of a specific category."""
        icon = self.CATEGORY_ICONS.get(category, "📦")
        title = self.CATEGORY_TITLES.get(category, category.title())
        formatter_map = {
            "table": self._format_table,
            "json": self._format_json,
            "tree": self._format_tree,
            "csv": self._format_csv,
            "markdown": self._format_markdown,
        }
        formatter = formatter_map.get(self.format_type, self._format_table)

        header = f"{icon} {title} ({len(devices)})"
        body = formatter(devices, category)
        return f"{header}\n{body}"

    def _format_table(self, devices: List[Dict[str, Any]], category: str) -> str:
        """Format as ASCII table."""
        fields = self.CATEGORY_FIELDS.get(category, list(devices[0].keys()))
        if self.verbose:
            # Add health fields if present
            if devices and "health_score" in devices[0]:
                fields = fields + ["health_score", "health_issues"]

        labels = [self.FIELD_LABELS.get(f, f) for f in fields]

        # Calculate column widths
        col_widths = [len(label) for label in labels]
        for dev in devices:
            for i, field in enumerate(fields):
                val = str(dev.get(field, "N/A"))
                col_widths[i] = max(col_widths[i], min(len(val), 40))

        # Ensure minimum widths
        col_widths = [max(w, 8) for w in col_widths]

        # Build table
        def separator(char: str = "-") -> str:
            return "+" + "+".join(char * (w + 2) for w in col_widths) + "+"

        def row(values: list) -> str:
            cells = []
            for i, val in enumerate(values):
                truncated = str(val)[:col_widths[i]]
                cells.append(f" {truncated:<{col_widths[i]}} ")
            return "|" + "|".join(cells) + "|"

        lines = []
        lines.append(separator())
        lines.append(row(labels))
        lines.append(separator("="))
        for dev in devices:
            values = [str(dev.get(f, "N/A")) for f in fields]
            lines.append(row(values))
        lines.append(separator())
        return "\n".join(lines)

    def _format_json(self, devices: List[Dict[str, Any]], category: str = None) -> str:
        """Format as JSON."""
        return json.dumps(devices, indent=2, ensure_ascii=False, default=str)

    def _format_tree(self, devices: List[Dict[str, Any]], category: str) -> str:
        """Format as tree view."""
        icon = self.CATEGORY_ICONS.get(category, "📦")
        lines = [f"{icon} {category}/"]
        for i, dev in enumerate(devices):
            prefix = "├── " if i < len(devices) - 1 else "└── "
            name = dev.get("name", "Unknown")
            status = dev.get("status", "N/A")
            lines.append(f"{prefix}{name} [{status}]")

            details = {k: v for k, v in dev.items()
                       if k not in ("name", "device_type", "status") and v not in (None, "N/A", "")}
            detail_keys = list(details.keys())
            for j, key in enumerate(detail_keys):
                dp = "│   " if i < len(devices) - 1 else "    "
                dp2 = "├── " if j < len(detail_keys) - 1 else "└── "
                label = self.FIELD_LABELS.get(key, key)
                lines.append(f"{dp}{dp2}{label}: {details[key]}")
        return "\n".join(lines)

    def _format_csv(self, devices: List[Dict[str, Any]], category: str) -> str:
        """Format as CSV."""
        if not devices:
            return ""
        fields = self.CATEGORY_FIELDS.get(category, list(devices[0].keys()))
        labels = [self.FIELD_LABELS.get(f, f) for f in fields]
        lines = [",".join(labels)]
        for dev in devices:
            values = [str(dev.get(f, "N/A")).replace(",", ";") for f in fields]
            lines.append(",".join(values))
        return "\n".join(lines)

    def _format_markdown(self, devices: List[Dict[str, Any]], category: str) -> str:
        """Format as Markdown table."""
        fields = self.CATEGORY_FIELDS.get(category, list(devices[0].keys()))
        labels = [self.FIELD_LABELS.get(f, f) for f in fields]

        lines = []
        lines.append("| " + " | ".join(labels) + " |")
        lines.append("| " + " | ".join("---" for _ in labels) + " |")
        for dev in devices:
            values = [str(dev.get(f, "N/A")) for f in fields]
            lines.append("| " + " | ".join(values) + " |")
        return "\n".join(lines)
