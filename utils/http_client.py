# -*- coding: utf-8 -*-
import allure
import requests
from utils.logger import logger

class HttpClient:
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.session()

    @allure.step("发送请求")
    def send(self, method, path, **kwargs):
        url = self.base_url + path
        logger.info(f"请求 {method}, {url}")
        try:
            resp = self.session.request(method, url, **kwargs)
            logger.info(f"响应状态码: {resp.status_code}")
            logger.info(f"响应结果: {resp.text[:500]}")
            return resp
        except requests.exceptions.Timeout:
            logger.error(f"[TIMEOUT] {url} - 请求超时")
            raise
        except requests.exceptions.ConnectionError:
            logger.error(f"[CONNECTION ERROR] {url} - 连接失败")
            raise
        except Exception as e:
            logger.error(f"[ERROR] {url} - {str(e)}")
            raise