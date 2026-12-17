# OCRMathStudio

> 跨平台桌面 OCR 工具：从图片 / 截图中识别**多语言文本**、**数学公式（输出 LaTeX）**与**表格（导出 Excel / Markdown）**。
> 联网模式使用 **DeepSeek** 大模型，离线模式使用本地 Tesseract，两种模式开箱即用。

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/GUI-PySide6-green.svg)](https://doc.qt.io/qtforpython/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## ✨ 功能特性

- 🖼️ **图片导入**：PNG / JPG / BMP / WebP / TIFF，带缩放预览与尺寸信息。
- 📋 **剪贴板粘贴**：`Ctrl+V` 直接识别系统截图，无需先保存文件。
- 🌐 **联网识别（DeepSeek）**：文字 + 数学公式 + 表格一次识别，公式自动转 LaTeX。填入 API Key 即用。
- 🔄 **模型可切换**：设置中下拉选择模型，按任务选用不同型号。
- 🏠 **离线识别**：本地 Tesseract（引擎 + 中英文语言包内置），无需联网，无需额外安装。
- 📊 **表格导出**：识别结果导出为 `.xlsx` / `.md`，一键复制 Markdown 表格。
- 📑 **结果分栏**：文字、LaTeX 公式、表格三个标签页，分别复制 / 保存。
- 🛡️ **网络加固**：强制 IPv4、代理失败自动回退直连、错误分类给出可执行诊断。
- 💾 **配置持久化**：自动保存到用户配置目录，主题 / 字号 / 圆润度即时生效。

> 截图（可在此处放应用界面图，例如 `docs/screenshot.png`）。

---

## 🚀 快速开始

### 1. 源码运行

需要 **Python 3.9+**（推荐 3.10+）。

```bash
git clone <你的仓库地址>
cd OCRMathStudio
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### 2. 配置 API Key

启动后点右上角 **⚙ 设置**：

1. 接口保持默认 `DeepSeek 大模型`（接口地址已自动填入）。
2. 粘贴你的 DeepSeek API Key（`sk-` 开头）。获取地址：<https://platform.deepseek.com/api_keys>
3. 选择模型（见下表），点「保存设置」。

也可以直接编辑配置文件：

- Linux：`~/.config/OCRMathStudio/config.json`
- Windows：`%APPDATA%\OCRMathStudio\config.json`

配置字段说明见 [`config.example.json`](config.example.json)。

### 3. 开始识别

导入图片或 `Ctrl+V` 粘贴截图 → 选择「联网模式」或「离线模式」 → 开始识别。

---

## 🧠 模型选择

联网模式通过 DeepSeek 的 chat/completions 接口传图（base64 `image_url`），官方当前可用型号：

| 型号 | 图片识别 | 用途 |
|------|:---:|------|
| `deepseek-flash` | ✅ | **默认推荐**，文字 / 公式 / 表格 OCR |
| `deepseek-v4-pro` | ❌ | 纯文本模型；误选用于识别图片时程序会提示改用 flash |

> 型号以官方 API 实际支持为准。设置中的「模型」下拉可编辑，官方新增型号可直接输入。

若模型返回空内容（常见于纯文本模型读图），程序会给出明确提示而非静默失败。

---

## 🏠 离线模式

- **打包版**：内置可移植 Tesseract 引擎与 `chi_sim` / `eng` / `osd` 语言包，无需系统安装。
- **源码运行**：需自行安装 Tesseract：
  ```bash
  # ArchLinux
  sudo pacman -S tesseract tesseract-data-eng tesseract-data-chi_sim
  # Ubuntu/Debian
  sudo apt install tesseract-ocr tesseract-ocr-chi-sim
  ```
  Windows 请安装 [UB Mannheim 版 Tesseract](https://github.com/UB-Mannheim/tesseract/wiki) 并加入 PATH。
- **公式识别**：内置轻量 LaTeX 转换引擎（纯标准库）；如需更高精度可自行 `pip install torch pix2tex`（体积较大，未随包分发）。
- **表格识别**：基于文字坐标聚类重建二维表格，规则表格效果最佳。

---

## 📦 打包为独立程序

脚本会自动准备内置 Tesseract 运行时（下载语言包）并用 PyInstaller 打包。

```bash
# Linux → AppImage（在 Linux 上执行）
bash packaging/build_appimage.sh

# Windows → exe（在 Windows CMD 中执行）
packaging\build_windows.bat
```

产物：

```
dist/OCRMathStudio-x86_64.AppImage     # Linux
dist/OCRMathStudio.exe                 # Windows
```

> PyInstaller 不支持交叉编译：AppImage 必须在 Linux 打包，exe 必须在 Windows 打包。

**验证打包结果**（打印内置依赖并执行一次真实 OCR，正常输出 `SELFTEST_OK`）：

```bash
dist/OCRMathStudio/OCRMathStudio --selftest
dist/OCRMathStudio/OCRMathStudio --selftest /path/to/test.png
```

---

## 🗂️ 项目结构

```
OCRMathStudio/
├── main.py                       # 程序入口（含 --selftest 自检）
├── requirements.txt              # Python 依赖
├── config.example.json           # 配置文件示例
├── OCRMathStudio.spec            # PyInstaller 打包配置
├── assets/                       # 图标（PNG / ICO）
├── app/
│   ├── config.py                 # 配置读写（跨平台用户目录，容错）
│   ├── runtime_paths.py          # 定位包内依赖 / 回退系统安装
│   ├── provider_presets.py       # DeepSeek 预设与可选模型
│   ├── table_utils.py            # 表格解析 / 坐标聚类 / Excel、Markdown 导出
│   ├── formula_fallback.py       # 内置轻量 LaTeX 转换引擎
│   ├── workers.py                # QThread 后台识别线程
│   ├── recognizers/
│   │   ├── base.py               # 数据模型 / 异常 / 抽象基类
│   │   ├── online.py             # DeepSeek 联网识别（含网络加固）
│   │   ├── offline.py            # 本地 Tesseract + 公式 + 表格重建
│   │   └── factory.py            # 识别器工厂
│   └── ui/
│       ├── main_window.py        # 主窗口：导入 / 粘贴 / 进度 / 结果
│       ├── settings_dialog.py    # 设置（密钥 / 接口地址 / 模型）
│       ├── style.py              # 配色与样式表
│       ├── icons.py              # 内置图标
│       └── filedialog.py         # 文件对话框封装
├── packaging/
│   ├── build_appimage.sh         # Linux 打包脚本
│   ├── build_windows.bat         # Windows 打包脚本
│   ├── prepare_runtime.py        # 准备内置 Tesseract（自动下载语言包）
│   ├── setup_build_env.py        # 打包环境探测
│   ├── slim_bundle.py            # 精简打包产物
│   ├── make_icon.py / make_ico.py# 生成图标
│   └── selftest_sample.png       # 自检用测试图
└── tests/
    └── test_core.py              # 核心逻辑单元测试
```

---

## 🧪 测试

```bash
pip install pytest
pytest -q
```

测试覆盖配置合并 / 容错、模型输出解析、provider 校验、识别器工厂、模型下拉与接口地址自动填入，不依赖真实 API 或本地 OCR 引擎。

---

## ❓ 常见问题

- **识别报 `ConnectionError`**：检查网络；若在代理环境，程序会自动回退直连，必要时关闭代理软件或换用手机热点。
- **识别返回「模型未返回可识别内容」**：多半是选了不支持图片的 `deepseek-v4-pro`，请在设置中改用 `deepseek-flash`。
- **API 鉴权失败（HTTP 401）**：检查 API Key 是否正确、账户是否有可用额度。
- **离线模式提示缺 Tesseract**：源码运行需自行安装系统 Tesseract（打包版已内置，无需安装）。

---

## 📄 许可

本项目使用 [MIT License](LICENSE)。

第三方依赖：PySide6（LGPLv3）、Pillow（HPND）、requests（Apache-2.0）、pytesseract（Apache-2.0）、openpyxl（MIT）、可选 pix2tex（MIT）。使用时请遵守各依赖与所用 OCR API 服务的许可条款。
