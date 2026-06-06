# 网络设备管理平台接口自动化测试框架

## 1. 项目简介

本项目是一个适合测试开发实习生简历展示的 Python 接口自动化测试项目。

项目使用 Flask 模拟“网络设备管理平台”后端接口，不依赖真实网络设备；使用 Pytest + Requests + YAML 搭建接口自动化测试框架，并加入 Token 鉴权、数据库校验、日志记录和 Allure 测试报告。

默认使用 SQLite 快速演示，方便本地一键运行；同时提供 PostgreSQL 初始化 SQL，便于在简历和面试中说明正式数据库校验方案。

## 2. 技术栈

- Python：项目主语言
- Flask：模拟被测后端接口
- Pytest：组织和执行自动化测试用例
- Requests：发送 HTTP 接口请求
- YAML：管理环境配置和测试数据
- PostgreSQL：正式数据库校验方案
- SQLite：本地快速演示降级方案
- Allure：生成可视化测试报告
- logging：记录接口请求、响应、异常和数据库操作日志

## 3. 项目目录结构

```text
network-device-api-test/
├── README.md
├── requirements.txt
├── app.py
├── run.py
├── pytest.ini
├── config/
│   ├── env.yaml
│   └── db.yaml
├── data/
│   ├── login.yaml
│   ├── user.yaml
│   ├── device.yaml
│   └── permission.yaml
├── common/
│   ├── request_util.py
│   ├── yaml_util.py
│   ├── db_util.py
│   ├── assert_util.py
│   ├── token_util.py
│   └── log_util.py
├── testcases/
│   ├── conftest.py
│   ├── test_01_login.py
│   ├── test_02_user.py
│   ├── test_03_permission.py
│   └── test_04_device.py
├── sql/
│   ├── init_postgresql.sql
│   └── init_sqlite.sql
├── docs/
│   └── learn.md
├── logs/
└── reports/
```

## 4. 环境安装步骤

建议使用 Python 3.10 或更高版本。

```bash
cd network-device-api-test
python -m venv .venv
```

Windows PowerShell：

```bash
.venv\Scripts\activate
pip install -r requirements.txt
```

macOS / Linux：

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

PostgreSQL 驱动是可选依赖。默认 SQLite 演示不需要安装；如果要连接 PostgreSQL，再单独执行：

```bash
pip install psycopg2-binary==2.9.9
```

## 5. PostgreSQL 初始化方法

如果你本地安装了 PostgreSQL，可以按下面方式初始化正式数据库。

1. 创建数据库：

```sql
CREATE DATABASE network_device_test;
```

2. 执行初始化脚本：

```bash
psql -U postgres -d network_device_test -f sql/init_postgresql.sql
```

3. 修改 `config/db.yaml`：

```yaml
default: postgresql
```

并确认 host、port、database、user、password 正确。

注意：本项目接口中的 SQL 默认按 SQLite 快速演示编写。如果切到 PostgreSQL，实际项目中应把 SQL 占位符从 `?` 调整为 `%s`，或进一步封装数据库方言。本项目为了降低学习难度，默认推荐 SQLite 运行演示。

## 6. SQLite 快速演示方法

默认配置已经是 SQLite：

```yaml
default: sqlite
```

直接启动 `app.py` 时会自动执行 `sql/init_sqlite.sql`，生成 `network_device.db` 并初始化用户、权限、设备和日志数据。

默认登录账号：

```text
用户名：admin
密码：admin123
```

## 7. Flask 服务启动方式

```bash
python app.py
```

服务地址：

```text
http://127.0.0.1:5000
```

模拟接口：

- `POST /api/login`
- `GET /api/users`
- `POST /api/users`
- `PUT /api/users/<id>`
- `DELETE /api/users/<id>`
- `GET /api/permissions/<user_id>`
- `GET /api/devices`
- `GET /api/devices/<id>/status`
- `GET /api/logs`

除登录接口外，其他接口都需要请求头：

```text
Authorization: Bearer token-admin
```

## 8. Pytest 执行方式

先启动 Flask 服务：

```bash
python app.py
```

再打开一个终端执行：

```bash
pytest
```

也可以使用一键运行：

```bash
python run.py
```

`run.py` 会自动启动 Flask、等待服务可用、执行测试、关闭服务。

## 9. Allure 报告生成方式

生成 Allure 原始结果：

```bash
pytest --alluredir=reports/allure-results
```

启动 Allure 可视化报告：

```bash
allure serve reports/allure-results
```

如果提示 `allure` 命令不存在，需要先安装 Allure 命令行工具。Windows 可以使用 Scoop：

```bash
scoop install allure
```

## 10. 每个模块的作用

- `app.py`：Flask 模拟后端服务，提供登录、用户、权限、设备和日志接口。
- `common/request_util.py`：封装 Requests，统一处理 GET、POST、PUT、DELETE 请求和日志。
- `common/yaml_util.py`：封装 YAML 读取，管理环境配置和测试数据。
- `common/db_util.py`：封装数据库连接、查询、执行和 SQLite 初始化。
- `common/assert_util.py`：封装 HTTP 状态码、业务 code、字段和数据库结果断言。
- `common/token_util.py`：封装 token 获取、保存、读取和清除。
- `common/log_util.py`：封装 logging，日志输出到 `logs/test.log`。
- `testcases/conftest.py`：Pytest fixture，统一提供环境配置、请求对象和登录 token。
- `testcases/test_01_login.py`：登录接口自动化测试。
- `testcases/test_02_user.py`：用户管理接口自动化测试和数据库校验。
- `testcases/test_03_permission.py`：权限管理接口自动化测试。
- `testcases/test_04_device.py`：设备管理和操作日志接口自动化测试。
- `data/*.yaml`：测试数据，与测试代码解耦。
- `config/*.yaml`：环境和数据库配置。
- `sql/*.sql`：数据库初始化脚本。
- `run.py`：一键执行测试入口。

## 11. 项目对应的简历描述

项目名称：网络设备管理平台接口自动化测试框架

项目描述：

基于 Python + Pytest + Requests 搭建接口自动化测试框架，使用 Flask 模拟网络设备管理平台后端接口，覆盖登录、用户管理、权限管理、设备管理和操作日志等业务场景。通过 YAML 管理环境配置和测试数据，实现测试数据与测试代码解耦；封装统一请求、Token 管理、断言、日志和数据库校验模块，支持接口返回结果与数据库数据一致性验证；集成 Allure 生成可视化测试报告，提高接口回归测试效率，降低重复人工测试成本。

## 12. 面试时如何讲这个项目

可以按下面顺序讲：

1. 我先用 Flask 模拟了一个网络设备管理平台，包括登录、用户管理、权限、设备和日志接口。
2. 测试框架部分使用 Pytest 组织用例，用 fixture 做登录前置，用 parametrize 做多组数据驱动。
3. 接口请求统一走 Requests 封装层，方便记录请求地址、参数、响应和异常。
4. 测试数据和环境配置放在 YAML 中，后续新增用例只需要改 YAML 或少量测试代码。
5. 登录后自动获取 token，并统一放到请求头里，覆盖了 token 正常、缺失和错误场景。
6. 用户新增和删除后会查询数据库，校验接口结果和数据库数据是否一致。
7. 最后用 Allure 生成测试报告，方便查看用例通过率、失败原因和测试步骤。

一句话总结：

这个项目重点不是复杂业务，而是完整展示接口自动化测试框架的基本能力，包括请求封装、数据驱动、前置处理、鉴权、数据库校验、日志和报告。

## 13. 完整运行顺序

推荐演示方式：

```bash
cd network-device-api-test
pip install -r requirements.txt
python run.py
```

手动方式：

```bash
python app.py
pytest --alluredir=reports/allure-results
allure serve reports/allure-results
```

## 14. 常见报错解决方法

1. `ModuleNotFoundError: No module named 'flask'`

说明依赖未安装，执行：

```bash
pip install -r requirements.txt
```

2. `Connection refused`

说明 Flask 服务没有启动，先执行：

```bash
python app.py
```

3. `Address already in use`

说明 5000 端口被占用，可以关闭占用进程，或修改 `app.py` 和 `config/env.yaml` 中的端口。

4. `allure: command not found`

说明没有安装 Allure 命令行工具。测试仍然可以执行，只是不能打开可视化报告。

5. 数据库中查不到数据

如果使用 SQLite，重新运行：

```bash
python app.py
```

服务启动时会自动初始化数据库。

## 15. GitHub 仓库 README 建议

GitHub README 可以重点突出：

- 项目背景：面向网络设备管理平台的接口自动化测试。
- 技术栈：Python、Pytest、Requests、YAML、PostgreSQL、Allure。
- 核心能力：请求封装、数据驱动、Token 管理、数据库校验、日志、报告。
- 快速开始：`pip install -r requirements.txt` 和 `python run.py`。
- 测试报告截图：可以把 Allure 首页截图放到 README 中。

## 16. 适合写在简历里的最终项目描述

网络设备管理平台接口自动化测试框架  
技术栈：Python、Pytest、Requests、YAML、PostgreSQL、Allure

- 基于 Python 搭建接口自动化测试框架，使用 Flask 模拟网络设备管理平台后端服务，覆盖登录、用户管理、权限管理、设备管理、操作日志等接口场景。
- 封装 Requests 请求模块，统一支持 GET、POST、PUT、DELETE、Header、Token 和请求响应日志记录。
- 使用 YAML 管理测试数据和环境配置，结合 Pytest fixture 与 parametrize 实现登录前置、参数化测试和批量执行。
- 实现 Token 自动获取与统一管理，覆盖 token 正常、缺失和错误鉴权场景。
- 封装数据库工具和统一断言方法，对新增用户、删除用户等接口进行数据库一致性校验。
- 集成 Allure 测试报告，输出测试步骤、执行结果和失败信息，提高接口回归测试效率。
