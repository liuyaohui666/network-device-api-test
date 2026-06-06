"""
文件作用：
封装 YAML 文件读取方法。

YAML 在本项目中的价值：
把测试数据、环境地址、数据库配置从代码中拆出来，后续维护用例时只改 YAML，不改测试逻辑。
"""

import os
from typing import Any, Dict

import yaml


def get_project_root() -> str:
    """
    作用：获取项目根目录绝对路径。
    输入：无。
    输出：项目根目录路径。
    """
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_yaml(file_path: str) -> Dict[str, Any]:
    """
    作用：读取 YAML 文件并返回字典。
    输入：
        file_path：YAML 文件路径，可以是绝对路径，也可以是相对项目根目录的路径。
    输出：
        dict：YAML 解析后的内容。
    """
    if not os.path.isabs(file_path):
        file_path = os.path.join(get_project_root(), file_path)

    with open(file_path, "r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    return data or {}


def get_env_config(env_name: str | None = None) -> Dict[str, Any]:
    """
    作用：读取当前测试环境配置。
    输入：
        env_name：环境名称；不传时读取 env.yaml 中 default 指定的环境。
    输出：
        当前环境配置字典，例如 base_url、login_path。
    """
    env_data = read_yaml("config/env.yaml")
    selected_env = env_name or env_data.get("default", "local")
    return env_data["envs"][selected_env]
