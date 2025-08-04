# common/regular.py
import re
from utils.logger import log
from common.variables import VariablePool
from core.serialize import is_json_str


class Regular:
    """正则类：处理 {{变量}} 提取、替换、响应中查值"""

    def __init__(self):
        self.reg = re.compile

    def finds(self, string):
        """
        提取字符串中的所有变量名（格式为 {{变量名}}）
        :param string: 原始字符串
        :return: list[str]
        """
        return self.reg(r'\{{(.*?)}}').findall(string)

    def subs(self, keys, string):
        """
        替换字符串中的 {{变量}} 为 VariablePool 中的实际值
        :param keys: 提取到的变量列表
        :param string: 含变量的原始字符串
        :return: 替换后的字符串
        """
        result = string
        log.info("提取变量：{}".format(keys))
        for i in keys:
            if VariablePool.has(i):
                log.info("替换变量：{}".format(i))
                comment = self.reg(r"\{{%s}}" % i)
                result = comment.sub(str(VariablePool.get(i)), result)
        log.info("替换结果：{}".format(result))
        return result

    def find_res(self, exp, string):
        """
        从响应内容中用正则提取字段值
        :param exp: 表达式或字段名
        :param string: 响应内容
        :return: 匹配值（第一个）
        """
        try:
            if is_json_str(string):
                return self.reg(r'\"%s\":\"?(.*?)\"?(,|})' % exp).findall(string)[0][0]
            else:
                return self.reg(r'%s' % exp).findall(string)[0]
        except Exception as e:
            log.warning("正则提取失败：{}".format(e))
            return None
