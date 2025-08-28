import pymysql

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

try:
    # 建立数据库连接
    connection = pymysql.connect(**DB_CONFIG)
    print("数据库连接成功")
    
    with connection.cursor() as cursor:
        print("当前artcle表结构:")
        cursor.execute('DESCRIBE artcle;')
        current_structure = cursor.fetchall()
        for field in current_structure:
            print(field)
        
        # 检查是否已存在username字段
        has_username = any(field['Field'] == 'username' for field in current_structure)
        
        if not has_username:
            # 添加username字段
            print("\n添加username字段...")
            alter_sql = "ALTER TABLE artcle ADD COLUMN username VARCHAR(50) NOT NULL AFTER id"
            cursor.execute(alter_sql)
            connection.commit()
            print("username字段添加成功")
        else:
            print("\nusername字段已存在")
        
        # 查看更新后的表结构
        print("\n更新后的artcle表结构:")
        cursor.execute('DESCRIBE artcle;')
        updated_structure = cursor.fetchall()
        for field in updated_structure:
            print(field)
    
finally:
    # 确保连接被关闭
    if 'connection' in locals() and connection:
        connection.close()
        print("数据库连接已关闭")