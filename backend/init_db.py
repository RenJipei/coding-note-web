"""数据库初始化脚本 - 创建数据库和数据表"""
import pymysql
from config import DB_CONFIG

# 先创建数据库
conn = pymysql.connect(
    host=DB_CONFIG['host'],
    port=DB_CONFIG['port'],
    user=DB_CONFIG['user'],
    password=DB_CONFIG['password'],
    charset=DB_CONFIG['charset']
)

try:
    with conn.cursor() as cursor:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"[OK] 数据库 `{DB_CONFIG['database']}` 创建成功")
    conn.commit()
finally:
    conn.close()

# 创建表（通过Flask应用）
print("[INFO] 正在创建数据表，请运行 app.py 来自动创建...")
