from flask import Flask, request, jsonify, send_from_directory, make_response
from flask_cors import CORS
import bcrypt
import uuid
import datetime
import jwt
import os
import pymysql
import json
from pathlib import Path

app = Flask(__name__, static_folder='dist')
CORS(app, resources={r"/*": {"origins": "*"}})  # 允许所有来源的跨域请求

# 配置
app.config['SECRET_KEY'] = 'your-secret-key-here'  # 生产环境中应该使用环境变量

# 数据库配置 - 使用与项目其他部分一致的配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'xiaoo',  # 使用项目中其他文件一致的密码
    'db': 'usersnamepassword',  # 使用项目中其他文件一致的数据库名
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

# 获取数据库连接
def get_db_connection():
    try:
        connection = pymysql.connect(**DB_CONFIG)
        return connection
    except pymysql.MySQLError as e:
        print(f"数据库连接失败: {e}")
        return None

# 验证JWT令牌
def verify_token(token):
    try:
        data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        return data
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

# 登录接口（从实际数据库验证）
@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'code': 1, 'msg': '用户名和密码不能为空'}), 400
        
        # 获取数据库连接
        connection = get_db_connection()
        if not connection:
            return jsonify({'code': 1, 'msg': '数据库连接失败'}), 500
        
        try:
            with connection.cursor() as cursor:
                # 遍历usersname表查找匹配的用户名
                sql = "SELECT * FROM usersname WHERE usersname = %s"
                cursor.execute(sql, (username,))
                user = cursor.fetchone()
                
                if not user:
                    return jsonify({'code': 1, 'msg': '用户名不存在'}), 401
                
                # 提取数据库中的密码
                db_password = user.get('password')
                
                # 验证密码（支持明文和bcrypt哈希）
                password_match = False
                
                try:
                    # 尝试使用bcrypt验证
                    if isinstance(db_password, bytes):
                        password_match = bcrypt.checkpw(password.encode('utf-8'), db_password)
                    else:
                        password_match = bcrypt.checkpw(password.encode('utf-8'), db_password.encode('utf-8'))
                except ValueError:
                    # 如果不是bcrypt哈希，则进行明文比较
                    if isinstance(db_password, bytes):
                        password_match = (password.encode('utf-8') == db_password)
                    else:
                        password_match = (password == db_password)
                
                if not password_match:
                    return jsonify({'code': 1, 'msg': '密码错误'}), 401
                
                # 提取用户权限
                jurisdiction = user.get('jurisdiction')
                if isinstance(jurisdiction, bytes):
                    jurisdiction = jurisdiction.decode('utf-8')
                
                # 生成JWT令牌
                token = jwt.encode({
                    'user_id': str(user.get('id', 1)),  # 默认用户ID为1
                    'username': username,
                    'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
                }, app.config['SECRET_KEY'], algorithm='HS256')
                
                # 构建返回的用户数据
                user_data = {
                    'id': str(user.get('id', 1)),
                    'username': username,
                    'email': user.get('email'),
                    'jurisdiction': jurisdiction,
                    'permission': [jurisdiction] if jurisdiction else ['User'],
                    'is_enable': True,
                    'token': token
                }
                
                return jsonify({'code': 0, 'msg': '登录成功', 'data': user_data})
        finally:
            connection.close()
            
    except Exception as e:
        print(f"登录过程中发生错误: {e}")
        return jsonify({'code': 1, 'msg': '登录失败，请稍后再试'}), 500

# 注册接口
@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.json
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        
        if not username or not email or not password:
            return jsonify({'code': 1, 'msg': '请填写完整信息'}), 400
        
        # 获取数据库连接
        connection = get_db_connection()
        if not connection:
            return jsonify({'code': 1, 'msg': '数据库连接失败'}), 500
        
        try:
            with connection.cursor() as cursor:
                # 检查用户名是否已存在
                check_sql = "SELECT * FROM usersname WHERE usersname = %s"
                cursor.execute(check_sql, (username,))
                if cursor.fetchone():
                    return jsonify({'code': 1, 'msg': '用户名已存在'}), 400
                
                # 检查邮箱是否已存在
                check_email_sql = "SELECT * FROM usersname WHERE email = %s"
                cursor.execute(check_email_sql, (email,))
                if cursor.fetchone():
                    return jsonify({'code': 1, 'msg': '邮箱已被注册'}), 400
                
                # 密码加密
                hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
                
                # 插入新用户
                insert_sql = "INSERT INTO usersname (usersname, email, password, jurisdiction) VALUES (%s, %s, %s, %s)"
                cursor.execute(insert_sql, (username, email, hashed_password, 'User'))
                connection.commit()
                
                return jsonify({'code': 0, 'msg': '注册成功'})
        finally:
            connection.close()
            
    except Exception as e:
        print(f"注册过程中发生错误: {e}")
        return jsonify({'code': 1, 'msg': '注册失败，请稍后再试'}), 500

# 获取用户信息接口
@app.route('/api/userinfo/<user_id>', methods=['GET'])
def get_userinfo(user_id):
    try:
        # 获取数据库连接
        connection = get_db_connection()
        if not connection:
            return jsonify({'code': 1, 'msg': '数据库连接失败'}), 500
        
        try:
            with connection.cursor() as cursor:
                # 查询用户信息
                sql = "SELECT * FROM usersname WHERE id = %s"
                cursor.execute(sql, (user_id,))
                user = cursor.fetchone()
                
                if not user:
                    return jsonify({'code': 1, 'msg': '用户不存在'}), 404
                
                # 提取用户权限
                jurisdiction = user.get('jurisdiction')
                if isinstance(jurisdiction, bytes):
                    jurisdiction = jurisdiction.decode('utf-8')
                
                # 返回用户信息，但不包含密码
                user_data = {
                    'id': str(user.get('id')),
                    'username': user.get('usersname'),
                    'email': user.get('email'),
                    'permission': [jurisdiction] if jurisdiction else ['User'],
                    'is_enable': True
                }
                
                return jsonify({'code': 0, 'msg': '获取成功', 'data': user_data})
        finally:
            connection.close()
            
    except Exception as e:
        print(f"获取用户信息过程中发生错误: {e}")
        return jsonify({'code': 1, 'msg': '获取失败，请稍后再试'}), 500

# 获取文章列表接口
@app.route('/api/articles', methods=['GET'])
def get_articles():
    try:
        # 获取数据库连接
        connection = get_db_connection()
        if not connection:
            return jsonify({'code': 1, 'msg': '数据库连接失败'}), 500
        
        try:
            with connection.cursor() as cursor:
                # 查询所有文章
                sql = "SELECT id, username, article FROM artcle ORDER BY id DESC"
                cursor.execute(sql)
                articles = cursor.fetchall()
                
                # 转换为前端需要的格式
                articles_data = []
                for article in articles:
                    articles_data.append({
                        'id': str(article['id']),
                        'username': article['username'],
                        'article': article['article']
                    })
                
                return jsonify({'code': 0, 'msg': '获取成功', 'data': articles_data})
        finally:
            connection.close()
    except Exception as e:
        print(f"获取文章列表失败: {e}")
        return jsonify({'code': 1, 'msg': '获取失败，请稍后再试'}), 500

# 发布文章接口
@app.route('/api/articles', methods=['POST'])
def create_article():
    try:
        # 获取JWT令牌
        token = request.headers.get('Authorization')
        if not token or not token.startswith('Bearer '):
            return jsonify({'code': 1, 'msg': '未提供有效令牌'}), 401
        
        token = token.split(' ')[1]
        user_data = verify_token(token)
        if not user_data:
            return jsonify({'code': 1, 'msg': '令牌无效或已过期'}), 401
        
        # 获取文章数据
        data = request.json
        article_content = data.get('article')
        
        if not article_content or len(article_content.strip()) == 0:
            return jsonify({'code': 1, 'msg': '文章内容不能为空'}), 400
        
        # 获取数据库连接
        connection = get_db_connection()
        if not connection:
            return jsonify({'code': 1, 'msg': '数据库连接失败'}), 500
        
        try:
            with connection.cursor() as cursor:
                # 插入文章到数据库
                sql = "INSERT INTO artcle (username, article) VALUES (%s, %s)"
                cursor.execute(sql, (user_data['username'], article_content))
                connection.commit()
                
                # 获取插入的文章ID
                article_id = cursor.lastrowid
                
                return jsonify({'code': 0, 'msg': '发布成功', 'data': {'id': str(article_id)}})
        finally:
            connection.close()
    except Exception as e:
        print(f"发布文章失败: {e}")
        return jsonify({'code': 1, 'msg': '发布失败，请稍后再试'}), 500

# 获取文章详情接口
@app.route('/api/articles/<article_id>', methods=['GET'])
def get_article_detail(article_id):
    try:
        # 获取数据库连接
        connection = get_db_connection()
        if not connection:
            return jsonify({'code': 1, 'msg': '数据库连接失败'}), 500
        
        try:
            with connection.cursor() as cursor:
                # 查询文章详情
                sql = "SELECT id, username, article FROM artcle WHERE id = %s"
                cursor.execute(sql, (article_id,))
                article = cursor.fetchone()
                
                if not article:
                    return jsonify({'code': 1, 'msg': '文章不存在'}), 404
                
                # 转换为前端需要的格式
                article_data = {
                    'id': str(article['id']),
                    'username': article['username'],
                    'article': article['article']
                }
                
                return jsonify({'code': 0, 'msg': '获取成功', 'data': article_data})
        finally:
            connection.close()
    except Exception as e:
        print(f"获取文章详情失败: {e}")
        return jsonify({'code': 1, 'msg': '获取失败，请稍后再试'}), 500

# 获取用户文章列表接口
@app.route('/api/articles/user/<user_id>', methods=['GET'])
def get_user_articles(user_id):
    try:
        # 获取数据库连接
        connection = get_db_connection()
        if not connection:
            return jsonify({'code': 1, 'msg': '数据库连接失败'}), 500
        
        try:
            with connection.cursor() as cursor:
                # 查询指定用户的文章
                sql = "SELECT id, username, article FROM artcle WHERE username = %s ORDER BY id DESC"
                cursor.execute(sql, (user_id,))
                articles = cursor.fetchall()
                
                # 转换为前端需要的格式
                articles_data = []
                for article in articles:
                    articles_data.append({
                        'id': str(article['id']),
                        'username': article['username'],
                        'title': '文章标题',  # 由于表结构限制，使用固定标题
                        'content': article['article'],
                        'article': article['article'],  # 保持兼容性
                        'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'updated_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'views': 0,  # 模拟浏览量
                        'comments_count': 0,  # 模拟评论数
                        'likes_count': 0  # 模拟点赞数
                    })
                
                return jsonify({'code': 0, 'msg': '获取成功', 'data': articles_data})
        finally:
            connection.close()
    except Exception as e:
        print(f"获取用户文章列表失败: {e}")
        return jsonify({'code': 1, 'msg': '获取失败，请稍后再试'}), 500

# 获取社区文章列表接口
@app.route('/api/articles/community', methods=['GET'])
def get_community_articles():
    # 复用get_articles函数，但返回前端期望的格式
    try:
        # 获取数据库连接
        connection = get_db_connection()
        if not connection:
            return jsonify({'code': 0, 'msg': '获取成功', 'data': []})
        
        try:
            with connection.cursor() as cursor:
                # 查询所有文章
                sql = "SELECT id, username, article FROM artcle ORDER BY id DESC"
                cursor.execute(sql)
                articles = cursor.fetchall()
                
                # 转换为前端需要的格式
                articles_data = []
                for article in articles:
                    articles_data.append({
                        'id': str(article['id']),
                        'username': article['username'],
                        'author_name': article['username'],
                        'title': '文章标题',  # 由于表结构限制，使用固定标题
                        'content': article['article'],
                        'article': article['article'],  # 保持兼容性
                        'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'updated_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'views': 0,  # 模拟浏览量
                        'comments_count': 0,  # 模拟评论数
                        'likes_count': 0,  # 模拟点赞数
                        'author': {
                            'id': article['username'],  # 使用用户名作为ID
                            'username': article['username']
                        }
                    })
                
                return jsonify({'code': 0, 'msg': '获取成功', 'data': articles_data})
        finally:
            connection.close()
    except Exception as e:
        print(f"获取社区文章列表失败: {e}")
        return jsonify({'code': 0, 'msg': '获取成功', 'data': []})

# 删除文章接口
@app.route('/api/articles/<article_id>', methods=['DELETE'])
def delete_article(article_id):
    try:
        # 获取JWT令牌
        token = request.headers.get('Authorization')
        if not token or not token.startswith('Bearer '):
            return jsonify({'code': 1, 'msg': '未提供有效令牌'}), 401
        
        token = token.split(' ')[1]
        user_data = verify_token(token)
        if not user_data:
            return jsonify({'code': 1, 'msg': '令牌无效或已过期'}), 401
        
        # 获取数据库连接
        connection = get_db_connection()
        if not connection:
            return jsonify({'code': 1, 'msg': '数据库连接失败'}), 500
        
        try:
            with connection.cursor() as cursor:
                # 检查文章是否存在并属于当前用户
                sql = "SELECT * FROM artcle WHERE id = %s AND username = %s"
                cursor.execute(sql, (article_id, user_data['username']))
                article = cursor.fetchone()
                
                if not article:
                    return jsonify({'code': 1, 'msg': '文章不存在或没有权限删除'}), 404
                
                # 删除文章
                delete_sql = "DELETE FROM artcle WHERE id = %s"
                cursor.execute(delete_sql, (article_id,))
                connection.commit()
                
                return jsonify({'code': 0, 'msg': '删除成功'})
        finally:
            connection.close()
    except Exception as e:
        print(f"删除文章失败: {e}")
        return jsonify({'code': 1, 'msg': '删除失败，请稍后再试'}), 500

# 静态文件服务 - 提供前端页面
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    dist_dir = Path(__file__).parent / 'dist'
    if path != '' and (dist_dir / path).exists():
        return send_from_directory(str(dist_dir), path)
    else:
        # 检查index.html是否存在
        if (dist_dir / 'index.html').exists():
            return send_from_directory(str(dist_dir), 'index.html')
        else:
            return jsonify({'code': 1, 'msg': '前端页面未找到，请先构建项目'}), 404

# 根URL重定向到前端页面
@app.route('/api', methods=['GET'])
def api_root():
    return jsonify({'code': 0, 'msg': 'API服务器运行中', 'version': '1.0'})

# 检查并设置artcle表的id字段为自增
if __name__ == '__main__':
    # 检查并设置id为自增
    try:
        connection = get_db_connection()
        if connection:
            try:
                with connection.cursor() as cursor:
                    # 检查id字段是否为自增
                    cursor.execute("SHOW COLUMNS FROM artcle LIKE 'id'")
                    id_column = cursor.fetchone()
                    
                    # 如果id不是自增，修改为自增
                    if id_column and 'auto_increment' not in id_column['Extra'].lower():
                        print("设置artcle表的id字段为自增...")
                        # 由于MySQL限制，需要先删除主键再重建
                        cursor.execute("ALTER TABLE artcle DROP PRIMARY KEY")
                        cursor.execute("ALTER TABLE artcle MODIFY COLUMN id INT AUTO_INCREMENT PRIMARY KEY")
                        connection.commit()
                        print("id字段已设置为自增")
                    else:
                        print("artcle表的id字段已经是自增主键")
            finally:
                connection.close()
    except Exception as e:
        print(f"设置id自增失败: {e}")
    
    print("集成服务器启动在 http://127.0.0.1:8000")
    print("API端点: /api/login, /api/register, /api/articles, /api/userinfo")
    print("静态文件服务: http://127.0.0.1:8000/")
    
    # 启动服务器
    app.run(host='0.0.0.0', port=8000, debug=True)