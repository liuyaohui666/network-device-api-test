"""
文件作用：
基于 Requests 封装统一 HTTP 请求方法。

封装收益：
所有测试用例都通过这里发请求，可以统一记录 URL、参数、响应结果和异常信息。
"""

from typing import Any, Dict, Optional

import requests

from common.log_util import get_logger

logger = get_logger(__name__)


class RequestUtil:
    """
    作用：HTTP 请求工具类。
    输入：
        base_url：接口服务基础地址，例如 http://127.0.0.1:5000。
    输出：
        提供 get、post、put、delete 方法。
    """

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def _request(
        self,
        method: str,
        path: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
    ) -> requests.Response:
        """
        作用：统一请求入口，被 get/post/put/delete 调用。
        输入：
            method：请求方法，如 GET、POST。
            path：接口路径，如 /api/users。
            headers：请求头，常用于传 token。
            params：URL 查询参数。
            json：JSON 请求体。
        输出：
            requests.Response 响应对象。
        """
        url = f"{self.base_url}{path}"
        headers = headers or {}

        logger.info("请求方法: %s", method)
        logger.info("请求地址: %s", url)
        logger.info("请求头: %s", headers)
        logger.info("查询参数: %s", params)
        logger.info("JSON 参数: %s", json)

        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                params=params,
                json=json,
                timeout=10,
            )
            logger.info("响应状态码: %s", response.status_code)
            logger.info("响应结果: %s", response.text)
            return response
        except requests.RequestException:
            logger.exception("HTTP 请求异常")
            raise

    def get(self, path: str, headers: Optional[Dict[str, str]] = None, params: Optional[Dict[str, Any]] = None):
        """
        作用：发送 GET 请求。
        输入：path、headers、params。
        输出：requests.Response。
        """
        return self._request("GET", path, headers=headers, params=params)

    def post(self, path: str, headers: Optional[Dict[str, str]] = None, json: Optional[Dict[str, Any]] = None):
        """
        作用：发送 POST 请求。
        输入：path、headers、json。
        输出：requests.Response。
        """
        return self._request("POST", path, headers=headers, json=json)

    def put(self, path: str, headers: Optional[Dict[str, str]] = None, json: Optional[Dict[str, Any]] = None):
        """
        作用：发送 PUT 请求。
        输入：path、headers、json。
        输出：requests.Response。
        """
        return self._request("PUT", path, headers=headers, json=json)

    def delete(self, path: str, headers: Optional[Dict[str, str]] = None):
        """
        作用：发送 DELETE 请求。
        输入：path、headers。
        输出：requests.Response。
        """
        return self._request("DELETE", path, headers=headers)
