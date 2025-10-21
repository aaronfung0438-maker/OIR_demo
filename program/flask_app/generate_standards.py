#!/usr/bin/env python3
"""
生成 3 個型號的檢驗標準數據
HC677LG (3項), 1632-PFH0088 (4項), HC012AB (7項)
"""

from database_config import execute_non_query, execute_query
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_standards_data():
    """生成標準數據"""
    
    print("🔧 生成檢驗標準數據")
    print("=" * 80)
    
    # 檢查當前 standards 表是否有數據
    try:
        count_result = execute_query("SELECT COUNT(*) FROM [standards]")
        current_count = count_result[0][0] if count_result else 0
        
        if current_count > 0:
            print(f"⚠️  standards 表目前有 {current_count} 筆記錄")
            choice = input("是否先清空 standards 表? (y/n): ").strip().lower()
            if choice == 'y':
                deleted = execute_non_query("DELETE FROM [standards]")
                print(f"✅ 已刪除 {deleted} 筆舊記錄")
    except Exception as e:
        print(f"❌ 檢查現有數據時出錯: {e}")
    
    # 定義標準數據
    standards_data = [
        # ========== HC677LG (3 個檢驗項目) ==========
        {
            'model_number': 'HC677LG',
            'item_number': 1,
            'version_number': 1,
            'item_description': 'Motor Length with endcap',
            'upper_limit': 57.25,
            'lower_limit': 56.95,
            'median': 57.10,
            'unit': 'mm',
            'aql_percentage': 6.5,
            'measurement_equipment': 'Caliper',
            'measurement_count': 10
        },
        {
            'model_number': 'HC677LG',
            'item_number': 2,
            'version_number': 1,
            'item_description': 'Pinion position',
            'upper_limit': 18.0,
            'lower_limit': 17.4,
            'median': 17.7,
            'unit': 'mm',
            'aql_percentage': 6.5,
            'measurement_equipment': 'Fixture with dial',
            'measurement_count': 8
        },
        {
            'model_number': 'HC677LG',
            'item_number': 3,
            'version_number': 1,
            'item_description': 'Endplay (When applying 1kg max force)',
            'upper_limit': 0.150,
            'lower_limit': 0.040,
            'median': 0.095,
            'unit': 'mm',
            'aql_percentage': 6.5,
            'measurement_equipment': 'Fixture with dial',
            'measurement_count': 5
        },
        
        # ========== 1632-PFH0088 (4 個檢驗項目) ==========
        {
            'model_number': '1632-PFH0088',
            'item_number': 1,
            'version_number': 1,
            'item_description': 'Overall Length',
            'upper_limit': 125.5,
            'lower_limit': 124.5,
            'median': 125.0,
            'unit': 'mm',
            'aql_percentage': 4.0,
            'measurement_equipment': 'Digital Caliper',
            'measurement_count': 10
        },
        {
            'model_number': '1632-PFH0088',
            'item_number': 2,
            'version_number': 1,
            'item_description': 'Diameter measurement',
            'upper_limit': 15.2,
            'lower_limit': 14.8,
            'median': 15.0,
            'unit': 'mm',
            'aql_percentage': 4.0,
            'measurement_equipment': 'Micrometer',
            'measurement_count': 8
        },
        {
            'model_number': '1632-PFH0088',
            'item_number': 3,
            'version_number': 1,
            'item_description': 'Weight inspection',
            'upper_limit': 85.0,
            'lower_limit': 75.0,
            'median': 80.0,
            'unit': 'g',
            'aql_percentage': 4.0,
            'measurement_equipment': 'Precision Scale',
            'measurement_count': 6
        },
        {
            'model_number': '1632-PFH0088',
            'item_number': 4,
            'version_number': 1,
            'item_description': 'Surface roughness',
            'upper_limit': 3.2,
            'lower_limit': 1.6,
            'median': 2.4,
            'unit': 'Ra μm',
            'aql_percentage': 4.0,
            'measurement_equipment': 'Surface Roughness Tester',
            'measurement_count': 5
        },
        
        # ========== HC012AB (7 個檢驗項目) ==========
        {
            'model_number': 'HC012AB',
            'item_number': 1,
            'version_number': 1,
            'item_description': 'Main body length',
            'upper_limit': 42.5,
            'lower_limit': 41.5,
            'median': 42.0,
            'unit': 'mm',
            'aql_percentage': 2.5,
            'measurement_equipment': 'Digital Caliper',
            'measurement_count': 10
        },
        {
            'model_number': 'HC012AB',
            'item_number': 2,
            'version_number': 1,
            'item_description': 'Width measurement',
            'upper_limit': 28.2,
            'lower_limit': 27.8,
            'median': 28.0,
            'unit': 'mm',
            'aql_percentage': 2.5,
            'measurement_equipment': 'Digital Caliper',
            'measurement_count': 9
        },
        {
            'model_number': 'HC012AB',
            'item_number': 3,
            'version_number': 1,
            'item_description': 'Thickness control',
            'upper_limit': 5.5,
            'lower_limit': 4.5,
            'median': 5.0,
            'unit': 'mm',
            'aql_percentage': 2.5,
            'measurement_equipment': 'Thickness Gauge',
            'measurement_count': 8
        },
        {
            'model_number': 'HC012AB',
            'item_number': 4,
            'version_number': 1,
            'item_description': 'Hole diameter check',
            'upper_limit': 8.1,
            'lower_limit': 7.9,
            'median': 8.0,
            'unit': 'mm',
            'aql_percentage': 2.5,
            'measurement_equipment': 'Pin Gauge',
            'measurement_count': 7
        },
        {
            'model_number': 'HC012AB',
            'item_number': 5,
            'version_number': 1,
            'item_description': 'Weight verification',
            'upper_limit': 35.0,
            'lower_limit': 30.0,
            'median': 32.5,
            'unit': 'g',
            'aql_percentage': 2.5,
            'measurement_equipment': 'Precision Scale',
            'measurement_count': 6
        },
        {
            'model_number': 'HC012AB',
            'item_number': 6,
            'version_number': 1,
            'item_description': 'Hardness testing',
            'upper_limit': 65,
            'lower_limit': 55,
            'median': 60,
            'unit': 'HRC',
            'aql_percentage': 2.5,
            'measurement_equipment': 'Hardness Tester',
            'measurement_count': 5
        },
        {
            'model_number': 'HC012AB',
            'item_number': 7,
            'version_number': 1,
            'item_description': 'Color uniformity check',
            'upper_limit': 2.0,
            'lower_limit': 0.5,
            'median': 1.25,
            'unit': 'ΔE',
            'aql_percentage': 2.5,
            'measurement_equipment': 'Colorimeter',
            'measurement_count': 8
        }
    ]
    
    print("\n📊 準備插入的標準數據:")
    print(f"{'型號':<15} {'項目數':<8} {'描述範例'}")
    print("-" * 60)
    print(f"{'HC677LG':<15} {'3項':<8} Motor Length, Pinion position...")
    print(f"{'1632-PFH0088':<15} {'4項':<8} Overall Length, Diameter...")
    print(f"{'HC012AB':<15} {'7項':<8} Main body, Width, Thickness...")
    print(f"\n總計: {len(standards_data)} 筆標準記錄")
    
    # 確認插入
    choice = input("\n確定要插入這些標準數據嗎? (y/n): ").strip().lower()
    if choice != 'y':
        print("❌ 操作取消")
        return False
    
    # 插入數據
    print("\n🔄 正在插入標準數據...")
    
    insert_query = """
        INSERT INTO [standards] 
        ([model_number], [item_number], [version_number], [item_description], 
         [upper_limit], [lower_limit], [median], [unit], [aql_percentage], 
         [measurement_equipment], [measurement_count])
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    
    success_count = 0
    
    for standard in standards_data:
        try:
            params = (
                standard['model_number'],
                standard['item_number'],
                standard['version_number'],
                standard['item_description'],
                standard['upper_limit'],
                standard['lower_limit'],
                standard['median'],
                standard['unit'],
                standard['aql_percentage'],
                standard['measurement_equipment'],
                standard['measurement_count']
            )
            
            rowcount = execute_non_query(insert_query, params)
            if rowcount > 0:
                success_count += 1
                print(f"✅ {standard['model_number']} - 項目 {standard['item_number']}: {standard['item_description']}")
            else:
                print(f"❌ {standard['model_number']} - 項目 {standard['item_number']}: 插入失敗")
                
        except Exception as e:
            print(f"❌ {standard['model_number']} - 項目 {standard['item_number']}: {e}")
    
    print(f"\n🎉 插入完成！成功: {success_count}/{len(standards_data)}")
    
    # 驗證結果
    print("\n📊 驗證結果:")
    for model in ['HC677LG', '1632-PFH0088', 'HC012AB']:
        try:
            count_query = "SELECT COUNT(*) FROM [standards] WHERE [model_number] = ?"
            result = execute_query(count_query, (model,))
            count = result[0][0] if result else 0
            print(f"  - {model}: {count} 個檢驗項目")
        except Exception as e:
            print(f"  - {model}: 查詢失敗 ({e})")
    
    return success_count == len(standards_data)

if __name__ == "__main__":
    print("🔧 檢驗標準數據生成器")
    print("=" * 80)
    print("將生成以下型號的檢驗標準:")
    print("  - HC677LG: 3個檢驗項目")
    print("  - 1632-PFH0088: 4個檢驗項目") 
    print("  - HC012AB: 7個檢驗項目")
    print("  - 總計: 14筆標準記錄")
    print("=" * 80)
    
    success = generate_standards_data()
    
    if success:
        print("\n✅ 所有標準數據生成完成！")
        print("現在可以使用這些型號創建工作訂單和測量記錄了。")
    else:
        print("\n❌ 標準數據生成不完整，請檢查錯誤信息。")
