#!/usr/bin/env python3
"""
生成工作訂單數據
使用指定的 OIS 編號格式和操作員名稱
"""

from database_config import execute_non_query, execute_query
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_work_orders():
    """生成工作訂單數據"""
    
    print("🔧 生成工作訂單數據")
    print("=" * 80)
    
    # 檢查當前 work_order 表是否有數據
    try:
        count_result = execute_query("SELECT COUNT(*) FROM [work_order]")
        current_count = count_result[0][0] if count_result else 0
        
        if current_count > 0:
            print(f"⚠️  work_order 表目前有 {current_count} 筆記錄")
            choice = input("是否先清空 work_order 表? (y/n): ").strip().lower()
            if choice == 'y':
                # 需要先清空 records 表，因為有外鍵約束
                print("🔄 先清空相關的 records 表...")
                deleted_records = execute_non_query("DELETE FROM [records]")
                print(f"✅ 已刪除 {deleted_records} 筆 records 記錄")
                
                deleted_work_orders = execute_non_query("DELETE FROM [work_order]")
                print(f"✅ 已刪除 {deleted_work_orders} 筆 work_order 記錄")
    except Exception as e:
        print(f"❌ 檢查現有數據時出錯: {e}")
    
    # 定義工作訂單數據
    # 從今天開始往前推 7 天
    today = datetime.now().date()
    
    work_orders_data = [
        # 2025-01-18 (今天)
        {
            'work_order_date': today.strftime('%Y-%m-%d'),
            'model_number': 'HC677LG',
            'ois_number': '53151P2PFC-0201',
            'lot_number': 'LOT-00123456',
            'shipment_size': '1000',
            'location': 'Station A',
            'operator': 'Aaron'
        },
        {
            'work_order_date': today.strftime('%Y-%m-%d'),
            'model_number': '1632-PFH0088',
            'ois_number': '53151P2PFC-0202',
            'lot_number': 'LOT-00123457',
            'shipment_size': '1500',
            'location': 'Station B',
            'operator': 'Alan'
        },
        
        # 2025-01-17 (昨天)
        {
            'work_order_date': (today - timedelta(days=1)).strftime('%Y-%m-%d'),
            'model_number': 'HC012AB',
            'ois_number': '53151P2PFC-0203',
            'lot_number': 'LOT-00123458',
            'shipment_size': '800',
            'location': 'Station C',
            'operator': 'Brian'
        },
        {
            'work_order_date': (today - timedelta(days=1)).strftime('%Y-%m-%d'),
            'model_number': 'HC677LG',
            'ois_number': '53151P2PFC-0204',
            'lot_number': 'LOT-00123459',
            'shipment_size': '1200',
            'location': 'Station A',
            'operator': 'Aaron'
        },
        
        # 2025-01-16 (前天)
        {
            'work_order_date': (today - timedelta(days=2)).strftime('%Y-%m-%d'),
            'model_number': '1632-PFH0088',
            'ois_number': '53151P2PFC-0205',
            'lot_number': 'LOT-00123460',
            'shipment_size': '900',
            'location': 'Station B',
            'operator': 'Alan'
        },
        {
            'work_order_date': (today - timedelta(days=2)).strftime('%Y-%m-%d'),
            'model_number': 'HC012AB',
            'ois_number': '53151P2PFC-0206',
            'lot_number': 'LOT-00123461',
            'shipment_size': '1100',
            'location': 'Station C',
            'operator': 'Brian'
        },
        
        # 2025-01-15
        {
            'work_order_date': (today - timedelta(days=3)).strftime('%Y-%m-%d'),
            'model_number': 'HC677LG',
            'ois_number': '53151P2PFC-0207',
            'lot_number': 'LOT-00123462',
            'shipment_size': '1300',
            'location': 'Station A',
            'operator': 'Aaron'
        },
        {
            'work_order_date': (today - timedelta(days=3)).strftime('%Y-%m-%d'),
            'model_number': '1632-PFH0088',
            'ois_number': '53151P2PFC-0208',
            'lot_number': 'LOT-00123463',
            'shipment_size': '950',
            'location': 'Station B',
            'operator': 'Alan'
        },
        
        # 2025-01-14
        {
            'work_order_date': (today - timedelta(days=4)).strftime('%Y-%m-%d'),
            'model_number': 'HC012AB',
            'ois_number': '53151P2PFC-0209',
            'lot_number': 'LOT-00123464',
            'shipment_size': '750',
            'location': 'Station C',
            'operator': 'Brian'
        },
        {
            'work_order_date': (today - timedelta(days=4)).strftime('%Y-%m-%d'),
            'model_number': 'HC677LG',
            'ois_number': '53151P2PFC-0210',
            'lot_number': 'LOT-00123465',
            'shipment_size': '1400',
            'location': 'Station A',
            'operator': 'Aaron'
        }
    ]
    
    print("\n📊 準備插入的工作訂單數據:")
    print(f"{'日期':<12} {'OIS編號':<18} {'型號':<15} {'LOT編號':<15} {'數量':<6} {'位置':<10} {'操作員':<8}")
    print("-" * 90)
    
    for order in work_orders_data:
        print(f"{order['work_order_date']:<12} {order['ois_number']:<18} {order['model_number']:<15} "
              f"{order['lot_number']:<15} {order['shipment_size']:<6} {order['location']:<10} {order['operator']:<8}")
    
    print(f"\n總計: {len(work_orders_data)} 個工作訂單")
    
    # 統計信息
    model_counts = {}
    operator_counts = {}
    for order in work_orders_data:
        model = order['model_number']
        operator = order['operator']
        model_counts[model] = model_counts.get(model, 0) + 1
        operator_counts[operator] = operator_counts.get(operator, 0) + 1
    
    print("\n📈 統計信息:")
    print("型號分配:")
    for model, count in model_counts.items():
        print(f"  - {model}: {count} 個訂單")
    
    print("操作員分配:")
    for operator, count in operator_counts.items():
        print(f"  - {operator}: {count} 個訂單")
    
    # 確認插入
    choice = input("\n確定要插入這些工作訂單嗎? (y/n): ").strip().lower()
    if choice != 'y':
        print("❌ 操作取消")
        return False
    
    # 插入數據
    print("\n🔄 正在插入工作訂單數據...")
    
    insert_query = """
        INSERT INTO [work_order] 
        ([work_order_date], [model_number], [ois_number], [lot_number], 
         [shipment_size], [location], [operator])
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    
    success_count = 0
    
    for order in work_orders_data:
        try:
            params = (
                order['work_order_date'],
                order['model_number'],
                order['ois_number'],
                order['lot_number'],
                order['shipment_size'],
                order['location'],
                order['operator']
            )
            
            rowcount = execute_non_query(insert_query, params)
            if rowcount > 0:
                success_count += 1
                print(f"✅ {order['ois_number']}: {order['model_number']} - {order['operator']}")
            else:
                print(f"❌ {order['ois_number']}: 插入失敗")
                
        except Exception as e:
            print(f"❌ {order['ois_number']}: {e}")
    
    print(f"\n🎉 插入完成！成功: {success_count}/{len(work_orders_data)}")
    
    # 驗證結果
    print("\n📊 驗證結果:")
    try:
        # 總數量
        total_count = execute_query("SELECT COUNT(*) FROM [work_order]")[0][0]
        print(f"  - 總工作訂單數: {total_count}")
        
        # 按型號統計
        model_stats = execute_query("""
            SELECT [model_number], COUNT(*) as count 
            FROM [work_order] 
            GROUP BY [model_number] 
            ORDER BY [model_number]
        """)
        
        print("  - 按型號統計:")
        for row in model_stats:
            print(f"    {row[0]}: {row[1]} 個")
        
        # 按操作員統計
        operator_stats = execute_query("""
            SELECT [operator], COUNT(*) as count 
            FROM [work_order] 
            GROUP BY [operator] 
            ORDER BY [operator]
        """)
        
        print("  - 按操作員統計:")
        for row in operator_stats:
            print(f"    {row[0]}: {row[1]} 個")
            
    except Exception as e:
        print(f"  - 驗證失敗: {e}")
    
    return success_count == len(work_orders_data)

def show_latest_orders():
    """顯示最新的工作訂單"""
    
    print("\n📋 最新工作訂單:")
    print("-" * 90)
    
    try:
        query = """
            SELECT TOP 5 
                [work_order_date], [ois_number], [model_number], 
                [lot_number], [shipment_size], [location], [operator]
            FROM [work_order]
            ORDER BY [work_order_date] DESC, [timestamp] DESC
        """
        
        results = execute_query(query)
        
        if results:
            print(f"{'日期':<12} {'OIS編號':<18} {'型號':<15} {'LOT編號':<15} {'數量':<6} {'位置':<10} {'操作員':<8}")
            print("-" * 90)
            
            for row in results:
                date_str = row[0].strftime('%Y-%m-%d') if row[0] else 'N/A'
                print(f"{date_str:<12} {row[1]:<18} {row[2]:<15} {row[3]:<15} {row[4]:<6} {row[5]:<10} {row[6]:<8}")
        else:
            print("❌ 沒有找到工作訂單")
            
    except Exception as e:
        print(f"❌ 查詢失敗: {e}")

if __name__ == "__main__":
    print("🔧 工作訂單數據生成器")
    print("=" * 80)
    print("將生成以下格式的工作訂單:")
    print("  - OIS編號: 53151P2PFC-0201 ~ 53151P2PFC-0210")
    print("  - LOT編號: LOT-00123456 ~ LOT-00123465")
    print("  - 操作員: Aaron, Alan, Brian")
    print("  - 型號: HC677LG, 1632-PFH0088, HC012AB")
    print("  - 總計: 10個工作訂單")
    print("=" * 80)
    
    print("\n選擇操作:")
    print("1. 生成新的工作訂單")
    print("2. 查看現有工作訂單")
    print("0. 退出")
    
    choice = input("\n請選擇 (0-2): ").strip()
    
    if choice == "1":
        success = generate_work_orders()
        if success:
            print("\n✅ 所有工作訂單生成完成！")
            print("現在可以使用這些工作訂單創建測量記錄了。")
            show_latest_orders()
        else:
            print("\n❌ 工作訂單生成不完整，請檢查錯誤信息。")
    elif choice == "2":
        show_latest_orders()
    elif choice == "0":
        print("👋 退出")
    else:
        print("❌ 無效選擇")
