<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-blue.svg" alt="Version" />
  <img src="https://img.shields.io/badge/python-3.8+-green.svg" alt="Python" />
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License" />
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="Platform" />
  <img src="https://img.shields.io/badge/dependencies-zero%20core-red.svg" alt="Zero Dependencies" />
</p>

<h1 align="center">🔍 DeviceLens</h1>

<p align="center">
  <strong>Cross-Platform Hardware Peripheral Intelligent Detection Engine</strong><br/>
  跨平台硬件外设智能检测引擎
</p>

<p align="center">
  <a href="#-简体中文">简体中文</a> ·
  <a href="#-繁體中文">繁體中文</a> ·
  <a href="#-english">English</a>
</p>

---

<a id="简体中文"></a>

## 🇨🇳 简体中文

### 🎉 项目介绍

**DeviceLens** 是一款轻量级、零核心依赖的跨平台硬件外设智能检测引擎。它能帮你快速扫描和识别连接到电脑的各种硬件设备，包括 USB 设备、显示器、音频设备、网络适配器、蓝牙外设和存储设备。

**💡 灵感来源**：受到 macOS 上热门工具 [whatcable](https://github.com/darrylmorley/whatcable)（USB-C 线缆检测）的启发，但 DeviceLens 将检测范围扩展到了所有类型的硬件外设，并且支持 Windows、macOS 和 Linux 三大平台。

**🚀 自研差异化亮点**：
- ✅ **真正的跨平台** — 一套代码支持 Windows、macOS、Linux
- ✅ **六大设备类型** — USB、显示器、音频、网络、蓝牙、存储全覆盖
- ✅ **零核心依赖** — 纯 Python 标准库实现，无需安装任何第三方包
- ✅ **智能健康评估** — 自动评估设备健康状态，发现潜在问题
- ✅ **多种输出格式** — 表格、JSON、树状图、CSV、Markdown 五种格式
- ✅ **实时监控模式** — 监控设备热插拔变化
- ✅ **一键导出** — 支持导出为 JSON/CSV 文件

### ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🔌 **USB 设备扫描** | 检测 USB 设备名称、厂商、VID/PID、速度、设备类别 |
| 🖥️ **显示器检测** | 获取显示器分辨率、刷新率、连接类型、主显示器标识 |
| 🔊 **音频设备** | 扫描音频输入/输出设备、采样率、声道数 |
| 🌐 **网络适配器** | 检测网卡 MAC/IP 地址、速度、MTU、连接状态 |
| 📡 **蓝牙设备** | 列出蓝牙设备、配对状态、连接状态 |
| 💾 **存储设备** | 检测硬盘/SSD 容量、类型、接口、可移除状态 |
| 🩺 **健康评估** | 智能分析设备状态，给出健康评分和问题提示 |
| 👀 **实时监控** | 监控设备热插拔，实时显示新增/移除设备 |
| 📊 **多格式输出** | 表格 / JSON / 树状 / CSV / Markdown |

### 🚀 快速开始

**环境要求**：Python 3.8+

**安装**：

```bash
# 从 PyPI 安装（推荐）
pip install devicelens

# 或从源码安装
git clone https://github.com/gitstq/DeviceLens.git
cd DeviceLens
pip install -e .
```

**使用**：

```bash
# 扫描所有设备
devicelens

# 扫描指定类型
devicelens usb
devicelens display
devicelens audio
devicelens network
devicelens bluetooth
devicelens storage

# 指定输出格式
devicelens --format json
devicelens --format tree
devicelens --format csv
devicelens --format markdown

# 包含健康评估
devicelens --health

# 实时监控设备变化
devicelens --watch

# 导出结果到文件
devicelens --export devices.json
devicelens --export devices.csv

# 显示详细信息
devicelens -v

# 查看版本
devicelens --version
```

### 📖 详细使用指南

#### 扫描 USB 设备（树状视图）

```bash
devicelens usb --tree
```

输出示例：
```
🔌 usb/
├── USB Keyboard [connected]
│   ├── Manufacturer: Logitech
│   ├── Vendor ID: 046D
│   ├── Speed: 12 Mbps
│   └── Class: Human Interface Device (HID)
└── USB Mouse [connected]
    ├── Manufacturer: Razer
    ├── Vendor ID: 1532
    └── Speed: 480 Mbps
```

#### 网络设备健康检查

```bash
devicelens network --health
```

#### 实时监控设备变化

```bash
devicelens --watch --interval 2
```

#### 作为 Python 库使用

```python
from devicelens.scanner import DeviceScanner
from devicelens.health import HealthChecker

scanner = DeviceScanner(verbose=True)

# 扫描所有 USB 设备
usb_devices = scanner.scan("usb")
for dev in usb_devices:
    print(f"{dev['name']} - {dev['manufacturer']}")

# 带健康评估的扫描
checker = HealthChecker()
devices = scanner.scan("all")
devices = checker.assess(devices)
for dev in devices:
    if dev["health_score"] < 80:
        print(f"⚠️ {dev['name']}: Health={dev['health_score']}, Issues={dev['health_issues']}")
```

### 💡 设计思路与迭代规划

**设计理念**：
- **零依赖哲学**：核心功能完全基于 Python 标准库和系统原生命令，无需安装任何第三方包
- **渐进式检测**：每种设备类型都有多种检测方法作为降级方案，确保最大兼容性
- **结构化输出**：所有设备信息统一为字典格式，方便程序化处理

**技术选型**：
- Python 3.8+ — 最大兼容性
- 系统原生命令 — Linux(lsusb/xrandr/pactl/ip)、macOS(system_profiler/networksetup/diskutil)、Windows(PowerShell/WMI)

**后续迭代计划**：
- [ ] 添加 GPU 显卡检测
- [ ] 添加打印机/扫描仪检测
- [ ] 添加设备性能基准测试
- [ ] 添加 Web UI 界面
- [ ] 支持远程设备扫描（SSH）
- [ ] 添加设备驱动版本检测

### 📦 打包与部署指南

```bash
# 构建 wheel 包
pip install build
python -m build

# 安装生成的包
pip install dist/devicelens-1.0.0-py3-none-any.whl
```

### 🤝 贡献指南

欢迎贡献！请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

提交规范：`feat:` / `fix:` / `docs:` / `refactor:` / `test:` / `chore:`

### 📄 开源协议

[MIT License](LICENSE) © 2026 gitstq

---

<a id="繁體中文"></a>

## 🇹🇼 繁體中文

### 🎉 專案介紹

**DeviceLens** 是一款輕量級、零核心依賴的跨平台硬體外設智慧檢測引擎。它能幫你快速掃描和識別連接到電腦的各種硬體設備，包括 USB 設備、顯示器、音訊設備、網路適配器、藍牙外設和儲存設備。

**💡 靈感來源**：受到 macOS 上熱門工具 [whatcable](https://github.com/darrylmorley/whatcable)（USB-C 線纜檢測）的啟發，但 DeviceLens 將檢測範圍擴展到了所有類型的硬體外設，並且支援 Windows、macOS 和 Linux 三大平台。

**🚀 自研差異化亮點**：
- ✅ **真正的跨平台** — 一套程式碼支援 Windows、macOS、Linux
- ✅ **六大設備類型** — USB、顯示器、音訊、網路、藍牙、儲存全覆蓋
- ✅ **零核心依賴** — 純 Python 標準庫實現，無需安裝任何第三方套件
- ✅ **智慧健康評估** — 自動評估設備健康狀態，發現潛在問題
- ✅ **多種輸出格式** — 表格、JSON、樹狀圖、CSV、Markdown 五種格式
- ✅ **即時監控模式** — 監控設備熱插拔變化
- ✅ **一鍵匯出** — 支援匯出為 JSON/CSV 檔案

### ✨ 核心特性

| 特性 | 說明 |
|------|------|
| 🔌 **USB 設備掃描** | 檢測 USB 設備名稱、廠商、VID/PID、速度、設備類別 |
| 🖥️ **顯示器檢測** | 獲取顯示器解析度、更新率、連接類型、主顯示器標識 |
| 🔊 **音訊設備** | 掃描音訊輸入/輸出設備、取樣率、聲道數 |
| 🌐 **網路適配器** | 檢測網卡 MAC/IP 位址、速度、MTU、連接狀態 |
| 📡 **藍牙設備** | 列出藍牙設備、配對狀態、連接狀態 |
| 💾 **儲存設備** | 檢測硬碟/SSD 容量、類型、介面、可移除狀態 |
| 🩺 **健康評估** | 智慧分析設備狀態，給出健康評分和問題提示 |
| 👀 **即時監控** | 監控設備熱插拔，即時顯示新增/移除設備 |
| 📊 **多格式輸出** | 表格 / JSON / 樹狀 / CSV / Markdown |

### 🚀 快速開始

**環境要求**：Python 3.8+

**安裝**：

```bash
# 從 PyPI 安裝（推薦）
pip install devicelens

# 或從原始碼安裝
git clone https://github.com/gitstq/DeviceLens.git
cd DeviceLens
pip install -e .
```

**使用**：

```bash
# 掃描所有設備
devicelens

# 掃描指定類型
devicelens usb
devicelens display
devicelens network

# 指定輸出格式
devicelens --format json
devicelens --format tree

# 包含健康評估
devicelens --health

# 即時監控設備變化
devicelens --watch

# 匯出結果到檔案
devicelens --export devices.json
```

### 📖 詳細使用指南

#### 作為 Python 函式庫使用

```python
from devicelens.scanner import DeviceScanner
from devicelens.health import HealthChecker

scanner = DeviceScanner(verbose=True)

# 掃描所有 USB 設備
usb_devices = scanner.scan("usb")
for dev in usb_devices:
    print(f"{dev['name']} - {dev['manufacturer']}")

# 帶健康評估的掃描
checker = HealthChecker()
devices = checker.scan("all")
devices = checker.assess(devices)
```

### 💡 設計思路與迭代規劃

**設計理念**：
- **零依賴哲學**：核心功能完全基於 Python 標準庫和系統原生命令
- **漸進式檢測**：每種設備類型都有多種檢測方法作為降級方案
- **結構化輸出**：所有設備資訊統一為字典格式，方便程式化處理

**後續迭代計畫**：
- [ ] 新增 GPU 顯示卡檢測
- [ ] 新增印表機/掃描器檢測
- [ ] 新增 Web UI 介面
- [ ] 支援遠端設備掃描（SSH）

### 🤝 貢獻指南

歡迎貢獻！請閱讀 [CONTRIBUTING.md](CONTRIBUTING.md) 了解詳情。

### 📄 開源協議

[MIT License](LICENSE) © 2026 gitstq

---

<a id="english"></a>

## 🇺🇸 English

### 🎉 Introduction

**DeviceLens** is a lightweight, zero-core-dependency cross-platform hardware peripheral intelligent detection engine. It helps you quickly scan and identify various hardware devices connected to your computer, including USB devices, displays, audio devices, network adapters, Bluetooth peripherals, and storage devices.

**💡 Inspiration**: Inspired by the popular macOS tool [whatcable](https://github.com/darrylmorley/whatcable) (USB-C cable inspector), DeviceLens extends detection to all types of hardware peripherals and supports Windows, macOS, and Linux.

**🚀 Differentiation Highlights**:
- ✅ **True Cross-Platform** — One codebase for Windows, macOS, and Linux
- ✅ **6 Device Categories** — USB, Display, Audio, Network, Bluetooth, Storage
- ✅ **Zero Core Dependencies** — Pure Python standard library, no third-party packages needed
- ✅ **Smart Health Assessment** — Automatically evaluates device health and detects potential issues
- ✅ **Multiple Output Formats** — Table, JSON, Tree, CSV, Markdown
- ✅ **Real-time Monitoring** — Watch for device hot-plug events
- ✅ **One-click Export** — Export results to JSON/CSV files

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🔌 **USB Device Scan** | Detect USB device name, manufacturer, VID/PID, speed, device class |
| 🖥️ **Display Detection** | Get monitor resolution, refresh rate, connection type, primary display |
| 🔊 **Audio Devices** | Scan audio input/output devices, sample rate, channel count |
| 🌐 **Network Adapters** | Detect NIC MAC/IP address, speed, MTU, connection status |
| 📡 **Bluetooth Devices** | List Bluetooth devices, pairing status, connection status |
| 💾 **Storage Devices** | Detect HDD/SSD capacity, type, interface, removable status |
| 🩺 **Health Assessment** | Intelligent device status analysis with health scores and issue alerts |
| 👀 **Real-time Monitor** | Watch for device hot-plug events, show added/removed devices live |
| 📊 **Multi-format Output** | Table / JSON / Tree / CSV / Markdown |

### 🚀 Quick Start

**Requirements**: Python 3.8+

**Installation**:

```bash
# Install from PyPI (recommended)
pip install devicelens

# Or install from source
git clone https://github.com/gitstq/DeviceLens.git
cd DeviceLens
pip install -e .
```

**Usage**:

```bash
# Scan all devices
devicelens

# Scan specific category
devicelens usb
devicelens display
devicelens audio
devicelens network
devicelens bluetooth
devicelens storage

# Specify output format
devicelens --format json
devicelens --format tree
devicelens --format csv
devicelens --format markdown

# Include health assessment
devicelens --health

# Watch for device changes
devicelens --watch

# Export results
devicelens --export devices.json
devicelens --export devices.csv

# Verbose mode
devicelens -v

# Version info
devicelens --version
```

### 📖 Detailed Usage Guide

#### Scan USB Devices (Tree View)

```bash
devicelens usb --tree
```

Example output:
```
🔌 usb/
├── USB Keyboard [connected]
│   ├── Manufacturer: Logitech
│   ├── Vendor ID: 046D
│   ├── Speed: 12 Mbps
│   └── Class: Human Interface Device (HID)
└── USB Mouse [connected]
    ├── Manufacturer: Razer
    ├── Vendor ID: 1532
    └── Speed: 480 Mbps
```

#### Network Health Check

```bash
devicelens network --health
```

#### Real-time Device Monitoring

```bash
devicelens --watch --interval 2
```

#### Use as a Python Library

```python
from devicelens.scanner import DeviceScanner
from devicelens.health import HealthChecker

scanner = DeviceScanner(verbose=True)

# Scan all USB devices
usb_devices = scanner.scan("usb")
for dev in usb_devices:
    print(f"{dev['name']} - {dev['manufacturer']}")

# Scan with health assessment
checker = HealthChecker()
devices = scanner.scan("all")
devices = checker.assess(devices)
for dev in devices:
    if dev["health_score"] < 80:
        print(f"⚠️ {dev['name']}: Health={dev['health_score']}, Issues={dev['health_issues']}")
```

### 💡 Design Philosophy & Roadmap

**Design Principles**:
- **Zero Dependency Philosophy** — Core functionality relies entirely on Python standard library and native system commands
- **Progressive Detection** — Each device type has multiple detection methods as fallbacks for maximum compatibility
- **Structured Output** — All device info is normalized to dictionary format for easy programmatic processing

**Tech Stack**:
- Python 3.8+ — Maximum compatibility
- Native system commands — Linux (lsusb/xrandr/pactl/ip), macOS (system_profiler/networksetup/diskutil), Windows (PowerShell/WMI)

**Roadmap**:
- [ ] GPU detection
- [ ] Printer/Scanner detection
- [ ] Device performance benchmarking
- [ ] Web UI interface
- [ ] Remote device scanning (SSH)
- [ ] Device driver version detection

### 📦 Build & Deploy

```bash
# Build wheel package
pip install build
python -m build

# Install the generated package
pip install dist/devicelens-1.0.0-py3-none-any.whl
```

### 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details.

Commit convention: `feat:` / `fix:` / `docs:` / `refactor:` / `test:` / `chore:`

### 📄 License

[MIT License](LICENSE) © 2026 gitstq
