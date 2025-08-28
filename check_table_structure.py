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

# 检查表结构
if __name__ == '__main__':
    try:
        # 建立数据库连接
        connection = pymysql.connect(**DB_CONFIG)
        print("数据库连接成功")
        
        # 查询表结构
        with connection.cursor() as cursor:
            # 查看表结构
            sql = "DESCRIBE usersname"
            cursor.execute(sql)
            table_structure = cursor.fetchall()
            
            print("\nusersname表结构：")
            print("+------------+------------------+------+-----+---------+----------------+")
            print("| Field      | Type             | Null | Key | Default | Extra          |")
            print("+------------+------------------+------+-----+---------+----------------+")
            for field in table_structure:
                print(f"| {field['Field']:<10} | {field['Type']:<16} | {field['Null']:<4} | {field['Key']:<3} | {field['Default'] if field['Default'] else 'None':<7} | {field['Extra']:<16} |")
            print("+------------+------------------+------+-----+---------+----------------+")
            
            # 查看表中前几行数据（如果有）
            sql = "SELECT * FROM usersname LIMIT 5"
            cursor.execute(sql)
            sample_data = cursor.fetchall()
            
            print(f"\n表中数据样例 ({len(sample_data)} 行):")
            for row in sample_data:
                print(row)
                
    except Exception as e:
        print(f"发生错误: {e}")
    finally:
        # 确保连接被关闭
        if 'connection' in locals() and connection:
            connection.close()
            print("\n数据库连接已关闭")