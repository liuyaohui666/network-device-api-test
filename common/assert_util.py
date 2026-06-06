"""
文件作用：
封装常见断言方法。

为什么封装断言：
让测试用例更聚焦业务步骤，同时失败信息更清晰，方便定位问题。
"""

from typing import Any, Dict, Optional


def assert_status_code(actual: int, expected: int = 200) -> None:
    """
    作用：断言 HTTP 状态码。
    输入：
        actual：接口实际状态码。
        expected：期望状态码，默认 200。
    输出：无；失败时 pytest 会显示 AssertionError。
    """
    assert actual == expected, f"HTTP 状态码错误，实际={actual}，期望={expected}"


def assert_business_code(response_body: Dict[str, Any], expected_code: int = 0) -> None:
    """
    作用：断言接口业务 code。
    输入：
        response_body：接口 JSON 响应体。
        expected_code：期望业务 code。
    输出：无。
    """
    actual_code = response_body.get("code")
    assert actual_code == expected_code, f"业务 code 错误，实际={actual_code}，期望={expected_code}"


def assert_field_exists(response_body: Dict[str, Any], field_name: str) -> None:
    """
    作用：断言响应体中某个字段存在。
    输入：
        response_body：接口 JSON 响应体。
        field_name：字段名。
    输出：无。
    """
    assert field_name in response_body, f"响应体缺少字段：{field_name}"


def assert_db_record_exists(record: Optional[Dict[str, Any]], message: str = "数据库记录应该存在") -> None:
    """
    作用：断言数据库查询结果存在。
    输入：
        record：数据库查询结果。
        message：失败提示。
    输出：无。
    """
    assert record is not None, message


def assert_db_record_not_exists(record: Optional[Dict[str, Any]], message: str = "数据库记录应该不存在") -> None:
    """
    作用：断言数据库查询结果不存在。
    输入：
        record：数据库查询结果。
        message：失败提示。
    输出：无。
    """
    assert record is None, message
