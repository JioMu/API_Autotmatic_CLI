"""日志模块：统一日志格式与滚动文件策略。"""
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def _log_dir():
    return Path(__file__).resolve().parents[1] / "logs"


# 获取 logger（单例风格），避免重复添加 handler。
def get_logger(name="api_test_framework"):
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    log_dir = _log_dir()
    log_dir.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    file_handler = RotatingFileHandler(
        log_dir / "framework.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger
