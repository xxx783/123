import pymysql
import bcrypt
import uuid
import datetime

# 数据库配置 - 使用用户提供的Navicat数据库信息
DB_CONFIG = {
    'host': 'localhost',  # 本地数据库主机地址
    'port': 3306,         # 用户提供的端口号
    'user': 'root',       # 默认用户名，用户可以根据实际情况修改
    'password': 'xiaoo',  # 用户提供的密码
    'db': 'usersnamepassword',  # 用户提供的数据库名
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

# 数据库连接函数
def get_db_connection():
    """建立并返回数据库连接"""
    try:
        connection = pymysql.connect(**DB_CONFIG)
        print("数据库连接成功")
        return connection
    except pymysql.MySQLError as e:
        print(f"数据库连接失败: {e}")
        raise

# 查询所有用户
def get_all_users():
    """查询usersname表中的所有用户信息"""
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # 执行查询语句
            sql = "SELECT * FROM usersname"
            cursor.execute(sql)
            users = cursor.fetchall()
            print(f"查询到 {len(users)} 条用户记录")
            return users
    finally:
        # 确保连接被关闭
        if connection:
            connection.close()
            print("数据库连接已关闭")

# 根据用户名查询用户
def get_user_by_username(usersname_value):
    """根据用户名查询特定用户信息"""
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # 执行带参数的查询语句 - 使用正确的列名usersname
            sql = "SELECT * FROM usersname WHERE usersname = %s"
            cursor.execute(sql, (usersname_value,))
            user = cursor.fetchone()
            if user:
                print(f"找到用户: {usersname_value}")
            else:
                print(f"未找到用户: {usersname_value}")
            return user
    finally:
        # 确保连接被关闭
        if connection:
            connection.close()
            print("数据库连接已关闭")

# 添加用户到数据库
def add_user(usersname_value, email, password):
    """向usersname表中添加新用户"""
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # 检查用户是否已存在 - 使用正确的列名usersname
            sql_check = "SELECT * FROM usersname WHERE usersname = %s OR email = %s"
            cursor.execute(sql_check, (usersname_value, email))
            if cursor.fetchone():
                print(f"用户名 {usersname_value} 或邮箱 {email} 已存在")
                return False
            
            # 密码加密
            hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            
            # 插入新用户 - 使用正确的列名usersname，并且只插入表中存在的字段
            sql_insert = """
                INSERT INTO usersname (usersname, email, password)
                VALUES (%s, %s, %s)
            """
            cursor.execute(sql_insert, (
                usersname_value,
                email,
                hashed_password.decode('utf-8')
            ))
            
            # 提交事务
            connection.commit()
            print(f"成功添加用户: {username}")
            return True
    except Exception as e:
        print(f"添加用户失败: {e}")
        if connection:
            connection.rollback()
        return False
    finally:
        # 确保连接被关闭
        if connection:
            connection.close()
            print("数据库连接已关闭")

# 主函数，用于测试数据库连接和查询功能
if __name__ == '__main__':
    # 测试数据库连接
    try:
        # 查询所有用户
        print("===== 查询所有用户 =====")
        all_users = get_all_users()
        for user in all_users:
            # 为了安全，不打印密码
            user_info = {k: v for k, v in user.items() if k != 'password'}
            print(user_info)
        
        # 根据用户名查询用户
        print("\n===== 根据用户名查询用户 =====")
        test_username = '1'  # 使用表中已存在的用户名
        user = get_user_by_username(test_username)
        if user:
            # 为了安全，不打印密码
            user_info = {k: v for k, v in user.items() if k != 'password'}
            print(user_info)
        
        # 可以取消下面的注释来测试添加用户功能
        # print("\n===== 测试添加用户 =====")
        # add_result = add_user('testuser', 'test@example.com', 'testpassword')
        # print(f"添加用户结果: {'成功' if add_result else '失败'}")
        
    except Exception as e:
        print(f"发生错误: {e}")