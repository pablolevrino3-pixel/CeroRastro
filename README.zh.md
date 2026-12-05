# CeroRastro

[English](README.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · **中文** · [日本語](README.ja.md)

![GPL-3.0](https://img.shields.io/badge/GPL--3.0-00c2a8)
![Windows 10 | 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)
[![Tests](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml/badge.svg)](https://github.com/pablolevrino3-pixel/CeroRastro/actions/workflows/tests.yml)
[![Download](https://img.shields.io/badge/Download-CeroRastro%20Setup-00c2a8?style=for-the-badge)](https://github.com/pablolevrino3-pixel/CeroRastro/releases/latest)

**卸载，不留痕迹。**

![CeroRastro](assets/screenshot-zh.png)

CeroRastro 是一款 Windows 深度卸载工具。程序的官方卸载程序往往会留下东西：
文件夹、注册表项、服务、计划任务、防火墙规则和快捷方式。CeroRastro 会运行该
卸载程序，找出它留下的内容，并在删除任何东西之前向你显示完整列表。你确认的
内容会被永久删除。

没有隔离区。没有备份。没有恢复。没有后台进程。

## 理念

真正删除，但绝不盲目。

每次删除前，你都能清楚看到将要消失的内容，并可用复选框保留想留下的项目。
最终确认只需选择是或否。没有你未要求的“优化项目”，也没有静默清理。

## 功能

### 程序

- 列出 Windows 中注册的所有桌面程序：64 位、32 位和当前用户。
- 列表每隔几秒自动刷新，无需重启应用。
- 按名称或发布者搜索。
- 彻底卸载：
  1. 运行官方卸载程序。
  2. 查找残留的文件夹、注册表项、服务、任务、防火墙规则和快捷方式。
  3. 显示带复选框的预览。
  4. 请求简单确认。
  5. 永久删除所选内容。
- 包含 **程序的残留…**，用于清理已卸载程序留下的内容，因此它不会再出现在
  列表中。
- 清理用户和系统 PATH 中的无效项：如果某项指向已不存在的文件夹，只删除该
  段，其余部分保持不变。

### 清理

14 个类别，全部可选，删除前显示各自占用的空间：

- 用户和 Windows 临时文件。
- 浏览器缓存（不含密码、历史记录或书签）。
- Discord、Slack、Teams 和 Spotify 缓存（不含消息或账号）。
- DirectX、NVIDIA 和 AMD 着色器缓存。
- 资源管理器缩略图和图标。
- Internet 缓存。
- 崩溃转储和错误报告。
- 传递优化和 Windows Update 缓存。
- Windows 日志（CBS 和 DISM）。
- 回收站。
- DNS 缓存。

绝不触碰文档、下载或用户配置文件。

### 安全

- 关键路径和注册表项黑名单，每次删除前都会检查。
- 仅在允许的根目录内删除。在包含多个版本的厂商文件夹中，只扫描并删除匹配的
  版本，其余保留。
- `Documents` 内唯一的例外是 `Sports Interactive\Football Manager *`，它始终
  会出现在预览中。
- 从 PATH 中只删除指向缺失文件夹的确切段。
- 被锁定的文件会安排在下次重启时删除。
- 操作记录在 `%LOCALAPPDATA%\CeroRastro\logs\app.log`，不保留已删除内容的
  副本。

### 隐私

- 没有遥测、账号或云。一切都在你的电脑上进行。
- 关闭时不会留下服务、任务或进程。
- 不保留任何已删除内容的副本。

## 不做什么

- 不会盲目清理注册表：只删除已识别的残留项。
- 不卸载 Microsoft Store 应用（v1）。
- 不在后台留下任何运行内容。
- 没有隔离区、备份或恢复。删除就是删除。

## 语言

西班牙语、英语、葡萄牙语（巴西）、法语、德语、意大利语、俄语、简体中文和
日语。安装程序会询问语言，应用之后可在侧边栏中更改。

## 要求

- Windows 10 或 11。
- 从 `Program Files` 和 `HKLM` 卸载需要管理员权限。

## 安装

- **安装程序：** 从 Releases 页面下载 `CeroRastro-Setup-x.y.z.exe`。
- **便携版：** `CeroRastro.exe`，无需安装。
- 安装程序尚未签名，SmartScreen 可能会提示。如果想验证下载，请核对每个版本
  发布的 SHA-256。

## 构建

### 使用 PyInstaller 构建便携版

```powershell
py -3.13 -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File build.ps1
```

输出：`dist\CeroRastro.exe`，单个文件，带 UAC，无控制台。

### 使用 Nuitka 构建原生版

Nuitka 将代码编译为 C 并链接为原生二进制文件。首次构建会下载 MinGW64，耗时
较长。

```powershell
py -3.11 -m pip install PySide6 nuitka zstandard ordered-set
powershell -ExecutionPolicy Bypass -File build_nuitka.ps1
```

输出：`dist_nuitka\main.dist\CeroRastro.exe`。

> Nuitka 4.x 不支持在 Python 3.13 或更高版本中使用 `--mingw64`。因此此构建
> 使用 64 位 Python 3.11。

### 安装程序

安装 Inno Setup 6 并运行：

```powershell
ISCC.exe installer\CeroRastro.iss
```

输出：`dist_installer\CeroRastro-Setup-1.0.0.exe`。

安装程序包含应用、卸载程序、可选的桌面快捷方式、开始菜单项和所选语言。如果
存在 `dist_nuitka\main.dist`，则打包原生版本；否则打包 PyInstaller 生成的
`.exe`。卸载时也会删除应用的设置和日志。

## 测试

```powershell
py -3.13 -m pytest
```

100 多项自动化测试覆盖程序检测、残留、删除、清理、安全、对话框和 9 种语言。

## 如果删除没有反应

1. 打开新的 `.exe` 之前，关闭所有旧的 CeroRastro 实例。
2. 检查预览，取消勾选想保留的内容。
3. 点击 **永久删除** 确认。
4. 如果程序已不在列表中，使用 **程序的残留…** 并输入其名称。
5. 在 **清理** 选项卡中勾选类别，点击 **清理所选**，然后确认 **是，清理**。
6. 查看 `%LOCALAPPDATA%\CeroRastro\logs\app.log`，确认操作是否执行。

## 结构

```text
core/       逻辑：注册表、残留、删除、清理、安全和语言
ui/         PySide6 界面
tests/      pytest 测试
tools/      图标生成
installer/  Inno Setup 脚本和翻译
```

## 贡献

如果 CeroRastro 没有检测到某个程序的残留，请提交 issue，写明程序名称以及留下
的路径或注册表项。如果可以，请添加测试。欢迎用西班牙语或英语提出建议和 pull
request。

## 点个 Star

如果 CeroRastro 帮你省去了手动清理残留的麻烦，欢迎在 GitHub 上点个 Star，让更多人发现它。谢谢。

## 许可证

GPL-3.0。你可以使用、研究、修改和再分发 CeroRastro，前提是修改后的版本保持
自由且代码可用。完整文本见 [LICENSE](LICENSE)。

## 作者

Pablo Levr · Instagram: [@pablo.levr](https://instagram.com/pablo.levr)
