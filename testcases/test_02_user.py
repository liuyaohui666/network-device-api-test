"""
文件作用：
用户管理接口测试用例。

覆盖场景：
1. 新增用户
2. 查询用户
3. 修改用户
4. 删除用户
5. token 缺失或错误
6. 新增/删除后的数据库一致性校验
"""

import allure
import pytest

from common.assert_util import (
    assert_business_code,
    assert_db_record_exists,
    assert_db_record_not_exists,
    assert_status_code,
)
from common.db_util import DBUtil
from common.yaml_util import read_yaml

user_data = read_yaml("data/user.yaml")
create_user_cases = user_data["create_user_cases"]
update_user_cases = user_data["update_user_cases"]
token_error_cases = user_data["token_error_cases"]

db = DBUtil()
created_user_id = None


@allure.epic("网络设备管理平台")
@allure.feature("用户管理接口")
class TestUser:
    """用户管理接口测试类。"""

    @pytest.mark.parametrize("case", create_user_cases, ids=[case["case_name"] for case in create_user_cases])
    @allure.story("新增用户")
    def test_01_create_user(self, request_util, auth_headers, case):
        """
        作用：新增用户，并校验数据库中确实存在该用户。
        输入：
            request_util：统一请求对象 fixture。
            auth_headers：带 token 的请求头 fixture。
            case：新增用户测试数据。
        输出：无。
        """
        global created_user_id
        username = case["json"]["username"]

        with allure.step("1. 清理可能残留的同名测试用户，保证用例可重复执行"):
            db.execute("DELETE FROM users WHERE username = ?", (username,))

        with allure.step("2. 发送新增用户请求"):
            response = request_util.post("/api/users", headers=auth_headers, json=case["json"])
            body = response.json()

        with allure.step("3. 断言接口返回成功"):
            assert_status_code(response.status_code, 200)
            assert_business_code(body, case["expected_code"])
            created_user_id = body["data"]["id"]

        with allure.step("4. 数据库校验：新增用户后数据库应存在该用户"):
            record = db.query_one("SELECT id, username, role FROM users WHERE username = ?", (username,))
            assert_db_record_exists(record, "新增用户后，数据库中没有查到该用户")
            assert record["role"] == case["json"]["role"]

    @allure.story("查询用户列表")
    def test_02_query_users(self, request_util, auth_headers):
        """
        作用：查询用户列表。
        输入：request_util、auth_headers。
        输出：无。
        """
        with allure.step("1. 发送查询用户列表请求"):
            response = request_util.get("/api/users", headers=auth_headers)
            body = response.json()

        with allure.step("2. 断言返回用户列表"):
            assert_status_code(response.status_code, 200)
            assert_business_code(body, 0)
            assert isinstance(body["data"], list)
            assert len(body["data"]) >= 1

    @pytest.mark.parametrize("case", update_user_cases, ids=[case["case_name"] for case in update_user_cases])
    @allure.story("修改用户")
    def test_03_update_user(self, request_util, auth_headers, case):
        """
        作用：修改前面新增的测试用户。
        输入：request_util、auth_headers、case。
        输出：无。
        """
        assert created_user_id is not None, "请先执行新增用户用例"

        with allure.step("1. 发送修改用户请求"):
            response = request_util.put(f"/api/users/{created_user_id}", headers=auth_headers, json=case["json"])
            body = response.json()

        with allure.step("2. 断言修改成功"):
            assert_status_code(response.status_code, 200)
            assert_business_code(body, case["expected_code"])
            assert body["data"]["role"] == case["json"]["role"]

    @allure.story("删除用户")
    def test_04_delete_user(self, request_util, auth_headers):
        """
        作用：删除测试用户，并校验数据库中已经不存在。
        输入：request_util、auth_headers。
        输出：无。
        """
        assert created_user_id is not None, "请先执行新增用户用例"

        with allure.step("1. 发送删除用户请求"):
            response = request_util.delete(f"/api/users/{created_user_id}", headers=auth_headers)
            body = response.json()

        with allure.step("2. 断言接口删除成功"):
            assert_status_code(response.status_code, 200)
            assert_business_code(body, 0)

        with allure.step("3. 数据库校验：删除用户后数据库应不存在该用户"):
            record = db.query_one("SELECT id FROM users WHERE id = ?", (created_user_id,))
            assert_db_record_not_exists(record, "删除用户后，数据库中仍然能查到该用户")

    @pytest.mark.parametrize("case", token_error_cases, ids=[case["case_name"] for case in token_error_cases])
    @allure.story("token 缺失或错误")
    def test_05_token_error(self, request_util, case):
        """
        作用：校验未传 token 或 token 错误时接口应返回 401。
        输入：request_util、case。
        输出：无。
        """
        with allure.step("1. 使用异常 token 请求用户列表"):
            response = request_util.get("/api/users", headers=case["headers"])
            body = response.json()

        with allure.step("2. 断言鉴权失败"):
            assert_status_code(response.status_code, case["expected_status"])
            assert_business_code(body, case["expected_code"])
