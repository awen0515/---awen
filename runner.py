# runner.py
from gettoken import get_token
from utils.excel_set import ExcelSet
from core.http_request import HttpRequest
from config.CF import CF
print(CF.COLOR_FAILED)  # ✅ 如果输出 FA8072 就说明导入正确
from common.variables import VariablePool
from common.assertor import Assertor
from common.variables import VariablePool
from base64 import b64encode
import requests


def get_token(username="jwen", password="Asmart@123456789",
              client_id="mvision", client_secret="mvision",
              token_url="http://192.168.28.16/api-uaa/oauth/token") -> str:
    """
    获取 OAuth2 token 并注入变量池
    """
    credentials = f"{client_id}:{client_secret}"
    auth_header = b64encode(credentials.encode("utf-8")).decode("utf-8")

    payload = {
        "grant_type": "password",
        "username": username,
        "password": password
    }

    headers = {
        "Authorization": f"Basic {auth_header}",
        "Content-Type": "application/x-www-form-urlencoded"
    }

    try:
        response = requests.post(token_url, data=payload, headers=headers)
        if response.status_code == 200:
            resp_json = response.json()
            token = resp_json.get("data", {}).get("access_token")
            if token:
                full_token = f"Bearer {token}"
                VariablePool.set("token", full_token)
                print("✅ 成功获取并设置 Token")
                return full_token
            else:
                print("❌ 获取 token 失败，响应内容：", resp_json)
        else:
            print(f"❌ 请求失败，状态码：{response.status_code}")
            print("错误信息：", response.text)
    except Exception as e:
        print("❌ 请求异常：", str(e))

    return None

token = get_token()  # 你自己的函数
print(token)
if token:
    VariablePool.set("token", token)

# 设置 Excel 输入输出路径
VariablePool.set("excel_input", "./data/测试用例.xlsx")
VariablePool.set("excel_output", "./output/测试结果_副本.xlsx")

# 初始化核心组件
excel = ExcelSet()
http = HttpRequest()

# 遍历 Excel 所有用例行
for name, row_num, row_data in excel.get_cases():
    case = {i: row_data[i] for i in range(len(row_data))}

    # 发起请求
    response, response_text = http.send_request(case)

    status_code = response.status_code if response else 0

    from functools import reduce
    import re
    import json


    def extract_json_path(json_obj, path: str):
        keys = re.split(r'\.|\[|\]', path)
        keys = list(filter(None, keys))
        return reduce(lambda d, k: d[int(k)] if k.isdigit() else d.get(k, {}), keys, json_obj)


    extract_rule = case.get(CF.EXTRACT_VARIABLE)
    if extract_rule and response_text:
        try:
            resp_data = json.loads(response_text)
            for line in extract_rule.split(','):
                if '=' in line:
                    var_name, json_path = map(str.strip, line.split('='))
                else:
                    json_path = line.strip()
                    var_name = json_path.split('.')[-1]

                value = extract_json_path(resp_data, json_path)
                if value:
                    VariablePool.set(var_name, value)
                    print(f"🧩 提取变量成功：{var_name} = {value}")
                else:
                    print(f"⚠️ 没有找到变量：{json_path}")
        except Exception as e:
            print(f"❌ 提取变量失败: {extract_rule} → {e}")

    # 写入原始响应
    excel.write_results(row_num, CF.RESPONSE_TEXT, str(response_text or "空响应"), color=False)


    # 断言：状态码 + 字段 + 正则
    status_ok, _ = Assertor.assert_status_code(status_code, case.get(CF.EXPECTED_CODE))
    field_ok, _ = Assertor.assert_field_value(response_text, "code", case.get(CF.EXPECTED_VALUE))
    regex_ok, _ = Assertor.assert_by_regex(response_text, case.get(CF.EXPECTED_REGULAR) or "")

    # 汇总断言结果
    final_result = "Pass" if status_ok and field_ok and regex_ok else "Fail"
    excel.write_results(row_num, CF.TEST_RESULTS, final_result)
