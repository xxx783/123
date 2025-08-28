import pymysql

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

# 检查数据库中的所有表
if __name__ == '__main__':
    try:
        # 建立数据库连接
        connection = pymysql.connect(**DB_CONFIG)
        print("数据库连接成功")
        
        # 查询数据库中的所有表
        with connection.cursor() as cursor:
            # 查看所有表
            sql = "SHOW TABLES"
            cursor.execute(sql)
            tables = cursor.fetchall()
            
            print("\n数据库中的表列表：")
            for table in tables:
                # MySQL返回的表名键名格式为'Tables_in_数据库名'
                table_key = f'Tables_in_{DB_CONFIG["db"]}'
                if table_key in table:
                    print(f"- {table[table_key]}")
                else:
                    # 如果键名格式不同，打印所有键值对
                    print(f"- {table}")
            
            # 检查是否存在包含"usersname-1"的表
            has_usersname_1 = False
            for table in tables:
                if table_key in table and 'usersname-1' in table[table_key]:
                    has_usersname_1 = True
                    print(f"\n找到包含'usersname-1'的表: {table[table_key]}")
                    # 查看该表的结构
                    sql_describe = f"DESCRIBE {table[table_key]}"
                    cursor.execute(sql_describe)
                    structure = cursor.fetchall()
                    
                    print(f"\n{table[table_key]}表结构：")
                    print("+------------+------------------+------+-----+---------+----------------+")
                    print("| Field      | Type             | Null | Key | Default | Extra          |")
                    print("+------------+------------------+------+-----+---------+----------------+")
                    for field in structure:
                        print(f"| {field['Field']:<10} | {field['Type']:<16} | {field['Null']:<4} | {field['Key']:<3} | {field['Default'] if field['Default'] else 'None':<7} | {field['Extra']:<16} |")
                    print("+------------+------------------+------+-----+---------+----------------+")
                    
                    # 查看该表中的数据
                    sql_data = f"SELECT * FROM {table[table_key]} LIMIT 5"
                    cursor.execute(sql_data)
                    data = cursor.fetchall()
                    print(f"\n{table[table_key]}表中数据样例 ({len(data)} 行):")
                    for row in data:
                        print(row)
                    break
            
            if not has_usersname_1:
                print("\n未找到包含'usersname-1'的表")
                
    except Exception as e:
        print(f"发生错误: {e}")
    finally:
        # 确保连接被关闭
        if 'connection' in locals() and connection:
            connection.close()
            print("\n数据库连接已关闭")