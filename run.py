"""
文件作用：
一键执行接口自动化测试。

运行方式：
python run.py

脚本流程：
1. 启动 Flask 模拟后端服务。
2. 等待服务可访问。
3. 执行 pytest，并生成 Allure 原始结果。
4. 测试结束后关闭 Flask 服务。
"""

import subprocess
import sys
import time
from pathlib import Path

import requests


PROJECT_ROOT = Path(__file__).resolve().parent
BASE_URL = "http://127.0.0.1:5000"


def wait_server_ready(timeout: int = 15) -> bool:
    """
    作用：等待 Flask 服务启动完成。
    输入：
        timeout：最多等待秒数。
    输出：
        True 表示服务可访问，False 表示超时。
    """
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            # 登录接口存在业务校验，即使返回非 200 之外的业务失败，也说明服务已启动。
            response = requests.post(f"{BASE_URL}/api/login", json={"username": "", "password": ""}, timeout=2)
            if response.status_code == 200:
                return True
        except requests.RequestException:
            time.sleep(1)
    return False


def main() -> int:
    """
    作用：启动服务并执行 pytest。
    输入：无。
    输出：
        pytest 的退出码。
    """
    app_process = subprocess.Popen(
        [sys.executable, "app.py"],
        cwd=PROJECT_ROOT,
        # Flask 服务日志已经由 logging 写入 logs/test.log。
        # 这里不使用 PIPE，避免子进程输出过多时管道没人读取导致服务阻塞。
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        if not wait_server_ready():
            print("Flask 服务启动超时，请检查 5000 端口是否被占用。")
            return 1

        pytest_cmd = [
            sys.executable,
            "-m",
            "pytest",
            "--alluredir=reports/allure-results",
            "--clean-alluredir",
        ]
        result = subprocess.run(pytest_cmd, cwd=PROJECT_ROOT)
        return result.returncode
    finally:
        app_process.terminate()
        try:
            app_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            app_process.kill()


if __name__ == "__main__":
    raise SystemExit(main())
