import pymysql
from flask import Flask, request, jsonify
import bcrypt

app = Flask(__name__)

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'xiaoo',
    'db': 'usersnamepassword',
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

# 验证用户登录
@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'code': 1, 'msg': '用户名和密码不能为空'})
        
        # 获取数据库连接
        connection = get_db_connection()
        if not connection:
            return jsonify({'code': 1, 'msg': '数据库连接失败'})
        
        try:
            with connection.cursor() as cursor:
                # 遍历usersname表查找匹配的用户名
                sql = "SELECT * FROM usersname WHERE usersname = %s"
                cursor.execute(sql, (username,))
                user = cursor.fetchone()
                
                if not user:
                    return jsonify({'code': 1, 'msg': '用户名不存在'})
                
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
                    return jsonify({'code': 1, 'msg': '密码错误'})
                
                # 提取用户权限
                jurisdiction = user.get('jurisdiction')
                if isinstance(jurisdiction, bytes):
                    jurisdiction = jurisdiction.decode('utf-8')
                
                # 构建返回的用户数据
                user_data = {
                    'id': user.get('id'),
                    'username': username,
                    'email': user.get('email'),
                    'jurisdiction': jurisdiction,
                    'permission': [jurisdiction]  # 兼容前端GlobalData中的IsAdmin函数
                }
                
                return jsonify({'code': 2, 'msg': '登录成功', 'data': user_data})
        finally:
            connection.close()
            
    except Exception as e:
        print(f"登录过程中发生错误: {e}")
        return jsonify({'code': 1, 'msg': '登录失败，请稍后再试'})

# 启动服务器
if __name__ == '__main__':
    print("增强版登录API服务启动在 http://127.0.0.1:8000")
    app.run(host='0.0.0.0', port=8000, debug=True)