# core/serialize.py
import json
from json.decoder import JSONDecodeError

def deserialization(content):
    """
    将 JSON 字符串反序列化为 Python 对象
    """
    return json.loads(content)

def serialization(content, ensure_ascii=True):
    """
    将 Python 对象序列化为 JSON 字符串
    """
    return json.dumps(content, ensure_ascii=ensure_ascii)

def is_json_str(string):
    """
    判断字符串是否为合法 JSON 格式
    """
    if isinstance(string, str):
        try:
            json.loads(string)
            return True
        except JSONDecodeError:
            return False
    return False
