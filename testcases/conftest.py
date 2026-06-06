"""
文件作用：
Pytest 公共 fixture 文件。

说明：
fixture 可以理解为“测试前置准备”，本项目用它统一创建请求对象、登录并获取 token。
"""

import pytest

from common.request_util import RequestUtil
from common.token_util import clear_token, get_auth_headers, get_token
from common.yaml_util import get_env_config


@pytest.fixture(scope="session")
def env_config():
    """
    作用：读取测试环境配置。
    输入：无。
    输出：env.yaml 中当前环境的配置字典。
    """
    return get_env_config()


@pytest.fixture(scope="session")
def request_util(env_config):
    """
    作用：创建统一请求对象。
    输入：
        env_config：环境配置 fixture。
    输出：
        RequestUtil 实例。
    """
    return RequestUtil(env_config["base_url"])


@pytest.fixture(scope="session")
def login_token():
    """
    作用：测试开始前自动登录并获取 token。
    输入：无。
    输出：
        token 字符串。
    """
    clear_token()
    return get_token("admin", "admin123")


@pytest.fixture(scope="session")
def auth_headers(login_token):
    """
    作用：生成带 token 的请求头。
    输入：
        login_token：登录 token fixture。
    输出：
        Authorization 请求头。
    """
    return get_auth_headers()
