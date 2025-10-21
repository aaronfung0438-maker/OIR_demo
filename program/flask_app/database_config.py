#!/usr/bin/env python3
"""
OIR P12 數據庫配置模組
管理 SQL Server 2022 連接配置和連接池
"""

import pyodbc
import logging
from typing import Optional
from contextlib import contextmanager

# 配置日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseConfig:
    """數據庫配置類"""
    
    # SQL Server 連接配置 - 請設置您的實際數據庫資訊
    SERVER = 'YOUR_SERVER_NAME'  # 例如: 'localhost' 或 'your-server.com'
    DATABASE = 'YOUR_DATABASE_NAME'  # 例如: 'oir_system'
    DRIVER = 'ODBC Driver 17 for SQL Server'
    USERNAME = 'YOUR_USERNAME'  # 例如: 'your_db_user'
    PASSWORD = 'YOUR_PASSWORD'  # 請設置您的實際密碼
    
    # 連接字串模板 - 使用 SQL 認證
    CONNECTION_STRING = f"""
        DRIVER={{{DRIVER}}};
        SERVER={SERVER};
        DATABASE={DATABASE};
        UID={USERNAME};
        PWD={PASSWORD};
        Encrypt=yes;
        TrustServerCertificate=yes;
    """
    
    # 連接池配置
    CONNECTION_TIMEOUT = 30
    COMMAND_TIMEOUT = 30
    
    @classmethod
    def get_connection_string(cls) -> str:
        """獲取連接字串"""
        return cls.CONNECTION_STRING
    
    @classmethod
    def test_connection(cls) -> bool:
        """測試數據庫連接"""
        try:
            with pyodbc.connect(cls.CONNECTION_STRING, timeout=cls.CONNECTION_TIMEOUT) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                cursor.fetchone()
                logger.info("✅ 數據庫連接測試成功")
                return True
        except Exception as e:
            logger.error(f"❌ 數據庫連接測試失敗: {e}")
            return False

class DatabaseManager:
    """數據庫管理器"""
    
    def __init__(self):
        self.config = DatabaseConfig()
        
    @contextmanager
    def get_connection(self):
        """獲取數據庫連接（上下文管理器）"""
        conn = None
        try:
            conn = pyodbc.connect(
                self.config.CONNECTION_STRING, 
                timeout=self.config.CONNECTION_TIMEOUT
            )
            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"數據庫連接錯誤: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    @contextmanager 
    def get_cursor(self):
        """獲取數據庫游標（上下文管理器）"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                yield cursor
                conn.commit()
            except Exception as e:
                conn.rollback()
                logger.error(f"數據庫操作錯誤: {e}")
                raise
            finally:
                cursor.close()
    
    def execute_query(self, query: str, params: tuple = None) -> list:
        """執行查詢並返回結果"""
        with self.get_cursor() as cursor:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            return cursor.fetchall()
    
    def execute_non_query(self, query: str, params: tuple = None) -> int:
        """執行非查詢SQL（INSERT/UPDATE/DELETE）"""
        with self.get_cursor() as cursor:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            return cursor.rowcount

# 全局數據庫管理器實例
db_manager = DatabaseManager()

# 便捷函數
def get_db_connection():
    """獲取數據庫連接（便捷函數）"""
    return db_manager.get_connection()

def get_db_cursor():
    """獲取數據庫游標（便捷函數）"""
    return db_manager.get_cursor()

def execute_query(query: str, params: tuple = None) -> list:
    """執行查詢（便捷函數）"""
    return db_manager.execute_query(query, params)

def execute_non_query(query: str, params: tuple = None) -> int:
    """執行非查詢操作（便捷函數）"""
    return db_manager.execute_non_query(query, params)

# 測試函數
if __name__ == "__main__":
    print("🔧 測試數據庫配置...")
    
    # 測試連接
    if DatabaseConfig.test_connection():
        print("✅ 數據庫配置正確")
        
        # 測試查詢
        try:
            results = execute_query("SELECT COUNT(*) as table_count FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE'")
            table_count = results[0].table_count
            print(f"📊 資料庫中有 {table_count} 個表格")
            
            # 測試 standards 表
            standards = execute_query("SELECT COUNT(*) as count FROM standards")
            standards_count = standards[0].count
            print(f"📋 standards 表有 {standards_count} 筆記錄")
            
        except Exception as e:
            print(f"❌ 查詢測試失敗: {e}")
    else:
        print("❌ 數據庫配置有問題")
