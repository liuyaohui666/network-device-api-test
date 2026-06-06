# 学习笔记：网络设备管理平台接口自动化测试框架

## 1. Pytest 是什么

Pytest 是 Python 中常用的自动化测试框架。

它可以自动发现以 `test_` 开头的测试文件和测试函数，并执行这些测试。相比直接写 Python 脚本，Pytest 更适合管理大量测试用例，因为它支持断言、fixture、参数化、测试报告插件等能力。

在本项目中，`testcases/` 目录下的测试文件都由 Pytest 执行。

## 2. fixture 是什么

fixture 可以理解为测试用例执行前的“准备工作”。

例如很多接口都需要先登录获取 token，如果每个用例都写一遍登录逻辑，会很重复。所以本项目在 `testcases/conftest.py` 中定义了 `login_token` 和 `auth_headers`：

```python
@pytest.fixture(scope="session")
def auth_headers(login_token):
    return get_auth_headers()
```

测试用例只要在函数参数里写 `auth_headers`，Pytest 就会自动执行登录前置，并把 token 请求头传进来。

## 3. parametrize 参数化是什么

参数化就是一份测试逻辑，配多组测试数据。

例如登录接口要测：

- 正确账号密码
- 错误密码
- 空用户名
- 空密码

如果不用参数化，可能要写 4 个函数。使用 `pytest.mark.parametrize` 后，只需要写一个测试函数，让 Pytest 自动把 YAML 中的多组数据依次传入。

本项目示例：

```python
@pytest.mark.parametrize("case", login_cases)
def test_login(self, request_util, env_config, case):
    ...
```

## 4. Requests 在项目里怎么用

Requests 是 Python 中常用的 HTTP 请求库。

在本项目中，没有在测试用例里直接写 `requests.get()` 或 `requests.post()`，而是封装到 `common/request_util.py`：

```python
request_util.post("/api/login", json=login_json)
request_util.get("/api/users", headers=auth_headers)
```

这样做的好处是：

- 所有请求方式统一。
- 可以统一记录请求 URL、请求参数、响应结果。
- 后续如果要加超时时间、代理、通用 header，只需要改一处。

## 5. YAML 为什么能让测试数据和代码解耦

如果测试数据直接写在代码里，比如用户名、密码、设备 id 都写死，后续改数据就要改代码。

YAML 的作用是把数据独立出来：

```yaml
login_cases:
  - case_name: 登录成功
    username: admin
    password: admin123
    expected_code: 0
```

测试代码只负责读取和执行，不关心数据具体写在哪里。

这样做的好处：

- 新增测试数据更方便。
- 测试代码更干净。
- 测试数据可以给不熟悉代码的人维护。

## 6. Token 鉴权流程是什么

Token 鉴权可以理解为“先登录，再拿凭证访问其他接口”。

本项目流程：

1. 调用 `POST /api/login`。
2. 登录成功后返回 `token-admin`。
3. 测试框架保存 token。
4. 调用用户、权限、设备、日志接口时，在请求头中携带：

```text
Authorization: Bearer token-admin
```

5. Flask 后端校验 token，正确则放行，缺失或错误则返回 401。

面试时可以说：我把 token 获取和请求头组装封装到了 `token_util.py`，测试用例不用重复写登录逻辑。

## 7. 为什么要做数据库校验

接口返回成功不一定代表数据库真的写成功。

例如新增用户接口返回 `code=0`，但数据库没有插入数据，这就是问题。所以接口自动化中常常要做数据库一致性校验。

本项目做了两个数据库校验：

- 新增用户后，查询 `users` 表，确认用户存在。
- 删除用户后，查询 `users` 表，确认用户不存在。

面试时可以说：接口断言验证的是返回结果，数据库断言验证的是后端数据状态，两者结合能提高测试可靠性。

## 8. Allure 报告有什么用

Allure 是测试报告工具。

Pytest 执行后可以生成 Allure 原始结果，再用 Allure 命令打开可视化报告：

```bash
pytest --alluredir=reports/allure-results
allure serve reports/allure-results
```

Allure 报告可以看到：

- 用例总数
- 通过/失败数量
- 每个测试步骤
- 失败原因
- 执行耗时

本项目在测试用例中使用了 `allure.step` 标注关键步骤，让报告更适合展示。

## 9. 面试官问“你这个框架怎么设计的”应该怎么回答

可以这样回答：

我这个项目分成两部分：一部分是 Flask 模拟的被测系统，一部分是接口自动化测试框架。

被测系统提供登录、用户管理、权限、设备和日志接口。测试框架中，我把公共能力拆成了几个模块：`request_util.py` 统一封装 HTTP 请求，`yaml_util.py` 读取环境和测试数据，`token_util.py` 负责登录和 token 管理，`db_util.py` 做数据库查询，`assert_util.py` 做统一断言，`log_util.py` 记录日志。

用例层使用 Pytest 组织，通过 fixture 实现登录前置，通过 parametrize 实现数据驱动，并使用 Allure 生成测试报告。这样框架结构比较清晰，后续新增接口时，只需要补充 YAML 数据和测试用例。

## 10. 面试官问“你遇到什么问题，怎么解决”应该怎么回答

可以准备下面几个回答：

问题一：每个接口都需要 token，测试代码容易重复。  
解决：我把登录和 token 保存封装到 `token_util.py`，再用 Pytest fixture 自动生成 `auth_headers`，用例只需要引用 fixture。

问题二：测试数据写在代码里不方便维护。  
解决：我把登录、用户、权限和设备测试数据放到 YAML 文件，用 `yaml_util.py` 统一读取，实现数据和代码解耦。

问题三：接口返回成功，但不知道数据库是否真的变化。  
解决：我封装了 `db_util.py`，在新增用户和删除用户后查询数据库，做一致性校验。

问题四：用例失败后不好定位。  
解决：我封装了日志模块，记录请求地址、请求参数、响应结果和异常信息，同时使用 Allure step 标注测试步骤，方便查看失败发生在哪一步。

## 11. 建议学习顺序

1. 先运行 `python app.py`，理解 Flask 提供了哪些接口。
2. 再看 `data/login.yaml`，理解测试数据长什么样。
3. 阅读 `common/request_util.py`，理解 Requests 如何发送请求。
4. 阅读 `testcases/conftest.py`，理解 fixture 如何自动登录。
5. 阅读 `testcases/test_01_login.py`，理解参数化测试。
6. 阅读 `testcases/test_02_user.py`，重点理解数据库校验。
7. 最后运行 `python run.py`，看完整自动化流程。
