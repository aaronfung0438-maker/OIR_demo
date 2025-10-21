#!/usr/bin/env python3
"""
Generate measurement records data
Creates realistic measurement data for work orders with some out-of-spec values
"""

from database_config import execute_non_query, execute_query
import random
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_measurement_value(lower_limit, upper_limit, median, is_outlier=False):
    """Generate a realistic measurement value"""
    
    if is_outlier:
        # Create out-of-spec values (10% chance)
        if random.choice([True, False]):
            # Above upper limit
            return upper_limit + random.uniform(0.01, 0.2)
        else:
            # Below lower limit  
            return max(0, lower_limit - random.uniform(0.01, 0.2))
    else:
        # Normal values within spec (90% chance)
        # Generate values around median with normal distribution
        range_span = upper_limit - lower_limit
        std_dev = range_span * 0.15  # Standard deviation as 15% of range
        
        value = random.normalvariate(median, std_dev)
        
        # Ensure value is within reasonable bounds (slightly outside spec is OK)
        min_val = lower_limit - range_span * 0.1
        max_val = upper_limit + range_span * 0.1
        return max(min_val, min(max_val, value))

def generate_records():
    """Generate measurement records for work orders"""
    
    print("🔧 Generate Measurement Records")
    print("=" * 80)
    
    # Check current records count
    try:
        count_result = execute_query("SELECT COUNT(*) FROM [records]")
        current_count = count_result[0][0] if count_result else 0
        
        if current_count > 0:
            print(f"⚠️  Records table currently has {current_count} records")
            choice = input("Clear records table first? (y/n): ").strip().lower()
            if choice == 'y':
                deleted = execute_non_query("DELETE FROM [records]")
                execute_non_query("DBCC CHECKIDENT('records', RESEED, 0)")
                print(f"✅ Deleted {deleted} old records")
    except Exception as e:
        print(f"❌ Error checking existing data: {e}")
    
    # Get work orders and standards
    try:
        print("\n🔍 Fetching work orders and standards...")
        
        # Get work orders
        work_orders_query = """
            SELECT [ois_number], [model_number] 
            FROM [work_order] 
            ORDER BY [work_order_date] DESC
        """
        work_orders = execute_query(work_orders_query)
        
        # Get standards
        standards_query = """
            SELECT [model_number], [item_number], [version_number], 
                   [item_description], [upper_limit], [lower_limit], 
                   [median], [unit], [measurement_count]
            FROM [standards]
            ORDER BY [model_number], [item_number]
        """
        standards = execute_query(standards_query)
        
        print(f"📊 Found {len(work_orders)} work orders")
        print(f"📊 Found {len(standards)} standards")
        
        if not work_orders or not standards:
            print("❌ No work orders or standards found. Please generate them first.")
            return False
            
    except Exception as e:
        print(f"❌ Error fetching data: {e}")
        return False
    
    # Organize standards by model
    standards_by_model = {}
    for std in standards:
        model = std[0]
        if model not in standards_by_model:
            standards_by_model[model] = []
        standards_by_model[model].append({
            'item_number': std[1],
            'version_number': std[2],
            'item_description': std[3],
            'upper_limit': float(std[4]) if std[4] else 0,
            'lower_limit': float(std[5]) if std[5] else 0,
            'median': float(std[6]) if std[6] else 0,
            'unit': std[7],
            'measurement_count': std[8]
        })
    
    # Select work orders to generate records for (first 5)
    selected_work_orders = work_orders[:5]
    
    print(f"\n📋 Generating records for {len(selected_work_orders)} work orders:")
    for i, order in enumerate(selected_work_orders, 1):
        ois_number = order[0]
        model_number = order[1]
        item_count = len(standards_by_model.get(model_number, []))
        print(f"  {i}. {ois_number} ({model_number}) - {item_count} inspection items")
    
    # Prepare records data
    all_records = []
    
    for order in selected_work_orders:
        ois_number = order[0]
        model_number = order[1]
        
        model_standards = standards_by_model.get(model_number, [])
        
        for standard in model_standards:
            item_number = standard['item_number']
            version_number = standard['version_number']
            upper_limit = standard['upper_limit']
            lower_limit = standard['lower_limit']
            median = standard['median']
            measurement_count = standard['measurement_count']
            
            # Generate measurements for this item
            for measurement_index in range(1, measurement_count + 1):
                # 10% chance of outlier
                is_outlier = random.random() < 0.1
                
                value = generate_measurement_value(
                    lower_limit, upper_limit, median, is_outlier
                )
                
                record = {
                    'ois_number': ois_number,
                    'model_number': model_number,
                    'item_number': item_number,
                    'version_number': version_number,
                    'measurement_index': measurement_index,
                    'value': round(value, 4)
                }
                
                all_records.append(record)
    
    print(f"\n📊 Summary of records to generate:")
    
    # Statistics by model
    model_stats = {}
    outlier_count = 0
    
    for record in all_records:
        model = record['model_number']
        ois = record['ois_number']
        
        # Check if outlier
        model_standards = standards_by_model.get(model, [])
        for std in model_standards:
            if std['item_number'] == record['item_number']:
                if (record['value'] > std['upper_limit'] or 
                    record['value'] < std['lower_limit']):
                    outlier_count += 1
                break
        
        key = f"{model}"
        if key not in model_stats:
            model_stats[key] = set()
        model_stats[key].add(ois)
    
    for model, ois_set in model_stats.items():
        print(f"  - {model}: {len(ois_set)} work orders")
    
    print(f"\nTotal records: {len(all_records)}")
    print(f"Estimated outliers: {outlier_count} (~{outlier_count/len(all_records)*100:.1f}%)")
    
    # Confirm generation
    choice = input(f"\nGenerate {len(all_records)} measurement records? (y/n): ").strip().lower()
    if choice != 'y':
        print("❌ Operation cancelled")
        return False
    
    # Insert records
    print("\n🔄 Inserting measurement records...")
    
    insert_query = """
        INSERT INTO [records] 
        ([ois_number], [model_number], [item_number], [version_number], 
         [measurement_index], [value])
        VALUES (?, ?, ?, ?, ?, ?)
    """
    
    success_count = 0
    actual_outliers = 0
    
    for i, record in enumerate(all_records, 1):
        try:
            params = (
                record['ois_number'],
                record['model_number'],
                record['item_number'],
                record['version_number'],
                record['measurement_index'],
                record['value']
            )
            
            rowcount = execute_non_query(insert_query, params)
            if rowcount > 0:
                success_count += 1
                
                # Check if this is actually an outlier
                model_standards = standards_by_model.get(record['model_number'], [])
                for std in model_standards:
                    if std['item_number'] == record['item_number']:
                        if (record['value'] > std['upper_limit'] or 
                            record['value'] < std['lower_limit']):
                            actual_outliers += 1
                        break
                
                # Progress indicator
                if i % 20 == 0 or i == len(all_records):
                    print(f"✅ Progress: {i}/{len(all_records)} records inserted")
            else:
                print(f"❌ Failed to insert record {i}")
                
        except Exception as e:
            print(f"❌ Error inserting record {i}: {e}")
    
    print(f"\n🎉 Insertion complete! Success: {success_count}/{len(all_records)}")
    print(f"📊 Actual outliers: {actual_outliers} ({actual_outliers/success_count*100:.1f}%)")
    
    # Verification
    print("\n📊 Verification results:")
    try:
        # Total count
        total_count = execute_query("SELECT COUNT(*) FROM [records]")[0][0]
        print(f"  - Total records in database: {total_count}")
        
        # By work order
        ois_stats = execute_query("""
            SELECT [ois_number], COUNT(*) as count 
            FROM [records] 
            GROUP BY [ois_number] 
            ORDER BY [ois_number]
        """)
        
        print("  - Records by work order:")
        for row in ois_stats:
            print(f"    {row[0]}: {row[1]} measurements")
        
        # By model
        model_stats = execute_query("""
            SELECT [model_number], COUNT(*) as count 
            FROM [records] 
            GROUP BY [model_number] 
            ORDER BY [model_number]
        """)
        
        print("  - Records by model:")
        for row in model_stats:
            print(f"    {row[0]}: {row[1]} measurements")
            
    except Exception as e:
        print(f"  - Verification failed: {e}")
    
    return success_count == len(all_records)

def show_sample_records():
    """Show sample records with pass/fail status"""
    
    print("\n📋 Sample measurement records:")
    print("-" * 100)
    
    try:
        query = """
            SELECT TOP 10 
                r.[ois_number], r.[model_number], r.[item_number], 
                r.[measurement_index], r.[value],
                s.[item_description], s.[upper_limit], s.[lower_limit], s.[unit]
            FROM [records] r
            JOIN [standards] s ON r.[model_number] = s.[model_number] 
                AND r.[item_number] = s.[item_number] 
                AND r.[version_number] = s.[version_number]
            ORDER BY r.[ois_number], r.[item_number], r.[measurement_index]
        """
        
        results = execute_query(query)
        
        if results:
            print(f"{'OIS Number':<18} {'Model':<15} {'Item':<4} {'#':<3} {'Value':<8} {'Range':<15} {'Unit':<6} {'Status':<6}")
            print("-" * 100)
            
            for row in results:
                ois_number = row[0]
                model = row[1]
                item_num = row[2]
                measurement_idx = row[3]
                value = row[4]
                description = row[5]
                upper_limit = row[6]
                lower_limit = row[7]
                unit = row[8]
                
                # Determine pass/fail
                if lower_limit <= value <= upper_limit:
                    status = "PASS"
                else:
                    status = "FAIL"
                
                range_str = f"{lower_limit}-{upper_limit}"
                
                print(f"{ois_number:<18} {model:<15} {item_num:<4} {measurement_idx:<3} {value:<8.3f} {range_str:<15} {unit:<6} {status:<6}")
        else:
            print("❌ No records found")
            
    except Exception as e:
        print(f"❌ Query failed: {e}")

if __name__ == "__main__":
    print("🔧 Measurement Records Generator")
    print("=" * 80)
    print("Will generate realistic measurement data:")
    print("  - For the first 5 work orders")
    print("  - All inspection items per model")
    print("  - ~90% pass, ~10% fail (out of spec)")
    print("  - Estimated total: 150-200 records")
    print("=" * 80)
    
    print("\nChoose operation:")
    print("1. Generate new measurement records")
    print("2. View existing sample records")
    print("0. Exit")
    
    choice = input("\nSelect (0-2): ").strip()
    
    if choice == "1":
        success = generate_records()
        if success:
            print("\n✅ All measurement records generated successfully!")
            print("The database now has complete inspection data.")
            show_sample_records()
        else:
            print("\n❌ Record generation incomplete, please check error messages.")
    elif choice == "2":
        show_sample_records()
    elif choice == "0":
        print("👋 Exit")
    else:
        print("❌ Invalid choice")
