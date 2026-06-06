"""
文件作用：
封装 Token 获取、保存、读取、清除。

Token 在接口测试中的意义：
登录成功后服务端返回 token，后续接口通过请求头 Authorization 携带 token，服务端据此判断是否已登录。
"""

from typing import Optional

from common.log_util import get_logger
from common.request_util import RequestUtil
from common.yaml_util import get_env_config

logger = get_logger(__name__)

_TOKEN: Optional[str] = None


def save_token(token: str) -> None:
    """
    作用：保存 token 到内存变量。
    输入：
        token：登录接口返回的 token 字符串。
    输出：无。
    """
    global _TOKEN
    _TOKEN = token
    logger.info("Token 已保存")


def read_token() -> Optional[str]:
    """
    作用：读取当前保存的 token。
    输入：无。
    输出：
        token 字符串；如果未登录则返回 None。
    """
    return _TOKEN


def clear_token() -> None:
    """
    作用：清除 token，常用于测试 token 缺失或重新登录。
    输入：无。
    输出：无。
    """
    global _TOKEN
    _TOKEN = None
    logger.info("Token 已清除")


def get_token(username: str = "admin", password: str = "admin123") -> str:
    """
    作用：调用登录接口获取 token，并保存起来。
    输入：
        username：登录用户名。
        password：登录密码。
    输出：
        token 字符串。
    """
    env = get_env_config()
    request = RequestUtil(env["base_url"])
    response = request.post(
        env["login_path"],
        json={"username": username, "password": password},
    )
    body = response.json()
    token = body.get("data", {}).get("token")

    if not token:
        raise RuntimeError(f"登录失败，无法获取 token，响应内容：{body}")

    save_token(token)
    return token


def get_auth_headers() -> dict:
    """
    作用：生成带 Authorization 的请求头。
    输入：无。
    输出：
        dict：例如 {"Authorization": "Bearer token-admin"}。
    """
    token = read_token()
    if not token:
        token = get_token()
    return {"Authorization": f"Bearer {token}"}
