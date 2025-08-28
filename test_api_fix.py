import requests
import json

# 服务器地址
BASE_URL = 'http://127.0.0.1:8000/api'

# 登录信息
LOGIN_DATA = {
    'username': '1',
    'password': '1'
}

# 测试文章内容
TEST_ARTICLE = {
    'article': '这是一篇测试文章，用于验证修复后的API接口是否正常工作。'
}

def test_api_fix():
    print("开始测试修复后的API接口...")
    
    # 1. 登录获取JWT令牌
    print("\n1. 登录获取JWT令牌")
    login_url = f'{BASE_URL}/login'
    try:
        login_response = requests.post(login_url, json=LOGIN_DATA)
        login_result = login_response.json()
        
        print(f"登录响应: {json.dumps(login_result, ensure_ascii=False)}")
        
        if login_result.get('code') != 2:
            print(f"登录失败: {login_result.get('msg')}")
            return False
        
        token = login_result['data']['token']
        username = login_result['data']['username']
        user_id = login_result['data']['id']
        print(f"登录成功，获取到令牌，用户名: {username}，用户ID: {user_id}")
        
    except Exception as e:
        print(f"登录请求失败: {e}")
        return False
    
    # 2. 使用令牌发布文章
    print("\n2. 使用令牌发布文章")
    articles_url = f'{BASE_URL}/articles'
    headers = {'Authorization': f'Bearer {token}'}
    
    try:
        publish_response = requests.post(articles_url, json=TEST_ARTICLE, headers=headers)
        publish_result = publish_response.json()
        
        print(f"发布文章响应: {json.dumps(publish_result, ensure_ascii=False)}")
        
        if publish_result.get('code') != 2:
            print(f"发布文章失败: {publish_result.get('msg')}")
            return False
        
        article_id = publish_result['data']['id']
        print(f"文章发布成功，文章ID: {article_id}")
        
    except Exception as e:
        print(f"发布文章请求失败: {e}")
        return False
    
    # 3. 验证用户文章列表接口
    print("\n3. 验证用户文章列表接口")
    user_articles_url = f'{BASE_URL}/articles/user/{username}'
    
    try:
        user_articles_response = requests.get(user_articles_url, headers=headers)
        user_articles_result = user_articles_response.json()
        
        print(f"获取用户文章列表响应: {json.dumps(user_articles_result, ensure_ascii=False)}")
        
        if user_articles_result.get('code') != 0:
            print(f"获取用户文章列表失败: {user_articles_result.get('msg')}")
            return False
        
        articles = user_articles_result.get('data', [])
        print(f"成功获取到 {len(articles)} 篇用户文章")
        
    except Exception as e:
        print(f"获取用户文章列表请求失败: {e}")
        return False
    
    # 4. 验证社区文章列表接口
    print("\n4. 验证社区文章列表接口")
    community_articles_url = f'{BASE_URL}/articles/community'
    
    try:
        community_articles_response = requests.get(community_articles_url, headers=headers)
        community_articles_result = community_articles_response.json()
        
        print(f"获取社区文章列表响应: {json.dumps(community_articles_result, ensure_ascii=False)}")
        
        if community_articles_result.get('code') != 0:
            print(f"获取社区文章列表失败: {community_articles_result.get('msg')}")
            return False
        
        community_articles = community_articles_result.get('data', [])
        print(f"成功获取到 {len(community_articles)} 篇社区文章")
        
    except Exception as e:
        print(f"获取社区文章列表请求失败: {e}")
        return False
    
    print("\n所有API接口测试通过！登录后应该能正常显示内容了。")
    print("请在浏览器中访问 http://127.0.0.1:8000/，使用用户名'1'和密码'1'登录查看效果。")
    return True

if __name__ == '__main__':
    success = test_api_fix()
    print(f"\n测试{'成功' if success else '失败'}")