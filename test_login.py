import requests
import json

# 测试登录请求
url = 'http://127.0.0.1:8000/api/login'

# 登录数据
login_data = {
    'username': '1',
    'password': '1'  # 假设密码是1
}

print(f"发送登录请求到: {url}")
print(f"登录数据: {login_data}")

try:
    response = requests.post(url, json=login_data)
    
    print(f"响应状态码: {response.status_code}")
    print(f"响应内容: {response.text}")
    
    # 尝试解析JSON响应
    try:
        data = response.json()
        print(f"JSON解析结果: {json.dumps(data, ensure_ascii=False, indent=2)}")
    except ValueError:
        print("响应不是有效的JSON格式")
        
except Exception as e:
    print(f"请求过程中发生错误: {e}")