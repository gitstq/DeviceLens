"""
Health Checker Module
设备健康检查模块 - 智能评估设备健康状态
"""

from typing import List, Dict, Any


class HealthChecker:
    """Assess device health based on various indicators."""

    def __init__(self):
        self.rules = {
            "usb": self._check_usb_health,
            "display": self._check_display_health,
            "audio": self._check_audio_health,
            "network": self._check_network_health,
            "bluetooth": self._check_bluetooth_health,
            "storage": self._check_storage_health,
        }

    def assess(self, devices: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Assess health for all devices.

        Args:
            devices: List of device info dictionaries

        Returns:
            Devices with health_score and health_issues added
        """
        for device in devices:
            device_type = device.get("device_type", "unknown")
            checker = self.rules.get(device_type, self._check_generic_health)
            score, issues = checker(device)
            device["health_score"] = score
            device["health_issues"] = issues
        return devices

    def _check_usb_health(self, device: Dict[str, Any]) -> tuple:
        """Check USB device health."""
        score = 100
        issues = []

        if device.get("status") != "connected":
            score -= 50
            issues.append("Device not connected")

        speed = str(device.get("speed", ""))
        if speed == "N/A" or not speed:
            score -= 10
            issues.append("Speed information unavailable")

        if device.get("manufacturer") == "N/A" or device.get("manufacturer") == "Unknown":
            score -= 5
            issues.append("Manufacturer unknown")

        if device.get("name") in ("Unknown Device", "Unknown", ""):
            score -= 15
            issues.append("Device name unknown - possible driver issue")

        return max(score, 0), issues

    def _check_display_health(self, device: Dict[str, Any]) -> tuple:
        """Check display health."""
        score = 100
        issues = []

        if device.get("status") != "active":
            score -= 40
            issues.append("Display inactive")

        resolution = str(device.get("resolution", ""))
        if resolution == "N/A" or not resolution:
            score -= 20
            issues.append("Resolution not detected")

        if device.get("manufacturer") == "N/A":
            score -= 5
            issues.append("Manufacturer unknown")

        return max(score, 0), issues

    def _check_audio_health(self, device: Dict[str, Any]) -> tuple:
        """Check audio device health."""
        score = 100
        issues = []

        if device.get("status") not in ("available", "OK"):
            score -= 40
            issues.append(f"Audio device status: {device.get('status')}")

        if device.get("sample_rate") == "N/A":
            score -= 10
            issues.append("Sample rate not detected")

        return max(score, 0), issues

    def _check_network_health(self, device: Dict[str, Any]) -> tuple:
        """Check network adapter health."""
        score = 100
        issues = []

        if device.get("status") != "up":
            score -= 30
            issues.append(f"Interface {device.get('status')}")

        if device.get("carrier") is False:
            score -= 30
            issues.append("No carrier detected")

        if device.get("ip_address") == "N/A":
            score -= 15
            issues.append("No IP address assigned")

        if device.get("mac_address") == "N/A":
            score -= 5
            issues.append("MAC address not detected")

        return max(score, 0), issues

    def _check_bluetooth_health(self, device: Dict[str, Any]) -> tuple:
        """Check Bluetooth device health."""
        score = 100
        issues = []

        if not device.get("paired"):
            score -= 20
            issues.append("Not paired")

        if not device.get("connected"):
            score -= 15
            issues.append("Not connected")

        if device.get("name") in ("Unknown", "Unknown Device"):
            score -= 10
            issues.append("Device name unknown")

        return max(score, 0), issues

    def _check_storage_health(self, device: Dict[str, Any]) -> tuple:
        """Check storage device health."""
        score = 100
        issues = []

        if device.get("status") != "active":
            score -= 40
            issues.append(f"Storage status: {device.get('status')}")

        size_str = str(device.get("size", "0"))
        try:
            size_gb = float(size_str.replace(" GB", "").replace(" TB", ""))
            if "TB" in size_str:
                size_gb *= 1024
            if size_gb < 10:
                score -= 10
                issues.append("Very small storage capacity")
        except ValueError:
            pass

        if device.get("storage_type") == "HDD":
            score -= 5
            issues.append("HDD - consider upgrading to SSD")

        return max(score, 0), issues

    def _check_generic_health(self, device: Dict[str, Any]) -> tuple:
        """Generic health check for unknown device types."""
        score = 100
        issues = []

        if device.get("status") not in ("active", "connected", "available", "OK", "up"):
            score -= 30
            issues.append(f"Unusual status: {device.get('status')}")

        if device.get("name") in ("Unknown", "Unknown Device", ""):
            score -= 15
            issues.append("Device name unknown")

        return max(score, 0), issues
