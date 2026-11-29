import logging

import kwargs
import requests
from urllib3.util import url

logger = logging.getLogger("ApiTest")

class LoggingSession(requests.Session):
    def request(self, method, url, **kwargs):

        logger.info(f"[{method}] {url}")

        if "json" in kwargs:
            logger.debug("json")
            logger.debug(f"  Body(JSON): {kwargs['json']}")
        elif "data" in kwargs:
            logger.debug(f"  Body(Data): {kwargs['data']}")

        # 发起请求
        response = super().request(method, url, **kwargs)

    # 记录响应信息
        logger.info(f"  Status: {response.status_code}")
        try:
            logger.debug(f"  Response: {response.json()}")
        except Exception:
            if response.text:
                logger.debug(f"  Response: {response.text[:500]}")
        return response