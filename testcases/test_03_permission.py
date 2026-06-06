"""
文件作用：
权限管理接口测试用例。

覆盖场景：
1. 查询用户权限
"""

import allure
import pytest

from common.assert_util import assert_business_code, assert_status_code
from common.yaml_util import read_yaml

permission_cases = read_yaml("data/permission.yaml")["permission_cases"]


@allure.epic("网络设备管理平台")
@allure.feature("权限管理接口")
class TestPermission:
    """权限管理接口测试类。"""

    @pytest.mark.parametrize("case", permission_cases, ids=[case["case_name"] for case in permission_cases])
    @allure.story("查询用户权限")
    def test_query_permission(self, request_util, auth_headers, case):
        """
        作用：查询指定用户的权限，并断言权限码符合预期。
        输入：request_util、auth_headers、case。
        输出：无。
        """
        with allure.step("1. 发送查询权限请求"):
            response = request_util.get(f"/api/permissions/{case['user_id']}", headers=auth_headers)
            body = response.json()

        with allure.step("2. 断言接口返回成功"):
            assert_status_code(response.status_code, 200)
            assert_business_code(body, case["expected_code"])

        with allure.step("3. 断言权限码包含预期权限"):
            actual_permissions = [item["permission_code"] for item in body["data"]["permissions"]]
            for permission in case["expected_permissions"]:
                assert permission in actual_permissions
