# common/setResult.py
from common.regular import Regular
from core.serialize import deserialization
from utils.logger import log
from config.CF import CF
import json

reg = Regular()

def replace_param(case: list):
    """
    替换 Excel 中参数列的变量，如 {{token}}，返回 Python 字典
    """
    raw = case[CF.PARAMETER]
    if not raw:
        return {}

    try:
        raw = raw.strip()
        # 正则替换变量
        replaced = Regular().subs(Regular().finds(raw), raw)

        # 尝试转成 dict（json.loads）
        return json.loads(replaced)
    except Exception as e:
        print("❌ 参数替换失败，内容：", raw)
        print("❌ 错误原因：", str(e))
        return {}