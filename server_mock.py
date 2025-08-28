from flask import Flask, request, jsonify
from flask_cors import CORS
import bcrypt
import uuid
import datetime
import jwt
import os

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# JWT配置
app.config['SECRET_KEY'] = 'your-secret-key'  # 生产环境中应该使用环境变量

# 模拟数据库（使用内存字典）
MOCK_DB = {
    'users': [],
    'articles': [],
    'comments': [],
    'favorites': [],
    'likes': []
}

# 初始化模拟数据库
def init_mock_db():
    # 检查是否已有用户数据
    if len(MOCK_DB['users']) == 0:
        # 创建默认管理员账户
        hashed_password = bcrypt.hashpw('xiaoo'.encode('utf-8'), bcrypt.gensalt())
        admin_user = {
            'id': str(uuid.uuid4()),
            'username': 'xiaoo',
            'email': 'xiaoo@example.com',
            'password': hashed_password.decode('utf-8'),
            'permission': 'Admin,User',
            'created_at': datetime.datetime.utcnow(),
            'is_enable': True
        }
        MOCK_DB['users'].append(admin_user)
        
    # 添加一些模拟文章数据
    if len(MOCK_DB['articles']) == 0:
        # 假设第一个用户是管理员用户
        admin_user_id = MOCK_DB['users'][0]['id']
        
        mock_articles = [
            {
                'id': str(uuid.uuid4()),
                'user_id': admin_user_id,
                'title': '电影《流浪地球3》观后感',
                'content': '《流浪地球3》是一部非常精彩的科幻电影，特效震撼，剧情紧凑...',
                'created_at': datetime.datetime.utcnow(),
                'updated_at': datetime.datetime.utcnow(),
                'view_count': 0,
                'like_count': 0
            },
            {
                'id': str(uuid.uuid4()),
                'user_id': admin_user_id,
                'title': '《复仇者联盟5》值得期待吗？',
                'content': '作为漫威宇宙的重要作品，《复仇者联盟5》承载了很多粉丝的期望...',
                'created_at': datetime.datetime.utcnow(),
                'updated_at': datetime.datetime.utcnow(),
                'view_count': 0,
                'like_count': 0
            }
        ]
        MOCK_DB['articles'].extend(mock_articles)

# 模拟登录接口
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    # 在模拟数据库中查找用户
    user = next((u for u in MOCK_DB['users'] if u['username'] == username), None)
    
    if not user or not bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
        return jsonify({'code': 1, 'msg': '用户名或密码错误'}), 401
    
    if not user['is_enable']:
        return jsonify({'code': 1, 'msg': '账号已被封禁'}), 401
    
    # 生成JWT令牌
    token = jwt.encode({
        'user_id': user['id'],
        'username': user['username'],
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    # 返回用户信息，但不包含密码
    user_data = {
        'id': user['id'],
        'username': user['username'],
        'email': user['email'],
        'permission': user['permission'].split(','),
        'created_at': user['created_at'].strftime('%Y-%m-%d %H:%M:%S'),
        'is_enable': user['is_enable'],
        'token': token
    }
    
    return jsonify({'code': 2, 'msg': '登录成功', 'data': user_data})

# 模拟注册接口
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    if not username or not email or not password:
        return jsonify({'code': 1, 'msg': '请填写完整信息'}), 400
    
    # 检查用户名是否已存在
    if any(u for u in MOCK_DB['users'] if u['username'] == username):
        return jsonify({'code': 1, 'msg': '用户名已存在'}), 400
    
    # 检查邮箱是否已存在
    if any(u for u in MOCK_DB['users'] if u['email'] == email):
        return jsonify({'code': 1, 'msg': '邮箱已被注册'}), 400
    
    # 密码加密
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    # 创建新用户
    user_id = str(uuid.uuid4())
    new_user = {
        'id': user_id,
        'username': username,
        'email': email,
        'password': hashed_password.decode('utf-8'),
        'permission': 'User',
        'created_at': datetime.datetime.utcnow(),
        'is_enable': True
    }
    MOCK_DB['users'].append(new_user)
    
    return jsonify({'code': 2, 'msg': '注册成功'})

# 模拟获取用户信息接口
@app.route('/api/userinfo/<user_id>', methods=['GET'])
def get_userinfo(user_id):
    # 在模拟数据库中查找用户
    user = next((u for u in MOCK_DB['users'] if u['id'] == user_id), None)
    
    if not user:
        return jsonify({'code': 1, 'msg': '用户不存在'}), 404
    
    # 返回用户信息，但不包含密码
    user_data = {
        'id': user['id'],
        'username': user['username'],
        'email': user['email'],
        'permission': user['permission'].split(','),
        'created_at': user['created_at'].strftime('%Y-%m-%d %H:%M:%S'),
        'is_enable': user['is_enable']
    }
    
    return jsonify({'code': 2, 'msg': '获取成功', 'data': user_data})

# 模拟更新用户信息接口
@app.route('/api/userinfo', methods=['PUT'])
def update_userinfo():
    data = request.json
    user_id = data.get('id')
    username = data.get('username')
    email = data.get('email')
    
    # 在模拟数据库中查找用户
    user = next((u for u in MOCK_DB['users'] if u['id'] == user_id), None)
    
    if not user:
        return jsonify({'code': 1, 'msg': '用户不存在'}), 404
    
    # 检查用户名是否已存在（除了当前用户）
    if username and username != user['username'] and any(u for u in MOCK_DB['users'] if u['username'] == username and u['id'] != user_id):
        return jsonify({'code': 1, 'msg': '用户名已存在'}), 400
    
    # 检查邮箱是否已存在（除了当前用户）
    if email and email != user['email'] and any(u for u in MOCK_DB['users'] if u['email'] == email and u['id'] != user_id):
        return jsonify({'code': 1, 'msg': '邮箱已被注册'}), 400
    
    # 更新用户信息
    if username:
        user['username'] = username
    if email:
        user['email'] = email
    
    return jsonify({'code': 2, 'msg': '更新成功'})

# 模拟获取文章列表接口
@app.route('/api/articles', methods=['GET'])
def get_articles():
    # 复制文章列表
    articles = MOCK_DB['articles'].copy()
    
    # 格式化时间
    for article in articles:
        article['created_at'] = article['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        article['updated_at'] = article['updated_at'].strftime('%Y-%m-%d %H:%M:%S')
    
    return jsonify({'code': 2, 'msg': '获取成功', 'data': articles})

# 模拟获取文章详情接口
@app.route('/api/articles/<article_id>', methods=['GET'])
def get_article_detail(article_id):
    # 在模拟数据库中查找文章
    article = next((a for a in MOCK_DB['articles'] if a['id'] == article_id), None)
    
    if not article:
        return jsonify({'code': 1, 'msg': '文章不存在'}), 404
    
    # 更新浏览量
    article['view_count'] += 1
    
    # 格式化时间
    article_copy = article.copy()
    # 检查created_at是否为datetime对象
    if hasattr(article_copy['created_at'], 'strftime'):
        article_copy['created_at'] = article_copy['created_at'].strftime('%Y-%m-%d %H:%M:%S')
    if hasattr(article_copy['updated_at'], 'strftime'):
        article_copy['updated_at'] = article_copy['updated_at'].strftime('%Y-%m-%d %H:%M:%S')
    
    return jsonify({'code': 2, 'msg': '获取成功', 'data': article_copy})

# 模拟获取用户文章列表接口
@app.route('/api/articles/user/<user_id>', methods=['GET'])
def get_user_articles(user_id):
    # 过滤出指定用户的文章
    user_articles = [a for a in MOCK_DB['articles'] if a['user_id'] == user_id]
    
    # 格式化时间并添加额外字段
    for article in user_articles:
        # 检查created_at是否为datetime对象
        if hasattr(article['created_at'], 'strftime'):
            article['created_at'] = article['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        if hasattr(article['updated_at'], 'strftime'):
            article['updated_at'] = article['updated_at'].strftime('%Y-%m-%d %H:%M:%S')
        # 添加模拟的评论数和点赞数
        article['views'] = article.get('view_count', 0)
        article['comments_count'] = 0  # 模拟数据
        article['likes_count'] = 0    # 模拟数据
    
    # 按创建时间降序排序
    user_articles.sort(key=lambda x: x['created_at'], reverse=True)
    
    return jsonify({'code': 0, 'msg': '获取成功', 'data': user_articles})

# 模拟发布文章接口
@app.route('/api/articles', methods=['POST'])
def create_article():
    data = request.json
    user_id = data.get('user_id')
    title = data.get('title')
    content = data.get('content')
    
    if not user_id or not title or not content:
        return jsonify({'code': 1, 'msg': '请填写完整信息'}), 400
    
    # 检查用户是否存在
    user = next((u for u in MOCK_DB['users'] if u['id'] == user_id), None)
    if not user:
        return jsonify({'code': 1, 'msg': '用户不存在'}), 404
    
    # 创建新文章
    article_id = str(uuid.uuid4())
    new_article = {
        'id': article_id,
        'user_id': user_id,
        'title': title,
        'content': content,
        'created_at': datetime.datetime.utcnow(),
        'updated_at': datetime.datetime.utcnow(),
        'view_count': 0,
        'like_count': 0
    }
    MOCK_DB['articles'].append(new_article)
    
    # 格式化时间
    new_article_copy = new_article.copy()
    # 检查created_at是否为datetime对象
    if hasattr(new_article_copy['created_at'], 'strftime'):
        new_article_copy['created_at'] = new_article_copy['created_at'].strftime('%Y-%m-%d %H:%M:%S')
    if hasattr(new_article_copy['updated_at'], 'strftime'):
        new_article_copy['updated_at'] = new_article_copy['updated_at'].strftime('%Y-%m-%d %H:%M:%S')
    
    return jsonify({'code': 2, 'msg': '发布成功', 'data': new_article_copy})

# 模拟获取社区文章列表接口
@app.route('/api/articles/community', methods=['GET'])
def get_community_articles():
    # 复制文章列表
    articles = MOCK_DB['articles'].copy()
    
    # 格式化时间并添加额外字段
    for article in articles:
        # 检查created_at是否为datetime对象
        if hasattr(article['created_at'], 'strftime'):
            article['created_at'] = article['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        if hasattr(article['updated_at'], 'strftime'):
            article['updated_at'] = article['updated_at'].strftime('%Y-%m-%d %H:%M:%S')
        # 添加模拟的评论数和点赞数
        article['views'] = article.get('view_count', 0)
        article['comments_count'] = 0  # 模拟数据
        article['likes_count'] = 0    # 模拟数据
        
        # 获取作者信息
        author = next((u for u in MOCK_DB['users'] if u['id'] == article['user_id']), None)
        if author:
            article['author'] = {
                'id': author['id'],
                'username': author['username']
            }
    
    # 按创建时间降序排序
    articles.sort(key=lambda x: x['created_at'], reverse=True)
    
    return jsonify({'code': 0, 'msg': '获取成功', 'data': articles})

# 模拟获取用户收藏列表接口
@app.route('/api/favorites/user/<user_id>', methods=['GET'])
def get_user_favorites(user_id):
    # 检查用户是否存在
    user = next((u for u in MOCK_DB['users'] if u['id'] == user_id), None)
    if not user:
        return jsonify({'code': 1, 'msg': '用户不存在'}), 404
    
    # 模拟收藏数据
    # 在实际场景中，这里应该从MOCK_DB['favorites']中查询
    # 但为了简化，我们返回一些模拟数据
    favorites = []
    
    # 为了展示效果，我们可以返回几篇文章作为收藏
    if MOCK_DB['articles']:
        # 最多返回3篇文章作为收藏
        for article in MOCK_DB['articles'][:3]:
            article_copy = article.copy()
            # 检查created_at是否为datetime对象
            if hasattr(article_copy['created_at'], 'strftime'):
                article_copy['created_at'] = article_copy['created_at'].strftime('%Y-%m-%d %H:%M:%S')
            if hasattr(article_copy['updated_at'], 'strftime'):
                article_copy['updated_at'] = article_copy['updated_at'].strftime('%Y-%m-%d %H:%M:%S')
            
            # 获取作者信息
            author = next((u for u in MOCK_DB['users'] if u['id'] == article['user_id']), None)
            if author:
                article_copy['author'] = {
                    'id': author['id'],
                    'username': author['username']
                }
            
            favorites.append(article_copy)
    
    return jsonify({'code': 2, 'msg': '获取成功', 'data': favorites})

if __name__ == '__main__':
    # 初始化模拟数据库
    init_mock_db()
    # 启动服务器
    print("模拟服务器已启动，使用内存数据库，不依赖MySQL")
    print("默认管理员账户: 用户名=xiaoo, 密码=xiaoo")
    print("请在前端使用 http://127.0.0.1:8000/ 作为API地址")
    app.run(host='0.0.0.0', port=8000, debug=True)