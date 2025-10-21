#!/usr/bin/env python3
"""
添加測試數據到 SQL Server
創建一些測試用的工作訂單和測量記錄
"""

from datetime import datetime, date
from sql_data_models import SQLDataProcessor
from database_config import execute_non_query
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def add_test_work_orders():
    """添加測試工作訂單"""
    
    test_work_orders = [
        {
            'work_order_date': '2025-01-15',
            'model_number': 'HC677LG-1061539',
            'ois_number': 'OIS-2025-001',
            'lot_number': 'LOT-001-2025',
            'shipment_size': '1000',
            'location': '檢驗站A',
            'operator': '張三'
        },
        {
            'work_order_date': '2025-01-16',
            'model_number': 'HC677LG-1061539',
            'ois_number': 'OIS-2025-002',
            'lot_number': 'LOT-002-2025',
            'shipment_size': '1500',
            'location': '檢驗站B',
            'operator': '李四'
        },
        {
            'work_order_date': '2025-01-17',
            'model_number': 'HC677LG-1061539',
            'ois_number': 'OIS-2025-003',
            'lot_number': 'LOT-003-2025',
            'shipment_size': '800',
            'location': '檢驗站A',
            'operator': '王五'
        }
    ]
    
    print("📝 添加測試工作訂單...")
    
    processor = SQLDataProcessor()
    success_count = 0
    
    for work_order in test_work_orders:
        try:
            if processor.insert_work_order(work_order):
                success_count += 1
                print(f"✅ 成功添加工作訂單: {work_order['ois_number']}")
            else:
                print(f"❌ 添加工作訂單失敗: {work_order['ois_number']}")
        except Exception as e:
            print(f"❌ 添加工作訂單錯誤 ({work_order['ois_number']}): {e}")
    
    print(f"📊 成功添加 {success_count}/{len(test_work_orders)} 個工作訂單")
    return success_count > 0

def add_test_measurements():
    """添加測試測量數據"""
    
    # 為 OIS-2025-001 添加測量數據
    test_measurements = [
        # 項目 1: Motor Length with endcap (標準: 56.95-57.25)
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 1, 'version_number': 1, 'measurement_index': 1, 'value': 57.10},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 1, 'version_number': 1, 'measurement_index': 2, 'value': 57.12},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 1, 'version_number': 1, 'measurement_index': 3, 'value': 57.08},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 1, 'version_number': 1, 'measurement_index': 4, 'value': 57.15},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 1, 'version_number': 1, 'measurement_index': 5, 'value': 57.11},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 1, 'version_number': 1, 'measurement_index': 6, 'value': 57.09},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 1, 'version_number': 1, 'measurement_index': 7, 'value': 57.13},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 1, 'version_number': 1, 'measurement_index': 8, 'value': 57.07},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 1, 'version_number': 1, 'measurement_index': 9, 'value': 57.14},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 1, 'version_number': 1, 'measurement_index': 10, 'value': 57.10},
        
        # 項目 2: Pinion position (標準: 17.4-18.0)
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 2, 'version_number': 1, 'measurement_index': 1, 'value': 17.65},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 2, 'version_number': 1, 'measurement_index': 2, 'value': 17.72},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 2, 'version_number': 1, 'measurement_index': 3, 'value': 17.68},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 2, 'version_number': 1, 'measurement_index': 4, 'value': 17.70},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 2, 'version_number': 1, 'measurement_index': 5, 'value': 17.67},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 2, 'version_number': 1, 'measurement_index': 6, 'value': 17.71},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 2, 'version_number': 1, 'measurement_index': 7, 'value': 17.69},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 2, 'version_number': 1, 'measurement_index': 8, 'value': 17.73},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 2, 'version_number': 1, 'measurement_index': 9, 'value': 17.66},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 2, 'version_number': 1, 'measurement_index': 10, 'value': 17.70},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 2, 'version_number': 1, 'measurement_index': 11, 'value': 17.74},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 2, 'version_number': 1, 'measurement_index': 12, 'value': 17.68},
        
        # 項目 3: Endplay (標準: 0.04-0.15)
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 3, 'version_number': 1, 'measurement_index': 1, 'value': 0.089},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 3, 'version_number': 1, 'measurement_index': 2, 'value': 0.092},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 3, 'version_number': 1, 'measurement_index': 3, 'value': 0.095},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 3, 'version_number': 1, 'measurement_index': 4, 'value': 0.087},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 3, 'version_number': 1, 'measurement_index': 5, 'value': 0.093},
        
        # 項目 4: Shaft radial play (標準: 0.012-0.032)
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 4, 'version_number': 1, 'measurement_index': 1, 'value': 0.022},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 4, 'version_number': 1, 'measurement_index': 2, 'value': 0.025},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 4, 'version_number': 1, 'measurement_index': 3, 'value': 0.021},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 4, 'version_number': 1, 'measurement_index': 4, 'value': 0.023},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 4, 'version_number': 1, 'measurement_index': 5, 'value': 0.024},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 4, 'version_number': 1, 'measurement_index': 6, 'value': 0.020},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 4, 'version_number': 1, 'measurement_index': 7, 'value': 0.026},
        {'ois_number': 'OIS-2025-001', 'model_number': 'HC677LG-1061539', 'item_number': 4, 'version_number': 1, 'measurement_index': 8, 'value': 0.022}
    ]
    
    print("📝 添加測試測量數據...")
    
    processor = SQLDataProcessor()
    
    try:
        success = processor.insert_measurements(test_measurements)
        if success:
            print(f"✅ 成功添加 {len(test_measurements)} 個測量記錄")
        else:
            print("❌ 添加測量數據失敗")
        return success
    except Exception as e:
        print(f"❌ 添加測量數據錯誤: {e}")
        return False

def test_report_generation():
    """測試報告生成"""
    
    print("📊 測試報告生成...")
    
    try:
        from sql_data_models import SQLReportGenerator, SQLDataProcessor
        
        processor = SQLDataProcessor()
        report_gen = SQLReportGenerator(processor)
        
        # 生成第一個工作訂單的報告
        report = report_gen.generate_inspection_report('OIS-2025-001')
        
        print("✅ 報告生成成功！")
        print(f"📋 工作訂單: {report['work_order']['ois_number']}")
        print(f"🏭 型號: {report['work_order']['model_number']}")
        print(f"📊 檢驗項目數: {len(report['report_items'])}")
        
        for item in report['report_items']:
            stats = item['statistics']
            print(f"  - 項目 {item['item_number']}: {item['item_description']}")
            print(f"    測量次數: {stats['count']}, 平均值: {stats['mean']:.3f}, 結果: {stats['result']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 報告生成測試失敗: {e}")
        return False

if __name__ == "__main__":
    print("🚀 開始添加測試數據...")
    print("=" * 60)
    
    # 1. 添加工作訂單
    work_order_success = add_test_work_orders()
    print()
    
    # 2. 添加測量數據
    measurement_success = add_test_measurements()
    print()
    
    # 3. 測試報告生成
    if work_order_success and measurement_success:
        report_success = test_report_generation()
        print()
        
        if report_success:
            print("🎉 所有測試數據添加成功！SQL Server 數據庫準備就緒！")
        else:
            print("⚠️ 測試數據添加成功，但報告生成有問題")
    else:
        print("❌ 測試數據添加失敗")
    
    print("=" * 60)
