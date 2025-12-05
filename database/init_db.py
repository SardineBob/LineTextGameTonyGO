"""
資料庫初始化腳本
"""
import sqlite3
import os
from pathlib import Path

# 取得專案根目錄
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'tonygo.db')
SCHEMA_PATH = os.path.join(BASE_DIR, 'database', 'schema.sql')


def init_database():
    """初始化資料庫"""

    # 確保資料庫目錄存在
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)

    # 連接資料庫（如果不存在會自動建立）
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # 讀取並執行 schema.sql
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    # 執行所有 SQL 語句
    cursor.executescript(schema_sql)

    conn.commit()
    conn.close()

    print(f"資料庫初始化完成：{DATABASE_PATH}")


if __name__ == "__main__":
    init_database()
