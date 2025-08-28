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
        # 查看所有表
        cursor.execute('SHOW TABLES;')
        tables = cursor.fetchall()
        print('数据库中的表:')
        for table in tables:
            print(table)
        
        # 尝试查看artcle表结构
        try:
            cursor.execute('DESCRIBE artcle;')
            artcle_structure = cursor.fetchall()
            print('\nartcle表结构:')
            for field in artcle_structure:
                print(field)
        except Exception as e:
            print(f'\nartcle表不存在或无法访问: {e}')
    
finally:
    # 确保连接被关闭
    if 'connection' in locals() and connection:
        connection.close()
        print("数据库连接已关闭")