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

# 检查名为'1'的表
if __name__ == '__main__':
    try:
        # 建立数据库连接
        connection = pymysql.connect(**DB_CONFIG)
        print("数据库连接成功")
        
        # 查询数据库中的所有表，确认是否存在名为'1'的表
        with connection.cursor() as cursor:
            # 查看所有表
            sql_show_tables = "SHOW TABLES"
            cursor.execute(sql_show_tables)
            tables = cursor.fetchall()
            
            table_key = f'Tables_in_{DB_CONFIG["db"]}'
            table_exists = False
            
            print("\n数据库中的表列表：")
            for table in tables:
                if table_key in table:
                    table_name = table[table_key]
                    print(f"- {table_name}")
                    if table_name == '1':
                        table_exists = True
                else:
                    print(f"- {table}")
            
            # 如果存在名为'1'的表，查看其结构和内容
            if table_exists:
                print("\n找到名为'1'的表")
                
                # 查看表结构
                sql_describe = "DESCRIBE `1`"  # 使用反引号包裹表名，因为表名是数字
                cursor.execute(sql_describe)
                structure = cursor.fetchall()
                
                print("\n'1'表结构：")
                print("+------------+------------------+------+-----+---------+----------------+")
                print("| Field      | Type             | Null | Key | Default | Extra          |")
                print("+------------+------------------+------+-----+---------+----------------+")
                for field in structure:
                    print(f"| {field['Field']:<10} | {field['Type']:<16} | {field['Null']:<4} | {field['Key']:<3} | {field['Default'] if field['Default'] else 'None':<7} | {field['Extra']:<16} |")
                print("+------------+------------------+------+-----+---------+----------------+")
                
                # 查看表中的数据
                sql_data = "SELECT * FROM `1` LIMIT 10"  # 使用反引号包裹表名
                cursor.execute(sql_data)
                data = cursor.fetchall()
                print(f"\n'1'表中数据样例 ({len(data)} 行):")
                for row in data:
                    print(row)
            else:
                print("\n未找到名为'1'的表")
                
    except Exception as e:
        print(f"发生错误: {e}")
    finally:
        # 确保连接被关闭
        if 'connection' in locals() and connection:
            connection.close()
            print("\n数据库连接已关闭")