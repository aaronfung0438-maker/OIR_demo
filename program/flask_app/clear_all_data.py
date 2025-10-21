#!/usr/bin/env python3
"""
清空所有表格數據
按照外鍵關係的正確順序刪除數據
"""

from database_config import execute_non_query, execute_query
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def clear_all_data():
    """清空所有表格的數據"""
    
    print("⚠️  警告：即將刪除所有表格中的數據！")
    print("這個操作無法復原！")
    print("=" * 60)
    
    # 顯示當前數據量
    tables = ['work_order', 'standards', 'records', 'files']
    
    print("📊 當前數據量：")
    total_records = 0
    for table in tables:
        try:
            count_query = f"SELECT COUNT(*) FROM [{table}]"
            result = execute_query(count_query)
            count = result[0][0] if result else 0
            print(f"  - {table}: {count} 筆記錄")
            total_records += count
        except Exception as e:
            print(f"  - {table}: 查詢失敗 ({e})")
    
    print(f"\n總計: {total_records} 筆記錄")
    print("=" * 60)
    
    # 確認刪除
    confirmation = input("確定要刪除所有數據嗎？輸入 'DELETE ALL' 確認: ").strip()
    
    if confirmation != "DELETE ALL":
        print("❌ 操作取消")
        return False
    
    print("\n🗑️  開始清空數據...")
    
    try:
        # 按照外鍵依賴順序刪除
        # 1. 先刪除 records (有外鍵指向 work_order 和 standards)
        print("🔄 清空 records 表...")
        records_deleted = execute_non_query("DELETE FROM [records]")
        print(f"✅ records: 刪除了 {records_deleted} 筆記錄")
        
        # 2. 刪除 files (沒有外鍵依賴)
        print("🔄 清空 files 表...")
        files_deleted = execute_non_query("DELETE FROM [files]")
        print(f"✅ files: 刪除了 {files_deleted} 筆記錄")
        
        # 3. 刪除 work_order (被 records 引用)
        print("🔄 清空 work_order 表...")
        work_order_deleted = execute_non_query("DELETE FROM [work_order]")
        print(f"✅ work_order: 刪除了 {work_order_deleted} 筆記錄")
        
        # 4. 最後刪除 standards (被 records 引用)
        print("🔄 清空 standards 表...")
        standards_deleted = execute_non_query("DELETE FROM [standards]")
        print(f"✅ standards: 刪除了 {standards_deleted} 筆記錄")
        
        # 重置自增ID
        print("\n🔄 重置自增ID...")
        
        # 重置 records 表的 record_id
        execute_non_query("DBCC CHECKIDENT('records', RESEED, 0)")
        print("✅ records 表 ID 已重置")
        
        # 重置 files 表的 id
        execute_non_query("DBCC CHECKIDENT('files', RESEED, 0)")
        print("✅ files 表 ID 已重置")
        
        print("\n" + "=" * 60)
        print("🎉 所有數據清空完成！")
        print("=" * 60)
        
        # 驗證結果
        print("\n📊 清空後數據量：")
        for table in tables:
            try:
                count_query = f"SELECT COUNT(*) FROM [{table}]"
                result = execute_query(count_query)
                count = result[0][0] if result else 0
                print(f"  - {table}: {count} 筆記錄")
            except Exception as e:
                print(f"  - {table}: 查詢失敗 ({e})")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 清空數據時發生錯誤: {e}")
        print(f"❌ 清空失敗: {e}")
        return False

def clear_specific_table(table_name):
    """清空特定表格"""
    
    valid_tables = ['work_order', 'standards', 'records', 'files']
    
    if table_name not in valid_tables:
        print(f"❌ 無效的表格名稱: {table_name}")
        print(f"有效的表格: {', '.join(valid_tables)}")
        return False
    
    try:
        # 檢查當前數據量
        count_query = f"SELECT COUNT(*) FROM [{table_name}]"
        result = execute_query(count_query)
        count = result[0][0] if result else 0
        
        print(f"📊 {table_name} 表目前有 {count} 筆記錄")
        
        if count == 0:
            print("✅ 表格已經是空的")
            return True
        
        # 確認刪除
        confirmation = input(f"確定要清空 {table_name} 表嗎？輸入 'YES' 確認: ").strip().upper()
        
        if confirmation != "YES":
            print("❌ 操作取消")
            return False
        
        # 執行刪除
        deleted = execute_non_query(f"DELETE FROM [{table_name}]")
        print(f"✅ 成功刪除 {deleted} 筆記錄")
        
        # 如果是有自增ID的表格，重置ID
        if table_name in ['records', 'files']:
            execute_non_query(f"DBCC CHECKIDENT('{table_name}', RESEED, 0)")
            print(f"✅ {table_name} 表 ID 已重置")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 清空 {table_name} 表時發生錯誤: {e}")
        print(f"❌ 清空失敗: {e}")
        return False

if __name__ == "__main__":
    print("🗑️  SQL Server 數據清理工具")
    print("=" * 60)
    print("1. 清空所有表格")
    print("2. 清空特定表格")
    print("0. 退出")
    print("-" * 60)
    
    choice = input("請選擇操作 (0-2): ").strip()
    
    if choice == "1":
        clear_all_data()
    elif choice == "2":
        print("\n可用的表格:")
        tables = ['work_order', 'standards', 'records', 'files']
        for i, table in enumerate(tables, 1):
            print(f"{i}. {table}")
        
        table_choice = input("\n請輸入表格名稱: ").strip()
        clear_specific_table(table_choice)
    elif choice == "0":
        print("👋 退出")
    else:
        print("❌ 無效選擇")
