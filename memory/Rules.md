# Rules — 编程与应用创建规则

> 本文件记录师父定下的固定规则。所有编码、应用生成任务必须先对照本文件执行。
> 位置：`D:\DiskD\GitHub\qai-appbuilder\memory\Rules.md`

## WebUI 应用创建规则

1. **Start.bat**：每个生成的 WebUI 应用必须在项目根目录包含一个 `Start.bat`，
   双击即可启动应用（自动定位 venv、设置环境变量、启动 uvicorn）。
2. **端口分配**：WebUI 应用的端口号从 **2026** 开始，之后每创建一个新的应用，
   端口号 **+2**（2026、2028、2030、2032 …）。
3. `app.yaml` 中的 `port` 与 `Start.bat` 中的 `PORT` 必须保持一致。
4. 新建应用时，必须在下方"端口分配表"中登记，避免端口冲突。
5. **工作区快捷启动器**：每建一个新应用，除了应用目录里的原版 `Start.bat`，
   还要在用户工作区 `C:\WoS_AI` 放一个名为 **`Start_<app_id>.bat`** 的快捷启动器
   （内容为一行 `call` 转发到应用目录的原版 `Start.bat`），方便师父在工作区直接双击。

### 端口分配表

| 应用 (app_id) | 端口 | 创建日期 |
|---|---|---|
| face-sr-zoom | 2026 | 2026-08-02 |

> 历史应用（规则建立之前创建，端口由 host 管理，未改动）：
> melotts-tts = 8977，zipformer-zh-asr = 8978。

## 启动脚本生成规则（按操作系统区分）

> 生成任何启动脚本（Start.bat / start.sh 等）前，**必须先判断当前操作系统**，
> 再按对应系统的方法生成。不同系统的行尾符、编码、权限要求完全不同，混用必出错。

### 第 0 步：判断操作系统

- 优先看系统提示里的 `Platform` 字段（如 `Platform: Windows`）。
- 或用 sh 执行 `uname -s` 确认：
  - 输出 `Darwin` → **macOS**
  - 输出含 `MINGW` / `MSYS` / `CYGWIN` / `Windows` → **Windows**

### Windows（生成 `Start.bat`）

1. **行尾符必须 CRLF**：`write` 工具生成的 `.bat` 默认是 LF，`cmd.exe` 解析 LF 批处理
   会把每行截成碎片当命令执行（报错形如 `'tlocal'`、`'exist'`、`'/d'`、`'EM'` 不是内部或外部命令）。
   生成后必须执行：`sed -i 's/\r$//; s/$/\r/' file.bat`
2. **校验**：`file file.bat` 输出必须含 `with CRLF line terminators`。
3. **内容必须纯 ASCII**：不得含 `—`（破折号）等 Unicode 字符，中文系统代码页下是隐患。
   校验：`LC_ALL=C grep -n '[^ -~]' file.bat`，结果应为空。
4. **不要用 sh 的 printf/heredoc 写 Windows 路径**：printf 会把路径里的 `\t`/`\a`/`\f`
   当转义符吃掉，heredoc 在该执行环境可能被截断。稳妥做法：用 `write` 工具写内容，再用 `sed` 转 CRLF。

### macOS（生成 `start.sh`）

1. **行尾符为 LF**（Unix 标准）：`write` 工具默认 LF 即可，**无需转换**。
2. **必须授予执行权限**：`chmod +x start.sh`，否则双击/终端无法运行。
3. **首行 shebang**：`#!/bin/bash` 或 `#!/bin/sh`。
4. **校验**：`file start.sh` 应显示 `shell script` / `ASCII text`；`ls -l start.sh` 应含 `x` 权限位。

### 通用要求

- 无论哪个系统，启动脚本都要：自动定位 venv/运行环境 → 设置环境变量 → 依赖自检 → 启动服务。
- 脚本内容保持纯 ASCII + 英文注释，避免任何编码隐患。
- **不得使用绝对路径或硬编码地址**：脚本中禁止写死 `C:\`、`D:\`、固定 IP、固定用户名等环境相关路径。统一使用相对路径、`%~dp0`（Windows）/`$(dirname "$0")`（Unix）、环境变量或运行时推导，确保仓库迁移/其他机器/其他用户也能直接运行。
