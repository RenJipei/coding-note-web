# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'abc123456',
    'database': 'coding_note',
    'charset': 'utf8mb4'
}

SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}?charset={DB_CONFIG['charset']}"

SQLALCHEMY_TRACK_MODIFICATIONS = False
JSON_AS_ASCII = False
