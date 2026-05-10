"""
Device Scanner Module
设备扫描模块 - 跨平台硬件外设检测核心引擎
"""

import os
import sys
import platform
import subprocess
from typing import List, Dict, Any


class DeviceScanner:
    """Cross-platform hardware device scanner."""

    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.system = platform.system().lower()
        self._scanners = {
            "usb": self._scan_usb,
            "display": self._scan_display,
            "audio": self._scan_audio,
            "network": self._scan_network,
            "bluetooth": self._scan_bluetooth,
            "storage": self._scan_storage,
        }

    def scan(self, category: str = "all") -> List[Dict[str, Any]]:
        """
        Scan devices by category.

        Args:
            category: Device category (all/usb/display/audio/network/bluetooth/storage)

        Returns:
            List of device info dictionaries
        """
        if category == "all":
            devices = []
            for cat, scanner_fn in self._scanners.items():
                try:
                    result = scanner_fn()
                    devices.extend(result)
                except Exception as e:
                    if self.verbose:
                        print(f"⚠️ Error scanning {cat}: {e}", file=sys.stderr)
            return devices
        elif category in self._scanners:
            return self._scanners[category]()
        else:
            return []

    # ─── USB Devices ───────────────────────────────────────────────

    def _scan_usb(self) -> List[Dict[str, Any]]:
        """Scan USB devices."""
        if self.system == "windows":
            return self._scan_usb_windows()
        elif self.system == "darwin":
            return self._scan_usb_macos()
        else:
            return self._scan_usb_linux()

    def _scan_usb_linux(self) -> List[Dict[str, Any]]:
        """Scan USB devices on Linux via /sys and lsusb."""
        devices = []
        # Method 1: Parse /sys/bus/usb/devices
        usb_base = "/sys/bus/usb/devices"
        if os.path.isdir(usb_base):
            for dev_name in os.listdir(usb_base):
                dev_path = os.path.join(usb_base, dev_name)
                vendor_file = os.path.join(dev_path, "idVendor")
                product_file = os.path.join(dev_path, "idProduct")
                if os.path.isfile(vendor_file) and os.path.isfile(product_file):
                    try:
                        with open(vendor_file) as f:
                            vendor_id = f.read().strip()
                        with open(product_file) as f:
                            product_id = f.read().strip()
                        name = self._read_sysfs(dev_path, "product") or "Unknown Device"
                        manufacturer = self._read_sysfs(dev_path, "manufacturer") or "Unknown"
                        speed = self._read_sysfs(dev_path, "speed")
                        dev_class = self._read_sysfs(dev_path, "bDeviceClass")
                        devices.append({
                            "device_type": "usb",
                            "name": name,
                            "manufacturer": manufacturer,
                            "vendor_id": vendor_id,
                            "product_id": product_id,
                            "address": dev_name,
                            "speed": f"{speed} Mbps" if speed else "N/A",
                            "device_class": self._usb_class_name(dev_class) if dev_class else "N/A",
                            "status": "connected",
                        })
                    except (IOError, OSError):
                        continue

        # Method 2: Fallback to lsusb
        if not devices:
            try:
                result = subprocess.run(
                    ["lsusb"],
                    capture_output=True, text=True, timeout=10
                )
                for line in result.stdout.strip().split("\n"):
                    if not line.strip():
                        continue
                    parts = line.split(" ", 1)
                    if len(parts) >= 2:
                        addr_part, desc = parts[0], parts[1]
                        devices.append({
                            "device_type": "usb",
                            "name": desc.strip(),
                            "manufacturer": "N/A",
                            "vendor_id": "N/A",
                            "product_id": "N/A",
                            "address": addr_part,
                            "speed": "N/A",
                            "device_class": "N/A",
                            "status": "connected",
                        })
            except (FileNotFoundError, subprocess.TimeoutExpired):
                pass

        return devices

    def _scan_usb_macos(self) -> List[Dict[str, Any]]:
        """Scan USB devices on macOS via system_profiler."""
        devices = []
        try:
            result = subprocess.run(
                ["system_profiler", "SPUSBDataType", "-json"],
                capture_output=True, text=True, timeout=30
            )
            import json
            data = json.loads(result.stdout)
            items = data.get("SPUSBDataType", [])
            devices = self._parse_macos_usb_tree(items)
        except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            if self.verbose:
                print(f"⚠️ macOS USB scan error: {e}", file=sys.stderr)
            # Fallback to ioreg
            try:
                result = subprocess.run(
                    ["ioreg", "-p", "IOUSB", "-l", "-w", "0"],
                    capture_output=True, text=True, timeout=15
                )
                for line in result.stdout.split("\n"):
                    if "USB" in line and "@=" in line:
                        devices.append({
                            "device_type": "usb",
                            "name": line.strip().split('"')[1] if '"' in line else "USB Device",
                            "manufacturer": "N/A",
                            "vendor_id": "N/A",
                            "product_id": "N/A",
                            "address": "N/A",
                            "speed": "N/A",
                            "device_class": "USB",
                            "status": "connected",
                        })
            except (FileNotFoundError, subprocess.TimeoutExpired):
                pass
        return devices

    def _parse_macos_usb_tree(self, items: list, depth: int = 0) -> list:
        """Recursively parse macOS USB device tree."""
        devices = []
        for item in items:
            if "_items" in item:
                devices.extend(self._parse_macos_usb_tree(item["_items"], depth + 1))
            name = item.get("_name", "Unknown")
            if name in ("USB 3.1 Bus", "USB 3.0 Bus", "USB 2.0 Bus", "USB Bus",
                        "USB31 Bus", "USB30 Bus", "USB20 Bus", "Host Controller"):
                continue
            devices.append({
                "device_type": "usb",
                "name": name,
                "manufacturer": item.get("manufacturer", "N/A"),
                "vendor_id": item.get("vendor_id", "N/A"),
                "product_id": item.get("device_id", "N/A"),
                "address": f"Location ID: {item.get('location_id', 'N/A')}",
                "speed": item.get("device_speed", "N/A"),
                "device_class": item.get("bcd_device", "N/A"),
                "status": "connected",
            })
        return devices

    def _scan_usb_windows(self) -> List[Dict[str, Any]]:
        """Scan USB devices on Windows via WMI/PowerShell."""
        devices = []
        try:
            ps_cmd = (
                "Get-PnpDevice -Class 'USB','WPD','Ports','Image' "
                "| Where-Object { $_.Status -eq 'OK' } "
                "| Select-Object FriendlyName, InstanceId, Class, Manufacturer "
                "| ConvertTo-Json"
            )
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_cmd],
                capture_output=True, text=True, timeout=30
            )
            import json
            if result.stdout.strip():
                data = json.loads(result.stdout)
                if isinstance(data, dict):
                    data = [data]
                for item in data:
                    instance_id = item.get("InstanceId", "")
                    devices.append({
                        "device_type": "usb",
                        "name": item.get("FriendlyName", "Unknown Device"),
                        "manufacturer": item.get("Manufacturer", "N/A"),
                        "vendor_id": self._extract_vid(instance_id),
                        "product_id": self._extract_pid(instance_id),
                        "address": instance_id,
                        "speed": "N/A",
                        "device_class": item.get("Class", "USB"),
                        "status": "connected",
                    })
        except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            if self.verbose:
                print(f"⚠️ Windows USB scan error: {e}", file=sys.stderr)
        return devices

    # ─── Display Devices ───────────────────────────────────────────

    def _scan_display(self) -> List[Dict[str, Any]]:
        """Scan display/monitor devices."""
        if self.system == "windows":
            return self._scan_display_windows()
        elif self.system == "darwin":
            return self._scan_display_macos()
        else:
            return self._scan_display_linux()

    def _scan_display_linux(self) -> List[Dict[str, Any]]:
        """Scan displays on Linux via xrandr or DRM."""
        devices = []
        # Method 1: xrandr
        try:
            result = subprocess.run(
                ["xrandr", "--query"],
                capture_output=True, text=True, timeout=10
            )
            current = None
            for line in result.stdout.split("\n"):
                line = line.strip()
                if " connected" in line:
                    parts = line.split(" connected")
                    name = parts[0].strip()
                    info = parts[1].strip().split(" (")[0] if len(parts) > 1 else ""
                    res = ""
                    if info and "x" in info:
                        res = info.split()[0] if info.split() else ""
                    devices.append({
                        "device_type": "display",
                        "name": name,
                        "manufacturer": "N/A",
                        "resolution": res or "N/A",
                        "refresh_rate": "N/A",
                        "connection": info or "connected",
                        "status": "active",
                        "primary": "primary" in line,
                    })
                    current = name
                elif current and "*" in line:
                    res_part = line.strip().split()[0]
                    for d in reversed(devices):
                        if d["name"] == current and d["resolution"] == "N/A":
                            d["resolution"] = res_part
                            break
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        # Method 2: Parse /sys/class/drm
        if not devices:
            drm_base = "/sys/class/drm"
            if os.path.isdir(drm_base):
                for card in os.listdir(drm_base):
                    if card.startswith("card") and "-" in card:
                        status_file = os.path.join(drm_base, card, "status")
                        if os.path.isfile(status_file):
                            with open(status_file) as f:
                                status = f.read().strip()
                            if status == "connected":
                                devices.append({
                                    "device_type": "display",
                                    "name": card,
                                    "manufacturer": "N/A",
                                    "resolution": "N/A",
                                    "refresh_rate": "N/A",
                                    "connection": "connected",
                                    "status": "active",
                                    "primary": False,
                                })
        return devices

    def _scan_display_macos(self) -> List[Dict[str, Any]]:
        """Scan displays on macOS."""
        devices = []
        try:
            result = subprocess.run(
                ["system_profiler", "SPDisplaysDataType", "-json"],
                capture_output=True, text=True, timeout=15
            )
            import json
            data = json.loads(result.stdout)
            displays = data.get("SPDisplaysDataType", [])
            for disp in displays:
                devices.append({
                    "device_type": "display",
                    "name": disp.get("_name", "Unknown Display"),
                    "manufacturer": disp.get("spdisplays_vendor", "N/A"),
                    "resolution": disp.get("_spdisplays_resolution", "N/A"),
                    "refresh_rate": str(disp.get("spdisplays_refreshrate", "N/A")),
                    "connection": disp.get("spdisplays_connection_type", "N/A"),
                    "status": "active",
                    "primary": disp.get("spdisplays_main", "N/A") == "spdisplays_yes",
                })
        except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            if self.verbose:
                print(f"⚠️ macOS display scan error: {e}", file=sys.stderr)
        return devices

    def _scan_display_windows(self) -> List[Dict[str, Any]]:
        """Scan displays on Windows via PowerShell."""
        devices = []
        try:
            ps_cmd = (
                "Get-CimInstance -ClassName Win32_DesktopMonitor "
                "| Select-Object Name, MonitorType, ScreenWidth, ScreenHeight, "
                "PixelsPerXLogicalInch, Availability "
                "| ConvertTo-Json"
            )
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_cmd],
                capture_output=True, text=True, timeout=15
            )
            import json
            if result.stdout.strip():
                data = json.loads(result.stdout)
                if isinstance(data, dict):
                    data = [data]
                for item in data:
                    w = item.get("ScreenWidth", 0)
                    h = item.get("ScreenHeight", 0)
                    devices.append({
                        "device_type": "display",
                        "name": item.get("Name", "Unknown Monitor"),
                        "manufacturer": item.get("MonitorType", "N/A"),
                        "resolution": f"{w}x{h}" if w and h else "N/A",
                        "refresh_rate": "N/A",
                        "connection": "N/A",
                        "status": "active" if item.get("Availability", 0) == 3 else "inactive",
                        "primary": False,
                    })
        except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            if self.verbose:
                print(f"⚠️ Windows display scan error: {e}", file=sys.stderr)
        return devices

    # ─── Audio Devices ─────────────────────────────────────────────

    def _scan_audio(self) -> List[Dict[str, Any]]:
        """Scan audio devices."""
        if self.system == "windows":
            return self._scan_audio_windows()
        elif self.system == "darwin":
            return self._scan_audio_macos()
        else:
            return self._scan_audio_linux()

    def _scan_audio_linux(self) -> List[Dict[str, Any]]:
        """Scan audio devices on Linux via ALSA/PulseAudio/PipeWire."""
        devices = []
        # Method 1: /proc/asound
        cards_file = "/proc/asound/cards"
        if os.path.isfile(cards_file):
            try:
                with open(cards_file) as f:
                    content = f.read()
                lines = content.split("\n")
                i = 0
                while i < len(lines):
                    if lines[i].strip().startswith(tuple(str(n) + " " for n in range(10))):
                        idx = lines[i].strip().split(":")[0].strip()
                        name = lines[i + 1].strip() if i + 1 < len(lines) else "Unknown"
                        devices.append({
                            "device_type": "audio",
                            "name": name,
                            "manufacturer": "N/A",
                            "audio_type": "ALSA",
                            "sample_rate": "N/A",
                            "channels": "N/A",
                            "status": "available",
                        })
                        i += 3
                    else:
                        i += 1
            except IOError:
                pass

        # Method 2: pactl list (PulseAudio/PipeWire)
        if not devices:
            try:
                result = subprocess.run(
                    ["pactl", "list", "short", "sinks"],
                    capture_output=True, text=True, timeout=10
                )
                for line in result.stdout.strip().split("\n"):
                    if line.strip():
                        parts = line.strip().split("\t")
                        name = parts[1] if len(parts) > 1 else "Unknown"
                        devices.append({
                            "device_type": "audio",
                            "name": name,
                            "manufacturer": "N/A",
                            "audio_type": "PulseAudio/PipeWire",
                            "sample_rate": "N/A",
                            "channels": "N/A",
                            "status": "available",
                        })
            except (FileNotFoundError, subprocess.TimeoutExpired):
                pass

        # Method 3: arecord/aplay
        if not devices:
            try:
                result = subprocess.run(
                    ["aplay", "-l"],
                    capture_output=True, text=True, timeout=10
                )
                for line in result.stdout.split("\n"):
                    if "card" in line and ":" in line:
                        devices.append({
                            "device_type": "audio",
                            "name": line.strip().split(":")[1].strip().rstrip("["),
                            "manufacturer": "N/A",
                            "audio_type": "ALSA",
                            "sample_rate": "N/A",
                            "channels": "N/A",
                            "status": "available",
                        })
            except (FileNotFoundError, subprocess.TimeoutExpired):
                pass

        return devices

    def _scan_audio_macos(self) -> List[Dict[str, Any]]:
        """Scan audio devices on macOS."""
        devices = []
        try:
            result = subprocess.run(
                ["system_profiler", "SPAudioDataType", "-json"],
                capture_output=True, text=True, timeout=15
            )
            import json
            data = json.loads(result.stdout)
            audio_data = data.get("SPAudioDataType", [])
            for item in audio_data:
                devices.append({
                    "device_type": "audio",
                    "name": item.get("_name", "Unknown Audio Device"),
                    "manufacturer": item.get("coreaudio_device_manufacturer", "N/A"),
                    "audio_type": "CoreAudio",
                    "sample_rate": str(item.get("coreaudio_sample_rate", "N/A")),
                    "channels": str(item.get("coreaudio_channel_count", "N/A")),
                    "status": "available",
                })
        except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            if self.verbose:
                print(f"⚠️ macOS audio scan error: {e}", file=sys.stderr)
        return devices

    def _scan_audio_windows(self) -> List[Dict[str, Any]]:
        """Scan audio devices on Windows."""
        devices = []
        try:
            ps_cmd = (
                "Get-CimInstance -ClassName Win32_SoundDevice "
                "| Select-Object Name, Manufacturer, Status, ProductName "
                "| ConvertTo-Json"
            )
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_cmd],
                capture_output=True, text=True, timeout=15
            )
            import json
            if result.stdout.strip():
                data = json.loads(result.stdout)
                if isinstance(data, dict):
                    data = [data]
                for item in data:
                    devices.append({
                        "device_type": "audio",
                        "name": item.get("Name", "Unknown Audio Device"),
                        "manufacturer": item.get("Manufacturer", "N/A"),
                        "audio_type": "Windows Audio",
                        "sample_rate": "N/A",
                        "channels": "N/A",
                        "status": "OK" if item.get("Status", "") == "OK" else "error",
                    })
        except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            if self.verbose:
                print(f"⚠️ Windows audio scan error: {e}", file=sys.stderr)
        return devices

    # ─── Network Devices ───────────────────────────────────────────

    def _scan_network(self) -> List[Dict[str, Any]]:
        """Scan network adapters."""
        if self.system == "windows":
            return self._scan_network_windows()
        elif self.system == "darwin":
            return self._scan_network_macos()
        else:
            return self._scan_network_linux()

    def _scan_network_linux(self) -> List[Dict[str, Any]]:
        """Scan network devices on Linux."""
        devices = []
        # Method 1: /sys/class/net
        net_base = "/sys/class/net"
        if os.path.isdir(net_base):
            for iface in os.listdir(net_base):
                if iface == "lo":
                    continue
                iface_path = os.path.join(net_base, iface)
                operstate = self._read_sysfs(iface_path, "operstate")
                address = self._read_sysfs(iface_path, "address") or "N/A"
                mtu = self._read_sysfs(iface_path, "mtu") or "N/A"
                speed = self._read_sysfs(iface_path, "speed")
                carrier = self._read_sysfs(iface_path, "carrier")
                devices.append({
                    "device_type": "network",
                    "name": iface,
                    "manufacturer": "N/A",
                    "mac_address": address,
                    "ip_address": self._get_ip_address(iface),
                    "speed": f"{speed} Mbps" if speed and speed != "N/A" else "N/A",
                    "mtu": mtu,
                    "status": "up" if operstate == "up" else operstate or "unknown",
                    "carrier": carrier == "1" if carrier else None,
                })

        # Method 2: ip link
        if not devices:
            try:
                result = subprocess.run(
                    ["ip", "-br", "link"],
                    capture_output=True, text=True, timeout=10
                )
                for line in result.stdout.strip().split("\n"):
                    if line.strip():
                        parts = line.split()
                        if len(parts) >= 2:
                            devices.append({
                                "device_type": "network",
                                "name": parts[0],
                                "manufacturer": "N/A",
                                "mac_address": "N/A",
                                "ip_address": "N/A",
                                "speed": "N/A",
                                "mtu": "N/A",
                                "status": "up" if "UP" in line else "down",
                                "carrier": "UP" in line,
                            })
            except (FileNotFoundError, subprocess.TimeoutExpired):
                pass

        return devices

    def _scan_network_macos(self) -> List[Dict[str, Any]]:
        """Scan network devices on macOS."""
        devices = []
        try:
            result = subprocess.run(
                ["networksetup", "-listallhardwareports"],
                capture_output=True, text=True, timeout=10
            )
            lines = result.stdout.strip().split("\n")
            i = 0
            while i < len(lines):
                if lines[i].startswith("Hardware Port:"):
                    name = lines[i].split(":", 1)[1].strip()
                    device = lines[i + 1].split(":", 1)[1].strip() if i + 1 < len(lines) else "N/A"
                    mac = lines[i + 2].split(":", 1)[1].strip() if i + 2 < len(lines) else "N/A"
                    devices.append({
                        "device_type": "network",
                        "name": name,
                        "manufacturer": "N/A",
                        "mac_address": mac,
                        "ip_address": self._get_ip_address(device),
                        "speed": "N/A",
                        "mtu": "N/A",
                        "status": "active",
                        "carrier": True,
                    })
                    i += 3
                else:
                    i += 1
        except (FileNotFoundError, subprocess.TimeoutExpired) as e:
            if self.verbose:
                print(f"⚠️ macOS network scan error: {e}", file=sys.stderr)
        return devices

    def _scan_network_windows(self) -> List[Dict[str, Any]]:
        """Scan network devices on Windows."""
        devices = []
        try:
            ps_cmd = (
                "Get-CimInstance -ClassName Win32_NetworkAdapter "
                "| Where-Object { $_.PhysicalAdapter -eq $true } "
                "| Select-Object Name, Manufacturer, MACAddress, "
                "NetConnectionStatus, Speed, AdapterType "
                "| ConvertTo-Json"
            )
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_cmd],
                capture_output=True, text=True, timeout=15
            )
            import json
            if result.stdout.strip():
                data = json.loads(result.stdout)
                if isinstance(data, dict):
                    data = [data]
                status_map = {2: "connected", 7: "disconnected", 4: "unreachable"}
                for item in data:
                    speed = item.get("Speed", 0)
                    devices.append({
                        "device_type": "network",
                        "name": item.get("Name", "Unknown Adapter"),
                        "manufacturer": item.get("Manufacturer", "N/A"),
                        "mac_address": item.get("MACAddress", "N/A"),
                        "ip_address": "N/A",
                        "speed": f"{speed / 1_000_000:.0f} Mbps" if speed else "N/A",
                        "mtu": "N/A",
                        "status": status_map.get(item.get("NetConnectionStatus", 0), "unknown"),
                        "carrier": item.get("NetConnectionStatus", 0) == 2,
                    })
        except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            if self.verbose:
                print(f"⚠️ Windows network scan error: {e}", file=sys.stderr)
        return devices

    # ─── Bluetooth Devices ─────────────────────────────────────────

    def _scan_bluetooth(self) -> List[Dict[str, Any]]:
        """Scan Bluetooth devices."""
        if self.system == "windows":
            return self._scan_bluetooth_windows()
        elif self.system == "darwin":
            return self._scan_bluetooth_macos()
        else:
            return self._scan_bluetooth_linux()

    def _scan_bluetooth_linux(self) -> List[Dict[str, Any]]:
        """Scan Bluetooth devices on Linux via bluetoothctl."""
        devices = []
        # Method 1: bluetoothctl
        try:
            result = subprocess.run(
                ["bluetoothctl", "devices"],
                capture_output=True, text=True, timeout=10
            )
            for line in result.stdout.strip().split("\n"):
                if line.strip().startswith("Device"):
                    parts = line.strip().split(" ", 2)
                    if len(parts) >= 3:
                        devices.append({
                            "device_type": "bluetooth",
                            "name": parts[2],
                            "manufacturer": "N/A",
                            "address": parts[1],
                            "bluetooth_version": "N/A",
                            "paired": False,
                            "connected": False,
                            "status": "available",
                        })
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        # Method 2: hcitool (deprecated but still available)
        if not devices:
            try:
                result = subprocess.run(
                    ["hcitool", "dev"],
                    capture_output=True, text=True, timeout=10
                )
                for line in result.stdout.strip().split("\n")[1:]:
                    if line.strip():
                        parts = line.strip().split("\t")
                        if len(parts) >= 2:
                            devices.append({
                                "device_type": "bluetooth",
                                "name": "Bluetooth Device",
                                "manufacturer": "N/A",
                                "address": parts[1],
                                "bluetooth_version": "N/A",
                                "paired": False,
                                "connected": True,
                                "status": "connected",
                            })
            except (FileNotFoundError, subprocess.TimeoutExpired):
                pass

        # Check paired status
        try:
            paired_result = subprocess.run(
                ["bluetoothctl", "paired-devices"],
                capture_output=True, text=True, timeout=10
            )
            paired_addrs = set()
            for line in paired_result.stdout.strip().split("\n"):
                if line.strip().startswith("Device"):
                    parts = line.strip().split(" ", 2)
                    if len(parts) >= 2:
                        paired_addrs.add(parts[1])
            for d in devices:
                if d["address"] in paired_addrs:
                    d["paired"] = True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        return devices

    def _scan_bluetooth_macos(self) -> List[Dict[str, Any]]:
        """Scan Bluetooth devices on macOS."""
        devices = []
        try:
            result = subprocess.run(
                ["system_profiler", "SPBluetoothDataType", "-json"],
                capture_output=True, text=True, timeout=15
            )
            import json
            data = json.loads(result.stdout)
            bt_data = data.get("SPBluetoothDataType", [])
            for item in bt_data:
                devices_found = item.get("device_connected", [])
                if isinstance(devices_found, list):
                    for dev in devices_found:
                        devices.append({
                            "device_type": "bluetooth",
                            "name": dev.get("_name", "Unknown"),
                            "manufacturer": dev.get("device_vendor", "N/A"),
                            "address": dev.get("device_address", "N/A"),
                            "bluetooth_version": "N/A",
                            "paired": True,
                            "connected": True,
                            "status": "connected",
                        })
                # Also check device_title for newer macOS
                if isinstance(devices_found, dict):
                    for key, dev in devices_found.items():
                        if isinstance(dev, dict):
                            devices.append({
                                "device_type": "bluetooth",
                                "name": dev.get("_name", key),
                                "manufacturer": dev.get("device_vendor", "N/A"),
                                "address": dev.get("device_address", "N/A"),
                                "bluetooth_version": "N/A",
                                "paired": True,
                                "connected": dev.get("device_connected", "attrib_Yes") == "attrib_Yes",
                                "status": "connected" if dev.get("device_connected") == "attrib_Yes" else "paired",
                            })
        except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            if self.verbose:
                print(f"⚠️ macOS Bluetooth scan error: {e}", file=sys.stderr)
        return devices

    def _scan_bluetooth_windows(self) -> List[Dict[str, Any]]:
        """Scan Bluetooth devices on Windows."""
        devices = []
        try:
            ps_cmd = (
                "Get-PnpDevice -Class Bluetooth "
                "| Where-Object { $_.Status -eq 'OK' } "
                "| Select-Object FriendlyName, InstanceId, Status "
                "| ConvertTo-Json"
            )
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_cmd],
                capture_output=True, text=True, timeout=15
            )
            import json
            if result.stdout.strip():
                data = json.loads(result.stdout)
                if isinstance(data, dict):
                    data = [data]
                for item in data:
                    instance_id = item.get("InstanceId", "")
                    devices.append({
                        "device_type": "bluetooth",
                        "name": item.get("FriendlyName", "Unknown"),
                        "manufacturer": "N/A",
                        "address": instance_id,
                        "bluetooth_version": "N/A",
                        "paired": True,
                        "connected": True,
                        "status": "connected",
                    })
        except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            if self.verbose:
                print(f"⚠️ Windows Bluetooth scan error: {e}", file=sys.stderr)
        return devices

    # ─── Storage Devices ───────────────────────────────────────────

    def _scan_storage(self) -> List[Dict[str, Any]]:
        """Scan storage devices."""
        if self.system == "windows":
            return self._scan_storage_windows()
        elif self.system == "darwin":
            return self._scan_storage_macos()
        else:
            return self._scan_storage_linux()

    def _scan_storage_linux(self) -> List[Dict[str, Any]]:
        """Scan storage devices on Linux."""
        devices = []
        block_base = "/sys/block"
        if os.path.isdir(block_base):
            for dev in os.listdir(block_base):
                dev_path = os.path.join(block_base, dev)
                size_file = os.path.join(dev_path, "size")
                model_file = os.path.join(dev_path, "device/model")
                vendor_file = os.path.join(dev_path, "device/vendor")
                removable_file = os.path.join(dev_path, "removable")
                rotational_file = os.path.join(dev_path, "queue/rotational")

                try:
                    size_sectors = int(self._read_sysfs(dev_path, "size") or 0)
                    size_gb = (size_sectors * 512) / (1024 ** 3)
                    model = self._read_sysfs(dev_path, "device/model") or dev
                    vendor = self._read_sysfs(dev_path, "device/vendor") or "N/A"
                    removable = self._read_sysfs(dev_path, "removable") == "1"
                    rotational = self._read_sysfs(dev_path, "queue/rotational") == "1"

                    devices.append({
                        "device_type": "storage",
                        "name": f"{model.strip()} ({dev})",
                        "manufacturer": vendor.strip(),
                        "size": f"{size_gb:.1f} GB",
                        "storage_type": "HDD" if rotational else "SSD",
                        "removable": removable,
                        "interface": self._guess_interface(dev),
                        "status": "active",
                    })
                except (IOError, OSError, ValueError):
                    continue
        return devices

    def _scan_storage_macos(self) -> List[Dict[str, Any]]:
        """Scan storage devices on macOS."""
        devices = []
        try:
            result = subprocess.run(
                ["diskutil", "list", "-json"],
                capture_output=True, text=True, timeout=15
            )
            import json
            data = json.loads(result.stdout)
            disks = data.get("AllDisksAndPartitions", [])
            for disk in disks:
                size = disk.get("Size", 0)
                size_gb = size / (1024 ** 3) if size else 0
                devices.append({
                    "device_type": "storage",
                    "name": disk.get("Content", "Unknown"),
                    "manufacturer": disk.get("BusProtocol", "N/A"),
                    "size": f"{size_gb:.1f} GB",
                    "storage_type": disk.get("SolidState", "Unknown"),
                    "removable": disk.get("Removable", "Unknown"),
                    "interface": disk.get("BusProtocol", "N/A"),
                    "status": "active",
                })
        except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            if self.verbose:
                print(f"⚠️ macOS storage scan error: {e}", file=sys.stderr)
        return devices

    def _scan_storage_windows(self) -> List[Dict[str, Any]]:
        """Scan storage devices on Windows."""
        devices = []
        try:
            ps_cmd = (
                "Get-CimInstance -ClassName Win32_DiskDrive "
                "| Select-Object Model, Manufacturer, Size, MediaType, InterfaceType, Status "
                "| ConvertTo-Json"
            )
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_cmd],
                capture_output=True, text=True, timeout=15
            )
            import json
            if result.stdout.strip():
                data = json.loads(result.stdout)
                if isinstance(data, dict):
                    data = [data]
                for item in data:
                    size = item.get("Size", 0)
                    size_gb = size / (1024 ** 3) if size else 0
                    media = item.get("MediaType", "")
                    devices.append({
                        "device_type": "storage",
                        "name": item.get("Model", "Unknown Drive"),
                        "manufacturer": item.get("Manufacturer", "N/A"),
                        "size": f"{size_gb:.1f} GB",
                        "storage_type": "SSD" if "SSD" in str(media) else "HDD",
                        "removable": "Removable" in str(media),
                        "interface": item.get("InterfaceType", "N/A"),
                        "status": item.get("Status", "Unknown").lower(),
                    })
        except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            if self.verbose:
                print(f"⚠️ Windows storage scan error: {e}", file=sys.stderr)
        return devices

    # ─── Utility Methods ───────────────────────────────────────────

    @staticmethod
    def _read_sysfs(path: str, filename: str) -> str:
        """Read a sysfs file and return its content."""
        filepath = os.path.join(path, filename)
        try:
            with open(filepath) as f:
                return f.read().strip()
        except (IOError, OSError):
            return ""

    @staticmethod
    def _usb_class_name(class_code: str) -> str:
        """Map USB class code to human-readable name."""
        class_map = {
            "00": "Defined at Interface level",
            "01": "Audio",
            "02": "Communications and CDC Control",
            "03": "Human Interface Device (HID)",
            "05": "Physical",
            "06": "Image",
            "07": "Printer",
            "08": "Mass Storage",
            "09": "Hub",
            "0a": "CDC-Data",
            "0b": "Smart Card",
            "0d": "Content Security",
            "0e": "Video",
            "0f": "Personal Healthcare",
            "10": "Audio/Video Devices",
            "11": "Billboard Device",
            "12": "USB Type-C Bridge",
            "dc": "Diagnostic Device",
            "e0": "Wireless Controller",
            "ef": "Miscellaneous",
            "fe": "Application Specific",
            "ff": "Vendor Specific",
        }
        return class_map.get(class_code.lower(), f"Class {class_code}")

    @staticmethod
    def _extract_vid(instance_id: str) -> str:
        """Extract Vendor ID from Windows device instance ID."""
        import re
        match = re.search(r'VID_([0-9A-Fa-f]{4})', instance_id)
        return match.group(1).upper() if match else "N/A"

    @staticmethod
    def _extract_pid(instance_id: str) -> str:
        """Extract Product ID from Windows device instance ID."""
        import re
        match = re.search(r'PID_([0-9A-Fa-f]{4})', instance_id)
        return match.group(1).upper() if match else "N/A"

    @staticmethod
    def _get_ip_address(interface: str) -> str:
        """Get IP address for a network interface."""
        try:
            result = subprocess.run(
                ["ip", "-4", "addr", "show", interface],
                capture_output=True, text=True, timeout=5
            )
            for line in result.stdout.split("\n"):
                if "inet " in line:
                    return line.strip().split()[1].split("/")[0]
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass
        return "N/A"

    @staticmethod
    def _guess_interface(dev_name: str) -> str:
        """Guess storage interface from device name."""
        if dev_name.startswith("sd"):
            return "SATA/USB"
        elif dev_name.startswith("nvme"):
            return "NVMe"
        elif dev_name.startswith("vd"):
            return "Virtio"
        elif dev_name.startswith("mmc"):
            return "eMMC/SD"
        elif dev_name.startswith("md"):
            return "RAID"
        return "Unknown"
