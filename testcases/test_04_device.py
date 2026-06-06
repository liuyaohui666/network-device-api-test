"""
文件作用：
设备管理和操作日志接口测试用例。

覆盖场景：
1. 查询设备列表
2. 查询设备状态
3. 查询操作日志
"""

import allure
import pytest

from common.assert_util import assert_business_code, assert_field_exists, assert_status_code
from common.yaml_util import read_yaml

device_status_cases = read_yaml("data/device.yaml")["device_status_cases"]


@allure.epic("网络设备管理平台")
@allure.feature("设备管理接口")
class TestDevice:
    """设备管理接口测试类。"""

    @allure.story("查询设备列表")
    def test_query_devices(self, request_util, auth_headers):
        """
        作用：查询网络设备列表。
        输入：request_util、auth_headers。
        输出：无。
        """
        with allure.step("1. 发送查询设备列表请求"):
            response = request_util.get("/api/devices", headers=auth_headers)
            body = response.json()

        with allure.step("2. 断言设备列表返回成功"):
            assert_status_code(response.status_code, 200)
            assert_business_code(body, 0)
            assert isinstance(body["data"], list)
            assert len(body["data"]) >= 1
            assert_field_exists(body["data"][0], "device_name")

    @pytest.mark.parametrize("case", device_status_cases, ids=[case["case_name"] for case in device_status_cases])
    @allure.story("查询设备状态")
    def test_query_device_status(self, request_util, auth_headers, case):
        """
        作用：查询单台设备状态。
        输入：request_util、auth_headers、case。
        输出：无。
        """
        with allure.step("1. 发送查询设备状态请求"):
            response = request_util.get(f"/api/devices/{case['device_id']}/status", headers=auth_headers)
            body = response.json()

        with allure.step("2. 断言设备状态符合预期"):
            assert_status_code(response.status_code, 200)
            assert_business_code(body, case["expected_code"])
            assert body["data"]["status"] == case["expected_status_text"]


@allure.epic("网络设备管理平台")
@allure.feature("操作日志接口")
class TestOperationLog:
    """操作日志接口测试类。"""

    @allure.story("查询操作日志")
    def test_query_logs(self, request_util, auth_headers):
        """
        作用：查询操作日志。
        输入：request_util、auth_headers。
        输出：无。
        """
        with allure.step("1. 发送查询日志请求"):
            response = request_util.get("/api/logs", headers=auth_headers)
            body = response.json()

        with allure.step("2. 断言日志列表返回成功"):
            assert_status_code(response.status_code, 200)
            assert_business_code(body, 0)
            assert isinstance(body["data"], list)
