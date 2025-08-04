import requests
from base64 import b64encode

def get_token(username="jwen", password="Asmart@123456789",
              client_id="mvision", client_secret="mvision",
              token_url="http://192.168.28.16/api-uaa/oauth/token") -> str:
    """
    获取 OAuth2 token
    :return: Bearer token 字符串（如获取失败返回 None）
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
                print("✅ 成功获取 Token")
                return f"Bearer {token}"
            else:
                print("❌ 获取 token 失败，响应内容：", resp_json)
        else:
            print(f"❌ 请求失败，状态码：{response.status_code}")
            print("错误信息：", response.text)
    except Exception as e:
        print("❌ 请求异常：", str(e))

    return None
