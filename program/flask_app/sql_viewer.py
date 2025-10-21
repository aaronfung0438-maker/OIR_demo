#!/usr/bin/env python3
"""
SQL Server 數據檢查工具
提供圖形化界面來檢查 SQL Server 2022 的所有表格和數據
無需使用 SSMS 或 SQLCMD
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os
import sys
from typing import Dict, List, Optional
from database_config import execute_query, get_db_cursor
import logging

# 配置日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SQLServerViewer:
    """SQL Server 數據檢視器"""
    
    def __init__(self):
        """初始化檢視器"""
        logger.info("🔧 初始化 SQL Server 數據檢視器")
        self.db_name = "OIR_P12_Database"
    
    def get_database_info(self):
        """獲取數據庫基本信息"""
        print("=" * 80)
        print("🗄️  SQL SERVER 數據庫信息")
        print("=" * 80)
        
        try:
            # 數據庫版本
            version_query = "SELECT @@VERSION"
            version_result = execute_query(version_query)
            version = version_result[0][0].split('\n')[0]
            print(f"📋 版本: {version}")
            
            # 當前數據庫
            db_query = "SELECT DB_NAME()"
            db_result = execute_query(db_query)
            print(f"🗄️  當前數據庫: {db_result[0][0]}")
            
            # 數據庫大小
            size_query = """
                SELECT 
                    DB_NAME() AS DatabaseName,
                    SUM(size * 8.0 / 1024) AS SizeMB
                FROM sys.master_files
                WHERE database_id = DB_ID()
            """
            size_result = execute_query(size_query)
            size_mb = round(size_result[0][1], 2)
            print(f"💾 數據庫大小: {size_mb} MB")
            
            print("=" * 80)
            
        except Exception as e:
            logger.error(f"❌ 獲取數據庫信息失敗: {e}")
    
    def list_all_tables(self):
        """列出所有表格"""
        print("\n📊 數據庫表格列表")
        print("-" * 80)
        
        try:
            query = """
                SELECT 
                    TABLE_NAME,
                    TABLE_TYPE
                FROM INFORMATION_SCHEMA.TABLES
                WHERE TABLE_TYPE = 'BASE TABLE'
                ORDER BY TABLE_NAME
            """
            
            results = execute_query(query)
            
            if results:
                print(f"{'表格名稱':<20} {'類型':<15}")
                print("-" * 35)
                for row in results:
                    print(f"{row[0]:<20} {row[1]:<15}")
                
                print(f"\n✅ 找到 {len(results)} 個表格")
            else:
                print("❌ 沒有找到任何表格")
                
        except Exception as e:
            logger.error(f"❌ 列出表格失敗: {e}")
    
    def get_table_info(self, table_name: str):
        """獲取表格詳細信息"""
        print(f"\n📋 表格信息: {table_name}")
        print("-" * 80)
        
        try:
            # 表格結構
            structure_query = """
                SELECT 
                    COLUMN_NAME,
                    DATA_TYPE,
                    IS_NULLABLE,
                    COLUMN_DEFAULT,
                    CHARACTER_MAXIMUM_LENGTH
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_NAME = ?
                ORDER BY ORDINAL_POSITION
            """
            
            structure_results = execute_query(structure_query, (table_name,))
            
            if structure_results:
                print("🏗️  表格結構:")
                print(f"{'欄位名稱':<25} {'資料類型':<15} {'允許NULL':<10} {'預設值':<15} {'長度':<10}")
                print("-" * 75)
                
                for row in structure_results:
                    col_name = row[0]
                    data_type = row[1]
                    nullable = row[2]
                    default = str(row[3]) if row[3] else ""
                    length = str(row[4]) if row[4] else ""
                    
                    print(f"{col_name:<25} {data_type:<15} {nullable:<10} {default:<15} {length:<10}")
            
            # 記錄數量
            count_query = f"SELECT COUNT(*) FROM [{table_name}]"
            count_result = execute_query(count_query)
            record_count = count_result[0][0]
            print(f"\n📊 記錄數量: {record_count}")
            
            # 主鍵信息
            pk_query = """
                SELECT COLUMN_NAME
                FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
                WHERE OBJECTPROPERTY(OBJECT_ID(CONSTRAINT_SCHEMA + '.' + QUOTENAME(CONSTRAINT_NAME)), 'IsPrimaryKey') = 1
                AND TABLE_NAME = ?
            """
            
            pk_results = execute_query(pk_query, (table_name,))
            if pk_results:
                pk_columns = [row[0] for row in pk_results]
                print(f"🔑 主鍵: {', '.join(pk_columns)}")
            
        except Exception as e:
            logger.error(f"❌ 獲取表格信息失敗: {e}")
    
    def view_table_data(self, table_name: str, limit: int = 20):
        """查看表格數據"""
        print(f"\n📄 表格數據: {table_name} (前 {limit} 筆)")
        print("-" * 120)
        
        try:
            query = f"SELECT TOP {limit} * FROM [{table_name}] ORDER BY 1"
            results = execute_query(query)
            
            if results:
                # 獲取欄位名稱
                column_query = """
                    SELECT COLUMN_NAME
                    FROM INFORMATION_SCHEMA.COLUMNS
                    WHERE TABLE_NAME = ?
                    ORDER BY ORDINAL_POSITION
                """
                column_results = execute_query(column_query, (table_name,))
                columns = [row[0] for row in column_results]
                
                # 轉換查詢結果為適當格式
                data_rows = []
                for row in results:
                    # 處理每一行數據，確保格式正確
                    if hasattr(row, '_fields'):  # pyodbc Row object
                        data_rows.append(list(row))
                    elif isinstance(row, (list, tuple)):
                        data_rows.append(list(row))
                    else:
                        data_rows.append([row])
                
                # 創建 DataFrame
                if data_rows and columns:
                    # 確保數據行數和列數匹配
                    max_cols = max(len(row) for row in data_rows)
                    columns = columns[:max_cols]  # 截取匹配的列名
                    
                    # 補齊不足的列
                    for i, row in enumerate(data_rows):
                        while len(row) < len(columns):
                            row.append(None)
                        data_rows[i] = row[:len(columns)]  # 截取匹配的數據
                    
                    df = pd.DataFrame(data_rows, columns=columns)
                    
                    # 設定顯示選項
                    pd.set_option('display.max_columns', None)
                    pd.set_option('display.width', None)
                    pd.set_option('display.max_colwidth', 30)
                    
                    print(df.to_string(index=False))
                    print(f"\n✅ 顯示 {len(results)} 筆記錄")
                else:
                    # 簡單顯示原始數據
                    print("數據格式:")
                    for i, row in enumerate(results[:limit], 1):
                        print(f"第 {i} 筆: {row}")
                    print(f"\n✅ 顯示 {len(results)} 筆記錄")
                
            else:
                print("❌ 表格為空或查詢失敗")
                
        except Exception as e:
            logger.error(f"❌ 查看表格數據失敗: {e}")
            # 嘗試簡單顯示
            try:
                print("嘗試簡單顯示:")
                query = f"SELECT TOP {limit} * FROM [{table_name}]"
                results = execute_query(query)
                for i, row in enumerate(results[:5], 1):  # 只顯示前5筆
                    print(f"第 {i} 筆: {row}")
                if len(results) > 5:
                    print(f"... 還有 {len(results) - 5} 筆記錄")
            except Exception as e2:
                logger.error(f"❌ 簡單顯示也失敗: {e2}")
    
    def search_data(self, table_name: str, search_term: str, column_name: str = None):
        """搜尋表格數據"""
        print(f"\n🔍 搜尋結果: {table_name}")
        if column_name:
            print(f"    在欄位 '{column_name}' 中搜尋 '{search_term}'")
        else:
            print(f"    在所有欄位中搜尋 '{search_term}'")
        print("-" * 80)
        
        try:
            if column_name:
                # 搜尋特定欄位
                query = f"SELECT * FROM [{table_name}] WHERE [{column_name}] LIKE ? ORDER BY 1"
                params = (f"%{search_term}%",)
            else:
                # 獲取所有文字欄位
                text_columns_query = """
                    SELECT COLUMN_NAME
                    FROM INFORMATION_SCHEMA.COLUMNS
                    WHERE TABLE_NAME = ? 
                    AND DATA_TYPE IN ('varchar', 'nvarchar', 'char', 'nchar', 'text', 'ntext')
                """
                text_columns_result = execute_query(text_columns_query, (table_name,))
                
                if text_columns_result:
                    text_columns = [row[0] for row in text_columns_result]
                    where_clauses = [f"[{col}] LIKE ?" for col in text_columns]
                    where_clause = " OR ".join(where_clauses)
                    query = f"SELECT * FROM [{table_name}] WHERE {where_clause} ORDER BY 1"
                    params = tuple([f"%{search_term}%"] * len(text_columns))
                else:
                    print("❌ 沒有找到可搜尋的文字欄位")
                    return
            
            results = execute_query(query, params)
            
            if results:
                # 獲取欄位名稱
                column_query = """
                    SELECT COLUMN_NAME
                    FROM INFORMATION_SCHEMA.COLUMNS
                    WHERE TABLE_NAME = ?
                    ORDER BY ORDINAL_POSITION
                """
                column_results = execute_query(column_query, (table_name,))
                columns = [row[0] for row in column_results]
                
                # 轉換查詢結果為適當格式
                data_rows = []
                for row in results:
                    if hasattr(row, '_fields'):  # pyodbc Row object
                        data_rows.append(list(row))
                    elif isinstance(row, (list, tuple)):
                        data_rows.append(list(row))
                    else:
                        data_rows.append([row])
                
                # 創建 DataFrame
                if data_rows and columns:
                    max_cols = max(len(row) for row in data_rows)
                    columns = columns[:max_cols]
                    
                    for i, row in enumerate(data_rows):
                        while len(row) < len(columns):
                            row.append(None)
                        data_rows[i] = row[:len(columns)]
                    
                    df = pd.DataFrame(data_rows, columns=columns)
                    print(df.to_string(index=False))
                else:
                    # 簡單顯示
                    for i, row in enumerate(results, 1):
                        print(f"第 {i} 筆: {row}")
                        
                print(f"\n✅ 找到 {len(results)} 筆符合的記錄")
                
            else:
                print("❌ 沒有找到符合的記錄")
                
        except Exception as e:
            logger.error(f"❌ 搜尋數據失敗: {e}")
    
    def get_table_relationships(self):
        """獲取表格關係"""
        print("\n🔗 表格關係 (外鍵)")
        print("-" * 80)
        
        try:
            query = """
                SELECT 
                    FK.TABLE_NAME AS 'From_Table',
                    CU.COLUMN_NAME AS 'From_Column',
                    PK.TABLE_NAME AS 'To_Table',
                    PT.COLUMN_NAME AS 'To_Column',
                    C.CONSTRAINT_NAME
                FROM INFORMATION_SCHEMA.REFERENTIAL_CONSTRAINTS C
                INNER JOIN INFORMATION_SCHEMA.TABLE_CONSTRAINTS FK 
                    ON C.CONSTRAINT_NAME = FK.CONSTRAINT_NAME
                INNER JOIN INFORMATION_SCHEMA.TABLE_CONSTRAINTS PK 
                    ON C.UNIQUE_CONSTRAINT_NAME = PK.CONSTRAINT_NAME
                INNER JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE CU 
                    ON C.CONSTRAINT_NAME = CU.CONSTRAINT_NAME
                INNER JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE PT 
                    ON C.UNIQUE_CONSTRAINT_NAME = PT.CONSTRAINT_NAME
            """
            
            results = execute_query(query)
            
            if results:
                print(f"{'從表格':<15} {'從欄位':<15} {'到表格':<15} {'到欄位':<15} {'約束名稱':<25}")
                print("-" * 85)
                
                for row in results:
                    print(f"{row[0]:<15} {row[1]:<15} {row[2]:<15} {row[3]:<15} {row[4]:<25}")
                
                print(f"\n✅ 找到 {len(results)} 個外鍵關係")
            else:
                print("❌ 沒有找到外鍵關係")
                
        except Exception as e:
            logger.error(f"❌ 獲取表格關係失敗: {e}")

def interactive_menu():
    """互動式選單"""
    viewer = SQLServerViewer()
    
    while True:
        print("\n" + "=" * 80)
        print("🚀 SQL SERVER 數據檢視器")
        print("=" * 80)
        print("1. 📊 顯示數據庫信息")
        print("2. 📋 列出所有表格")
        print("3. 🔍 查看表格信息")
        print("4. 📄 查看表格數據")
        print("5. 🔎 搜尋表格數據")
        print("6. 🔗 查看表格關係")
        print("7. 📊 查看所有表格數據摘要")
        print("0. ❌ 退出")
        print("-" * 80)
        
        choice = input("請選擇功能 (0-7): ").strip()
        
        if choice == "0":
            print("👋 感謝使用！")
            break
        elif choice == "1":
            viewer.get_database_info()
        elif choice == "2":
            viewer.list_all_tables()
        elif choice == "3":
            table_name = input("請輸入表格名稱: ").strip()
            if table_name:
                viewer.get_table_info(table_name)
        elif choice == "4":
            table_name = input("請輸入表格名稱: ").strip()
            if table_name:
                try:
                    limit = int(input("請輸入顯示筆數 (預設20): ").strip() or "20")
                except ValueError:
                    limit = 20
                viewer.view_table_data(table_name, limit)
        elif choice == "5":
            table_name = input("請輸入表格名稱: ").strip()
            if table_name:
                search_term = input("請輸入搜尋關鍵字: ").strip()
                column_name = input("請輸入欄位名稱 (留空搜尋所有欄位): ").strip() or None
                if search_term:
                    viewer.search_data(table_name, search_term, column_name)
        elif choice == "6":
            viewer.get_table_relationships()
        elif choice == "7":
            # 顯示所有表格的數據摘要
            viewer.get_database_info()
            viewer.list_all_tables()
            viewer.get_table_relationships()
            
            tables = ["work_order", "standards", "records", "files"]
            for table in tables:
                viewer.get_table_info(table)
                viewer.view_table_data(table, 5)
        else:
            print("❌ 無效選擇，請重新輸入")
        
        input("\n按 Enter 繼續...")

def quick_overview():
    """快速概覽所有數據"""
    print("🚀 快速數據概覽")
    print("=" * 80)
    
    viewer = SQLServerViewer()
    
    # 數據庫信息
    viewer.get_database_info()
    
    # 所有表格
    viewer.list_all_tables()
    
    # 每個表格的基本信息和少量數據
    tables = ["work_order", "standards", "records", "files"]
    
    for table in tables:
        try:
            print(f"\n{'='*20} {table.upper()} {'='*20}")
            viewer.get_table_info(table)
            viewer.view_table_data(table, 3)
        except Exception as e:
            logger.error(f"❌ 處理表格 {table} 時出錯: {e}")
    
    # 表格關係
    viewer.get_table_relationships()

if __name__ == "__main__":
    print("🔧 SQL Server 數據檢視器")
    print("選擇模式:")
    print("1. 互動式選單")
    print("2. 快速概覽")
    
    mode = input("請選擇 (1 或 2): ").strip()
    
    if mode == "1":
        interactive_menu()
    else:
        quick_overview()
        
        # 詢問是否進入互動模式
        if input("\n是否進入互動模式? (y/n): ").strip().lower() == 'y':
            interactive_menu()
