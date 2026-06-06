"""
文件作用：
登录接口测试用例。

覆盖场景：
1. 登录成功
2. 登录失败：错误密码、空用户名、空密码
"""

import allure
import pytest

from common.assert_util import assert_business_code, assert_field_exists, assert_status_code
from common.yaml_util import read_yaml

login_cases = read_yaml("data/login.yaml")["login_cases"]


@allure.epic("网络设备管理平台")
@allure.feature("登录接口")
class TestLogin:
    """登录接口测试类。"""

    @pytest.mark.parametrize("case", login_cases, ids=[case["case_name"] for case in login_cases])
    @allure.story("登录场景参数化测试")
    def test_login(self, request_util, env_config, case):
        """
        作用：使用 pytest.mark.parametrize 参数化执行多组登录数据。
        输入：
            request_util：统一请求对象 fixture。
            env_config：环境配置 fixture。
            case：从 login.yaml 读取的一组测试数据。
        输出：无。
        """
        with allure.step("1. 准备登录请求数据"):
            login_json = {"username": case["username"], "password": case["password"]}

        with allure.step("2. 发送登录请求"):
            response = request_util.post(env_config["login_path"], json=login_json)
            body = response.json()

        with allure.step("3. 断言 HTTP 状态码和业务 code"):
            assert_status_code(response.status_code, 200)
            assert_business_code(body, case["expected_code"])
            assert body["message"] == case["expected_message"]

        if case["expected_code"] == 0:
            with allure.step("4. 登录成功时断言返回 token"):
                assert_field_exists(body["data"], "token")
                assert body["data"]["token"].startswith("token-")
