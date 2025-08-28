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
    'article': '这是一篇测试文章，用于验证发布功能是否正常工作。'
}

def test_article_publishing():
    print("开始测试文章发布功能...")
    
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
        print(f"登录成功，获取到令牌，用户名: {username}")
        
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
    
    # 3. 验证文章是否存在
    print("\n3. 验证文章是否存在")
    article_detail_url = f'{BASE_URL}/articles/{article_id}'
    
    try:
        detail_response = requests.get(article_detail_url)
        detail_result = detail_response.json()
        
        print(f"获取文章详情响应: {json.dumps(detail_result, ensure_ascii=False)}")
        
        if detail_result.get('code') != 2:
            print(f"获取文章详情失败: {detail_result.get('msg')}")
            return False
        
        # 验证文章内容和用户名是否正确
        article_data = detail_result['data']
        if article_data['username'] != username:
            print(f"用户名不匹配: 期望 {username}, 实际 {article_data['username']}")
            return False
        
        if article_data['article'] != TEST_ARTICLE['article']:
            print(f"文章内容不匹配")
            return False
        
        print("文章验证成功！")
        
    except Exception as e:
        print(f"获取文章详情请求失败: {e}")
        return False
    
    # 4. 获取文章列表，验证新发布的文章是否在列表中
    print("\n4. 获取文章列表")
    try:
        list_response = requests.get(articles_url)
        list_result = list_response.json()
        
        if list_result.get('code') != 2:
            print(f"获取文章列表失败: {list_result.get('msg')}")
            return False
        
        articles = list_result['data']
        print(f"获取到 {len(articles)} 篇文章")
        
        # 查找新发布的文章
        found = False
        for article in articles:
            if article['id'] == article_id:
                found = True
                break
        
        if not found:
            print("新发布的文章不在列表中")
            return False
        
        print("新发布的文章在列表中，验证成功！")
        
    except Exception as e:
        print(f"获取文章列表请求失败: {e}")
        return False
    
    return True

if __name__ == '__main__':
    print("======== 文章发布功能测试 ========")
    success = test_article_publishing()
    print("\n" + "="*30)
    print(f"测试结果: {'成功' if success else '失败'}")
    print("="*30)