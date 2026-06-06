"""
文件作用：
封装日志工具，统一把接口请求、响应、异常等信息写入 logs/test.log。

为什么要单独封装：
接口自动化测试失败时，日志可以帮助快速定位是请求参数、接口返回还是数据库校验出了问题。
"""

import logging
import os
from logging.handlers import RotatingFileHandler


def get_logger(name: str = "api_test") -> logging.Logger:
    """
    作用：获取统一日志对象。
    输入：
        name：日志记录器名称，默认 api_test。
    输出：
        logging.Logger 对象。
    """
    logger = logging.getLogger(name)

    # 避免重复添加 handler，防止日志重复打印。
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    log_dir = os.path.join(project_root, "logs")
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "test.log")

    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # RotatingFileHandler 可以限制单个日志文件大小，避免日志无限增长。
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=2 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger
