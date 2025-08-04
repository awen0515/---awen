# common/assertor.py
import re
import json
from utils.logger import log
from core.serialize import is_json_str

class Assertor:
    """断言工具类：支持状态码、字段值、正则表达式等断言"""

    @staticmethod
    def assert_status_code(actual_code, expected_code):
        """断言响应状态码"""
        try:
            expected_code = int(expected_code)
            result = actual_code == expected_code
            msg = f"断言状态码：实际={actual_code}，预期={expected_code} → {'✅成功' if result else '❌失败'}"
            log.info(msg)
            return result, msg
        except Exception as e:
            msg = f"❌状态码断言异常: {e}"
            log.error(msg)
            return False, msg

    @staticmethod
    def assert_field_value(response_text, key, expected_value):
        """断言响应体中某字段的值"""
        try:
            if is_json_str(response_text):
                data = json.loads(response_text)
                actual_value = data.get(key)
                # result = str(actual_value) == str(expected_value)
                result = str(actual_value).strip() == str(expected_value).strip()

                msg = f"断言字段值：{key} → 实际={actual_value}，预期={expected_value} → {'✅成功' if result else '❌失败'}"
                log.info(msg)
                return result, msg
            else:
                msg = "❌响应内容非 JSON，无法做字段断言"
                log.error(msg)
                return False, msg
        except Exception as e:
            msg = f"❌字段值断言异常: {e}"
            log.error(msg)
            return False, msg

    @staticmethod
    def assert_by_regex(response_text, pattern):
        """通过正则表达式判断响应中是否包含指定内容"""
        try:
            match = re.search(pattern, response_text)
            result = bool(match)
            msg = f"正则断言：pattern={pattern} → {'✅成功' if result else '❌失败'}"
            log.info(msg)
            return result, msg
        except Exception as e:
            msg = f"❌正则断言异常: {e}"
            log.error(msg)
            return False, msg
