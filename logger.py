import logging


def setup_logger():
    logger = logging.getLogger("ApiTest")
    logger.setLevel(logging.DEBUG)

    if not logger.handlers:
        # 控制台输出
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.DEBUG)

        # 文件输出
        file_handler = logging.FileHandler("test.log",encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)

        #统一格式
        fmt = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        console_handler.setFormatter(fmt)
        file_handler.setFormatter(fmt)


        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    return logger

def get_log_content():

    import os
    log_file = "test.log"
    if os.path.exists(log_file):
        with open(log_file, "r", encoding="utf-8") as f:
            return f.read()
        return "无日志记录"