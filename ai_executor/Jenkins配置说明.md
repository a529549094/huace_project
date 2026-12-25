# Jenkins 接口自动化配置说明

> 本文记录学生成绩管理系统接口自动化（pytest + MySQL + Allure + Lark 通知）在 Jenkins 上的完整配置步骤。
> 每一步都附有说明和注释，可按顺序复现。

---

## 一、前置环境

Jenkins 与测试代码运行在同一台机器上，需要以下依赖已就绪。

```bash
# 1. 确认 Jenkins 已启动（本机默认端口 8080）
curl -I http://127.0.0.1:8080

# 2. 确认 Python 可用（框架使用 3.9+）
python3 --version

# 3. 确认 Allure 命令行已安装（用于生成 HTML 报告）
allure --version
# 若未安装：brew install allure

# 4. 确认 Git 可用（Jenkins 拉取代码依赖）
git --version
```

| 依赖 | 用途 | 缺失后果 |
|---|---|---|
| Jenkins 2.5xx | 调度构建 | 无法创建任务 |
| Python 3.9+ | 运行 pytest | 构建时报 `python3: command not found` |
| Allure CLI | 生成 HTML 报告 | Allure 插件报 `allure not found` |
| Git | 拉取仓库代码 | 源码管理步骤失败 |

---

## 二、安装 Jenkins 插件

进入 **系统管理 → 插件管理 → 可安装的插件**，搜索并勾选后点「安装」。

| 插件名称 | 插件 ID | 版本 | 作用 |
|---|---|---|---|
| Allure Jenkins Plugin | `allure-jenkins-plugin` | 已内置 | 解析 `allure-results` 并生成报告页 |
| Qy Wechat Notification | `qy-wechat-notification` | 1.1.3 | 企业微信群机器人通知 |
| HTTP Request | `http_request` | 1.709 | 通用 webhook 调用（飞书/Lark 备用方案） |

> **注释**
> - `qy-wechat-notification` 会自动带上依赖 `jakarta-mail-api`，`http_request` 会带上 `apache-httpcomponents-client-5-api`，无需手动勾选。
> - 安装完成后必须重启 Jenkins 才会生效（更新中心页面底部有「安装完成后重启 Jenkins」按钮）。
> - Jenkins 更新中心共 2032 个可用插件，**没有飞书/Lark 专用插件**，飞书通知走自定义机器人 webhook（见第六节）。
> - 验证是否生效：插件管理 → 已经安装的插件，状态应为「已启用、无更新」。

---

## 三、创建构建任务

**新建任务 → 输入名称 `api_test002` → 选择「构建一个自由风格的软件项目」→ 确定**。

### 3.1 常规

- 描述：`学生成绩管理系统接口自动化测试：pytest + MySQL + Allure`
- 当前**未启用**「丢弃旧的构建」，构建记录会一直累积

> **注释**
> 建议后续补上「丢弃旧的构建」，例如保留最近 10 次或 7 天，避免 Allure 报告把磁盘占满。
> 当前实现方式是构建时不保留旧记录，所以每次都要手动清理。

### 3.2 源码管理

```text
类型：Git
仓库 URL：https://github.com/a529549094/huace_project.git
分支：*/main
```

> **注释**
> - 仓库为公开仓库，凭据选择「- 无 -」即可；私有仓库需先添加 Username/Password 或 GitHub Token 凭据。
> - 分支写成 `*/main` 表示跟踪远程 `main`，不要写成 `main`，否则可能匹配不到远程分支。

### 3.3 构建触发器

当前为**手动构建**（不勾选任何触发器）。

> **注释**
> 如需自动化，两种常见方式：
> - 「轮询 SCM」填 `H/5 * * * *`：每 5 分钟检查一次代码变更
> - 「GitHub hook trigger」：由 GitHub Webhook 主动通知（本机需有公网或内网穿透地址）

### 3.4 构建环境

当前**未配置**任何构建环境包装器（`buildWrappers` 为空）。

> **注释**
> 可选建议：勾选 **Delete workspace before build starts**，构建前清空工作区。
> - 好处：避免上一轮残留的 `allure-results`、`.venv` 干扰本次结果统计
> - 代价：每次都要重建虚拟环境，构建耗时增加
> 现阶段依赖 `--clean-alluredir` 清空结果目录，已能保证统计只含本次数据，因此未开启。

### 3.5 构建步骤（执行 shell）

```bash
# 1) 创建虚拟环境，隔离依赖，避免污染系统 Python
python3 -m venv .venv

# 2) 激活虚拟环境（后续 python / pip 都指向 .venv 内的解释器）
. .venv/bin/activate

# 3) 安装测试框架依赖（pytest、requests、pymysql、allure-pytest 等）
python -m pip install -r requirements.txt

# 4) 执行 tests 目录用例，并输出 Allure 原始结果
#    --alluredir：结果目录，必须与第 3.6 节配置一致
#    --clean-alluredir：先清空结果目录，保证统计只包含本次数据
python -m pytest tests --alluredir=allure-results --clean-alluredir
```

> **注释**
> - **只指定 `tests` 目录**：项目里还有 `ai_executor/` 独立执行器，它有自己的 `config` 模块，与主框架的 `config` 包同名，混跑会触发
>   `ImportError: cannot import name 'BASE_URL' from 'config'`。因此构建命令必须显式写 `tests`，不要写 `pytest .`。
> - 不要执行 `run_test.py`：它最后一步是 `allure open`，会常驻占用进程，导致 Jenkins 构建卡住不结束。
> - 测试结果与构建结果一致：有用例失败时 pytest 返回非 0，构建会被标记为失败，这是预期行为。

### 3.6 构建后操作

添加 **Allure Report**：

```text
Results path：allure-results
```

> **注释**
> - 路径必须与构建步骤里 `--alluredir` 相同，否则报告页为空。
> - 报告地址为 `http://127.0.0.1:8080/job/api_test002/<构建号>/allure`。
> - Allure 插件会先执行 `allure generate` 再归档，无需在 shell 里手动生成。

---

## 四、数据库与接口环境

测试框架会直连 MySQL 造数和校验，Jenkins 侧需要提供连接参数。

框架读取逻辑在 `config/settings.py`，全部通过环境变量注入，默认值仅适用于本机：

```text
TEST_DB_HOST=127.0.0.1        # Jenkins 与 MySQL 同机时可用 127.0.0.1
TEST_DB_PORT=3306
TEST_DB_USER=root             # 建议改为专用测试账号，只授予必要权限
TEST_DB_PASSWORD=******       # 通过 Jenkins 凭据注入，不要写进仓库
TEST_DB_NAME=student_management
```

> **注释**
> - 依赖数据库的用例：注册（查询/清理 `users`）、学生创建（落库校验）、学生列表（工厂造数）。
> - 纯接口用例可不连库单独跑：`python3 -m pytest tests/test_login.py tests/test_student_template.py`。
> - 如果 Jenkins 跑在 Docker 容器里，`127.0.0.1` 指向容器自身，需改为宿主机地址或服务名。
> - 数据库账号建议单独创建，只给 `SELECT / INSERT / DELETE`，避免自动化误删生产数据。

---

## 五、验证构建

点「立即构建」，检查控制台输出：

```text
44 passed, 1 xfailed          # 用例结果
Finished: SUCCESS             # 构建结论
```

| 检查项 | 期望 |
|---|---|
| 控制台 | 出现 `44 passed, 1 xfailed` |
| 构建状态 | `SUCCESS` |
| Allure 报告 | 能打开并显示 45 条用例 |
| 工作区 | 生成 `allure-results`、`allure-report` 目录 |

---

## 六、Lark（飞书）群通知

### 6.1 获取群机器人 webhook

Lark 群 → 群设置 → 群机器人 → 添加机器人 → **自定义机器人** → 复制 Webhook 地址：

```text
https://open.larksuite.com/open-apis/bot/v2/hook/xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

> **注释**
> - 国际版为 `open.larksuite.com`，国内飞书为 `open.feishu.cn`。
> - 若在机器人安全设置里勾选了「签名校验」或「关键词」，推送会报错，建议先用默认不校验。
> - webhook 等同于密码，谁拿到都能往群里发消息，不要提交进 Git。

### 6.2 保存 webhook（不写入仓库）

```bash
# 写入 Jenkins 主目录下的受限文件
printf '%s' 'https://open.larksuite.com/open-apis/bot/v2/hook/xxx' > /Users/a/.jenkins/feishu_webhook

# 仅当前用户可读写，避免其他用户读取
chmod 600 /Users/a/.jenkins/feishu_webhook
```

> **注释**
> 曾尝试用 Jenkins 凭据（Secret text）保存，但凭据弹窗在自动化环境下无法稳定填报，故改为受限文件方案。
> 文件路径在 `notify_feishu.py` 的 `WEBHOOK_FILE` 常量中定义，迁移机器时需同步修改。

### 6.3 推送逻辑

推送由 `notify_feishu.py` + `conftest.py` 的 pytest 钩子完成，**不需要在 Jenkins 任务里增加任何步骤**。

```python
# conftest.py：pytest 收尾时触发，仅 CI 环境推送
def pytest_terminal_summary(terminalreporter, exitstatus, config):
    if not os.getenv("BUILD_NUMBER"):   # 本地运行没有该变量，不推送
        return
    notify(int(exitstatus))             # 汇总 allure-results 并发送卡片
```

`notify_feishu.py` 的关键点：

| 配置项 | 说明 |
|---|---|
| `resolve_webhook()` | 优先环境变量 `FEISHU_WEBHOOK`，其次读受限文件 |
| `collect()` | 统计 `allure-results/*-result.json` 中的 passed/failed/broken/skipped |
| `build_payload()` | 构造卡片：`header.template` 成功为 `green`、失败为 `red` |
| `resolve_build_url()` | 优先 `BUILD_URL`，缺失时回退拼接，最后使用 `DEFAULT_JENKINS_URL` |

### 6.4 通知效果

```text
【api_test002 #5】构建成功            ← 卡片标题，颜色随结果变化

通过率：97.8%（44/45）
失败：0　异常：0　跳过：1
─────────────────────────
构建页 ｜ Allure 报告                 ← 均为可点击链接
```

> **注释**
> - 消息类型是 `msg_type: interactive`（消息卡片），不是 `text`/`post`；卡片的颜色、排版全部由代码里的 JSON 决定，Lark 后台没有样式配置项。
> - 想改颜色改 `"template": "green" if exit_code == 0 else "red"`。
> - 想加字段（耗时、失败用例名）改 `elements` 列表。
> - 群里的机器人只会显示消息，「群设置」里能改的只有机器人名称和头像。

---

## 七、常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| `ImportError: cannot import name 'BASE_URL' from 'config'` | 构建命令写了 `pytest .`，把 `ai_executor/` 也收进来了 | 构建命令固定写 `pytest tests` |
| 构建一直不结束 | 执行了 `run_test.py`，最后的 `allure open` 常驻 | Jenkins 里只跑 pytest，不跑 `run_test.py` |
| Allure 报告页空白 | Results path 与 `--alluredir` 不一致 | 两处都改为 `allure-results` |
| 数据库连接失败 | Jenkins Agent 访问不到 MySQL，或账号无权限 | 检查 `TEST_DB_*` 变量与网络连通性 |
| Lark 消息收不到 | webhook 错误、开了签名/关键词校验、机器人被移出群 | 先本地 `python3 notify_feishu.py` 验证 |
| 通知里链接打不开 | 链接是 `127.0.0.1`，手机访问不到本机 | 把 Jenkins URL 改为局域网 IP，或调整 `DEFAULT_JENKINS_URL` |
| `git push` 报 `HTTP2 framing layer` | GitHub 连接层偶发错误 | 重试，或 `git config --global http.version HTTP/1.1` |

---

## 八、配置清单速查

| 位置 | 配置项 | 值 |
|---|---|---|
| 源码管理 | 仓库 | `https://github.com/a529549094/huace_project.git` |
| 源码管理 | 分支 | `*/main` |
| 构建环境 | 清空工作区 | 未配置（可选） |
| 构建步骤 | 命令 | `python3 -m venv .venv` → `. .venv/bin/activate` → `python -m pip install -r requirements.txt` → `python -m pytest tests --alluredir=allure-results --clean-alluredir` |
| 构建后操作 | Allure Results path | `allure-results` |
| 触发器 | 触发方式 | 手动（未配置自动触发） |
| 通知 | webhook 文件 | `/Users/a/.jenkins/feishu_webhook`（权限 600） |
| 通知 | 触发条件 | 存在 `BUILD_NUMBER` 环境变量（即 Jenkins 构建） |
