"""Tests for DeviceLens scanner module."""

import os
import sys
import json
import tempfile
import subprocess
from unittest.mock import patch, MagicMock

import pytest

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from devicelens.scanner import DeviceScanner
from devicelens.formatter import OutputFormatter
from devicelens.health import HealthChecker
from devicelens import __version__


class TestDeviceScanner:
    """Test DeviceScanner class."""

    def test_init(self):
        scanner = DeviceScanner()
        assert scanner.system is not None
        assert len(scanner._scanners) == 6

    def test_scan_all(self):
        scanner = DeviceScanner(verbose=True)
        devices = scanner.scan("all")
        assert isinstance(devices, list)
        for dev in devices:
            assert "device_type" in dev
            assert "name" in dev
            assert "status" in dev

    def test_scan_usb(self):
        scanner = DeviceScanner(verbose=True)
        devices = scanner.scan("usb")
        assert isinstance(devices, list)
        for dev in devices:
            assert dev["device_type"] == "usb"

    def test_scan_display(self):
        scanner = DeviceScanner(verbose=True)
        devices = scanner.scan("display")
        assert isinstance(devices, list)
        for dev in devices:
            assert dev["device_type"] == "display"

    def test_scan_audio(self):
        scanner = DeviceScanner(verbose=True)
        devices = scanner.scan("audio")
        assert isinstance(devices, list)
        for dev in devices:
            assert dev["device_type"] == "audio"

    def test_scan_network(self):
        scanner = DeviceScanner(verbose=True)
        devices = scanner.scan("network")
        assert isinstance(devices, list)
        for dev in devices:
            assert dev["device_type"] == "network"

    def test_scan_bluetooth(self):
        scanner = DeviceScanner(verbose=True)
        devices = scanner.scan("bluetooth")
        assert isinstance(devices, list)
        for dev in devices:
            assert dev["device_type"] == "bluetooth"

    def test_scan_storage(self):
        scanner = DeviceScanner(verbose=True)
        devices = scanner.scan("storage")
        assert isinstance(devices, list)
        for dev in devices:
            assert dev["device_type"] == "storage"

    def test_scan_invalid_category(self):
        scanner = DeviceScanner()
        devices = scanner.scan("invalid")
        assert devices == []

    def test_usb_class_name(self):
        assert DeviceScanner._usb_class_name("09") == "Hub"
        assert DeviceScanner._usb_class_name("08") == "Mass Storage"
        assert DeviceScanner._usb_class_name("03") == "Human Interface Device (HID)"
        assert DeviceScanner._usb_class_name("ff") == "Vendor Specific"
        assert DeviceScanner._usb_class_name("99") == "Class 99"

    def test_extract_vid_pid(self):
        # Test with raw string (actual single backslash, as Windows would provide)
        assert DeviceScanner._extract_vid(r"USB\VID_1234&PID_5678\serial") == "1234"
        assert DeviceScanner._extract_pid(r"USB\VID_1234&PID_5678\serial") == "5678"
        assert DeviceScanner._extract_vid("no_vid_here") == "N/A"
        assert DeviceScanner._extract_pid("no_pid_here") == "N/A"

    def test_guess_interface(self):
        assert DeviceScanner._guess_interface("sda") == "SATA/USB"
        assert DeviceScanner._guess_interface("nvme0n1") == "NVMe"
        assert DeviceScanner._guess_interface("vda") == "Virtio"
        assert DeviceScanner._guess_interface("mmcblk0") == "eMMC/SD"

    def test_read_sysfs(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = os.path.join(tmpdir, "test")
            with open(test_file, "w") as f:
                f.write("hello")
            assert DeviceScanner._read_sysfs(tmpdir, "test") == "hello"
            assert DeviceScanner._read_sysfs(tmpdir, "nonexistent") == ""


class TestOutputFormatter:
    """Test OutputFormatter class."""

    def _make_devices(self):
        return [
            {
                "device_type": "usb",
                "name": "Test USB Device",
                "manufacturer": "TestCorp",
                "vendor_id": "1234",
                "product_id": "5678",
                "speed": "480 Mbps",
                "device_class": "Hub",
                "status": "connected",
            },
            {
                "device_type": "usb",
                "name": "Unknown Device",
                "manufacturer": "Unknown",
                "vendor_id": "ABCD",
                "product_id": "EF01",
                "speed": "N/A",
                "device_class": "N/A",
                "status": "connected",
            },
        ]

    def test_format_table(self):
        formatter = OutputFormatter(format_type="table")
        output = formatter.format(self._make_devices(), "usb")
        assert "USB Devices" in output
        assert "Test USB Device" in output
        assert "Unknown Device" in output

    def test_format_json(self):
        formatter = OutputFormatter(format_type="json")
        output = formatter.format(self._make_devices(), "usb")
        # JSON output includes header line, extract JSON part
        json_start = output.index("[")
        data = json.loads(output[json_start:])
        assert len(data) == 2
        assert data[0]["name"] == "Test USB Device"

    def test_format_tree(self):
        formatter = OutputFormatter(format_type="tree")
        output = formatter.format(self._make_devices(), "usb")
        assert "usb/" in output
        assert "Test USB Device" in output

    def test_format_csv(self):
        formatter = OutputFormatter(format_type="csv")
        output = formatter.format(self._make_devices(), "usb")
        lines = output.strip().split("\n")
        assert len(lines) == 4  # header line + category title + 2 data rows

    def test_format_markdown(self):
        formatter = OutputFormatter(format_type="markdown")
        output = formatter.format(self._make_devices(), "usb")
        assert "|" in output
        assert "---" in output

    def test_format_empty(self):
        formatter = OutputFormatter(format_type="table")
        output = formatter.format([], "usb")
        assert "No devices found" in output

    def test_format_all_categories(self):
        devices = [
            {"device_type": "usb", "name": "USB Dev", "status": "connected"},
            {"device_type": "network", "name": "Eth0", "status": "up"},
        ]
        formatter = OutputFormatter(format_type="table")
        output = formatter.format(devices, "all")
        assert "USB Devices" in output
        assert "Network Adapters" in output


class TestHealthChecker:
    """Test HealthChecker class."""

    def test_assess_usb_healthy(self):
        checker = HealthChecker()
        device = {
            "device_type": "usb",
            "name": "Good USB Device",
            "manufacturer": "GoodCorp",
            "speed": "480 Mbps",
            "status": "connected",
        }
        result = checker.assess([device])
        assert result[0]["health_score"] == 100
        assert len(result[0]["health_issues"]) == 0

    def test_assess_usb_unhealthy(self):
        checker = HealthChecker()
        device = {
            "device_type": "usb",
            "name": "Unknown Device",
            "manufacturer": "Unknown",
            "speed": "N/A",
            "status": "disconnected",
        }
        result = checker.assess([device])
        assert result[0]["health_score"] < 100
        assert len(result[0]["health_issues"]) > 0

    def test_assess_network_down(self):
        checker = HealthChecker()
        device = {
            "device_type": "network",
            "name": "eth0",
            "status": "down",
            "carrier": False,
            "ip_address": "N/A",
            "mac_address": "N/A",
        }
        result = checker.assess([device])
        assert result[0]["health_score"] < 50

    def test_assess_network_up(self):
        checker = HealthChecker()
        device = {
            "device_type": "network",
            "name": "eth0",
            "status": "up",
            "carrier": True,
            "ip_address": "192.168.1.100",
            "mac_address": "AA:BB:CC:DD:EE:FF",
        }
        result = checker.assess([device])
        assert result[0]["health_score"] == 100

    def test_assess_storage_hdd(self):
        checker = HealthChecker()
        device = {
            "device_type": "storage",
            "name": "Old HDD",
            "status": "active",
            "size": "500 GB",
            "storage_type": "HDD",
        }
        result = checker.assess([device])
        assert result[0]["health_score"] < 100
        assert any("SSD" in issue for issue in result[0]["health_issues"])

    def test_assess_bluetooth_not_paired(self):
        checker = HealthChecker()
        device = {
            "device_type": "bluetooth",
            "name": "BT Speaker",
            "paired": False,
            "connected": False,
        }
        result = checker.assess([device])
        assert result[0]["health_score"] < 100

    def test_assess_generic(self):
        checker = HealthChecker()
        device = {
            "device_type": "unknown_type",
            "name": "Some Device",
            "status": "active",
        }
        result = checker.assess([device])
        assert "health_score" in result[0]


class TestPackageInfo:
    """Test package metadata."""

    def test_version(self):
        assert __version__ == "1.0.0"

    def test_author(self):
        from devicelens import __author__
        assert __author__ == "gitstq"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
