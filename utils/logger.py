# -*- coding: utf-8 -*-
import sys
import os
from loguru import logger

os.makedirs("logs", exist_ok=True)
logger.remove()
logger.add(sys.stdout, colorize=True,
           format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>",
           level="INFO")
logger.add("logs/test_{time:YYYY-MM-DD}.log", rotation="00:00", retention="7 days", encoding="utf-8",
           format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}", level="DEBUG")
logger.add("logs/errors_{time:YYYY-MM-DD}.log", level="ERROR", rotation="00:00", retention="30 days",
           encoding="utf-8", format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}")
