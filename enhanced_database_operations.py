import pymysql
import bcrypt
import datetime

# 数据库配置 - 使用用户提供的Navicat数据库信息
DB_CONFIG = {
    'host': 'localhost',  # 本地数据库主机地址
    'port': 3306,         # 用户提供的端口号
    'user': 'root',       # 默认用户名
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
def add_user(usersname_value, email, password, jurisdiction='user'):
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
            
            # 插入新用户 - 包含所有表中存在的字段
            sql_insert = """
                INSERT INTO usersname (usersname, email, password, jurisdiction)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(sql_insert, (
                usersname_value,
                email,
                hashed_password.decode('utf-8'),
                jurisdiction
            ))
            
            # 提交事务
            connection.commit()
            print(f"成功添加用户: {usersname_value}")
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

# 更新用户信息
def update_user(usersname_value, **kwargs):
    """更新用户信息"""
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # 检查用户是否存在
            existing_user = get_user_by_username(usersname_value)
            if not existing_user:
                print(f"用户 {usersname_value} 不存在")
                return False
            
            # 构建更新语句
            update_fields = []
            update_values = []
            
            # 处理密码更新
            if 'password' in kwargs:
                hashed_password = bcrypt.hashpw(kwargs['password'].encode('utf-8'), bcrypt.gensalt())
                update_fields.append("password = %s")
                update_values.append(hashed_password.decode('utf-8'))
            
            # 处理其他字段更新
            for key, value in kwargs.items():
                if key != 'password' and key in ['email', 'jurisdiction']:
                    update_fields.append(f"{key} = %s")
                    update_values.append(value)
            
            if not update_fields:
                print("没有需要更新的字段")
                return True
            
            # 添加用户名作为where条件
            update_values.append(usersname_value)
            
            # 执行更新
            sql_update = f"UPDATE usersname SET {', '.join(update_fields)} WHERE usersname = %s"
            cursor.execute(sql_update, update_values)
            
            # 提交事务
            connection.commit()
            print(f"成功更新用户: {usersname_value}")
            return True
    except Exception as e:
        print(f"更新用户失败: {e}")
        if connection:
            connection.rollback()
        return False
    finally:
        # 确保连接被关闭
        if connection:
            connection.close()
            print("数据库连接已关闭")

# 删除用户
def delete_user(usersname_value):
    """从数据库中删除用户"""
    connection = None
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # 检查用户是否存在
            existing_user = get_user_by_username(usersname_value)
            if not existing_user:
                print(f"用户 {usersname_value} 不存在")
                return False
            
            # 执行删除
            sql_delete = "DELETE FROM usersname WHERE usersname = %s"
            cursor.execute(sql_delete, (usersname_value,))
            
            # 提交事务
            connection.commit()
            print(f"成功删除用户: {usersname_value}")
            return True
    except Exception as e:
        print(f"删除用户失败: {e}")
        if connection:
            connection.rollback()
        return False
    finally:
        # 确保连接被关闭
        if connection:
            connection.close()
            print("数据库连接已关闭")

# 用户登录验证
def verify_user(usersname_value, password):
    """验证用户登录信息"""
    user = get_user_by_username(usersname_value)
    if not user:
        return None, "用户不存在"
    
    # 验证密码 - 支持明文密码和bcrypt哈希密码
    stored_password = user['password']
    try:
        # 尝试使用bcrypt验证
        if bcrypt.checkpw(password.encode('utf-8'), stored_password.encode('utf-8')):
            # 返回用户信息（不包含密码）
            user_info = {k: v for k, v in user.items() if k != 'password'}
            return user_info, "登录成功"
    except ValueError:
        # 如果是无效的salt格式（可能是明文密码），直接比较
        if stored_password == password:
            # 返回用户信息（不包含密码）
            user_info = {k: v for k, v in user.items() if k != 'password'}
            return user_info, "登录成功（明文密码）"
    
    return None, "密码错误"

# 主函数，用于测试数据库操作功能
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
        
        # 用户登录验证示例
        print("\n===== 用户登录验证 =====")
        # 假设已知密码是'1'
        user_info, message = verify_user('1', '1')
        print(f"登录结果: {message}")
        if user_info:
            print(f"用户信息: {user_info}")
        
        # 以下是可选择的测试功能，取消注释即可使用
        # 添加用户示例
        # print("\n===== 添加用户 =====")
        # add_result = add_user('testuser', 'test@example.com', 'testpassword', 'admin')
        # print(f"添加用户结果: {'成功' if add_result else '失败'}")
        
        # 更新用户示例
        # print("\n===== 更新用户 =====")
        # update_result = update_user('testuser', email='newemail@example.com')
        # print(f"更新用户结果: {'成功' if update_result else '失败'}")
        
        # 删除用户示例
        # print("\n===== 删除用户 =====")
        # delete_result = delete_user('testuser')
        # print(f"删除用户结果: {'成功' if delete_result else '失败'}")
        
    except Exception as e:
        print(f"发生错误: {e}")