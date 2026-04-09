import mysql.connector
from mysql.connector import Error

try:
    connection = mysql.connector.connect(
        host='localhost',
        database='leave',
        user='root',
        password='442222'
    )

    cursor = connection.cursor()

    # 检查leaves_leavetype表结构
    cursor.execute("DESCRIBE leaves_leavetype")
    columns = cursor.fetchall()
    print("leaves_leavetype表结构:")
    for column in columns:
        print(column)

    # 添加created_at和updated_at字段
    try:
        cursor.execute("ALTER TABLE leaves_leavetype ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP")
        print("成功添加created_at字段")
    except Error as e:
        print(f"添加created_at字段时出错: {e}")

    try:
        cursor.execute("ALTER TABLE leaves_leavetype ADD COLUMN updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP")
        print("成功添加updated_at字段")
    except Error as e:
        print(f"添加updated_at字段时出错: {e}")

    connection.commit()

except Error as e:
    print(f"数据库错误: {e}")
finally:
    if connection.is_connected():
        cursor.close()
        connection.close()
