# core/http_request.py
import json

import urllib3
import requests
from config.CF import CF
from utils.logger import log
from common.regular import Regular
from common.setResult import replace_param
from core.serialize import deserialization
from requests.exceptions import RequestException
from common.variables import VariablePool

urllib3.disable_warnings()


class HttpRequest:
    """统一封装 requests 请求方法，支持参数替换和变量注入"""

    http_method_names = 'get', 'post', 'put', 'delete', 'patch', 'head', 'options'

    def __init__(self):
        self.r = requests.session()
        self.reg = Regular()

    def replace_all_variables(self, text: str) -> str:
        """对任意字符串执行正则变量替换"""
        if not isinstance(text, str):
            text = ""  # 空对象处理
        return self.reg.subs(self.reg.finds(text), text)

    def send_request(self, case, **kwargs):
        """
        发送接口请求
        :param case: 一行 Excel 用例数据（按列号索引）
        :param kwargs: 其他参数，如 json、params 等
        :return: response 对象
        """
        from core.serialize import is_json_str

        # 设置全局 URL 和 headers
        if case[CF.URL]:
            VariablePool.set('url', case[CF.URL])
        if case[CF.HEADERS]:
            VariablePool.set('headers', deserialization(case[CF.HEADERS]))

        method = case[CF.METHOD].upper()



        # route = self.replace_all_variables(case[CF.ROUTE])
        # url = VariablePool.get('url') + route
        # url = VariablePool.get('url') + case[CF.ROUTE]

        # 替换并解析 headers
        raw_headers = VariablePool.get('headers')
        headers_str = json.dumps(raw_headers)
        headers_str = self.replace_all_variables(headers_str)
        headers = json.loads(headers_str)

        # 替换并解析参数
        param_raw = case[CF.PARAMETER]
        param_str = self.replace_all_variables(param_raw)

        # ✅ 自动提取参数中的 key-value 注入变量池
        try:
            param_dict = deserialization(param_str)
            if isinstance(param_dict, dict):
                for k, v in param_dict.items():
                    VariablePool.set(k, v)  # 注入变量池
        except Exception as e:
            log.warning(f"❌ 参数字段 JSON 解析失败：{e}")
        params = deserialization(param_str) if is_json_str(param_str) else {}

        # ✅ 替换路径变量
        base_url = self.replace_all_variables(VariablePool.get('url').strip())
        route = self.replace_all_variables(case[CF.ROUTE])
        url = base_url + route

        log.info("访问地址: {}".format(url))
        log.info("入参方式: {}".format(method))
        log.info("访问数据: {}".format(params))
        log.info("头部文件: {}".format(headers))
        log.info("替换后的参数：{}".format(params))
        log.info(f"🔁 替换后的路径：{route}")
        log.info("Base URL 原始值: {!r}".format(VariablePool.get('url')))


        # 分发请求
        def dispatch(method, *args, **kwargs):
            if method in self.http_method_names:
                handler = getattr(self.r, method)
                return handler(*args, **kwargs)
            else:
                raise AttributeError('request method is ERROR!')

        try:
            # response = dispatch(method.lower(), url, headers=headers, json=params, timeout=5)
            # params = replace_param(case)
            log.info("🚨 将要发出的 JSON 数据体：{}".format(params))

            # 显式传 headers
            # response = dispatch(method.lower(), url, headers=headers, json=params)
            if method.lower() == "get":
                response = dispatch(method.lower(), url, headers=headers, params=params, timeout=5)
            else:
                response = dispatch(method.lower(), url, headers=headers, json=params, timeout=5)

            print("🚨 将要发出的 JSON 数据体：", json.dumps(params, ensure_ascii=False))
            response_text = response.text  # 缓存 text
            log.info("Response Data: {}".format(response_text))
            return response, response_text


        except RequestException as e:
            log.exception(f"请求异常: {e}")
        except Exception as e:
            raise e