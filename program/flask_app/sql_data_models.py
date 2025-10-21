#!/usr/bin/env python3
"""
OIR P12 SQL Server 數據模型
替代原有的 Excel 數據處理器，使用 SQL Server 2022
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Union
from database_config import execute_query, execute_non_query, get_db_cursor
import logging

# 配置日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SQLDataProcessor:
    """SQL Server 數據處理器"""
    
    def __init__(self):
        """初始化 SQL 數據處理器"""
        logger.info("🔧 初始化 SQL Server 數據處理器")
        
    def get_work_orders(self, date_filter: str = None) -> List[Dict]:
        """獲取工作訂單列表
        
        Args:
            date_filter: 日期過濾器，格式 'YYYY-MM-DD'
        
        Returns:
            工作訂單列表
        """
        try:
            query = """
                SELECT 
                    work_order_date,
                    model_number,
                    ois_number,
                    lot_number,
                    shipment_size,
                    location,
                    operator,
                    timestamp
                FROM work_order
            """
            params = None
            
            if date_filter:
                # 使用 CAST 來比較日期部分，並添加調試信息
                logger.info(f"🔍 查詢日期過濾器: {date_filter}")
                query += " WHERE CAST(work_order_date AS DATE) = ?"
                params = (date_filter,)
            
            query += " ORDER BY work_order_date DESC, timestamp DESC"
            
            logger.info(f"🔍 執行查詢: {query}")
            logger.info(f"🔍 查詢參數: {params}")
            
            results = execute_query(query, params)
            
            logger.info(f"🔍 查詢返回結果數: {len(results) if results else 0}")
            
            work_orders = []
            for row in results:
                work_orders.append({
                    'work_order_date': row.work_order_date.strftime('%Y-%m-%d') if row.work_order_date else None,
                    'model_number': row.model_number,
                    'ois_number': row.ois_number,
                    'lot_number': row.lot_number,
                    'shipment_size': row.shipment_size,
                    'location': row.location,
                    'operator': row.operator,
                    'timestamp': row.timestamp.isoformat() if row.timestamp else None
                })
            
            logger.info(f"✅ 獲取到 {len(work_orders)} 個工作訂單")
            if work_orders:
                logger.info(f"📋 工作訂單 OIS 編號: {[wo['ois_number'] for wo in work_orders]}")
            
            return work_orders
            
        except Exception as e:
            logger.error(f"❌ 獲取工作訂單失敗: {e}")
            import traceback
            logger.error(f"❌ 錯誤詳情: {traceback.format_exc()}")
            return []
    
    def get_work_order_by_ois(self, ois_number: str) -> Optional[Dict]:
        """根據 OIS 編號獲取工作訂單
        
        Args:
            ois_number: OIS 編號
            
        Returns:
            工作訂單信息或 None
        """
        try:
            query = """
                SELECT 
                    work_order_date,
                    model_number,
                    ois_number,
                    lot_number,
                    shipment_size,
                    location,
                    operator,
                    timestamp
                FROM work_order
                WHERE ois_number = ?
            """
            
            results = execute_query(query, (ois_number,))
            
            if results:
                row = results[0]
                return {
                    'work_order_date': row.work_order_date.strftime('%Y-%m-%d') if row.work_order_date else None,
                    'model_number': row.model_number,
                    'ois_number': row.ois_number,
                    'lot_number': row.lot_number,
                    'shipment_size': row.shipment_size,
                    'location': row.location,
                    'operator': row.operator,
                    'timestamp': row.timestamp.isoformat() if row.timestamp else None
                }
            return None
            
        except Exception as e:
            logger.error(f"❌ 獲取工作訂單失敗 (OIS: {ois_number}): {e}")
            return None
    
    def get_standards(self, model_number: str = None, version_number: int = None) -> List[Dict]:
        """獲取檢驗標準數據
        
        Args:
            model_number: 型號過濾器
            version_number: 版本號過濾器
            
        Returns:
            檢驗標準列表
        """
        try:
            query = """
                SELECT 
                    model_number,
                    item_number,
                    version_number,
                    standard,
                    item_description,
                    upper_limit,
                    lower_limit,
                    median,
                    unit,
                    aql_percentage,
                    measurement_equipment,
                    measurement_count
                FROM standards
            """
            
            conditions = []
            params = []
            
            if model_number:
                conditions.append("model_number = ?")
                params.append(model_number)
            
            if version_number:
                conditions.append("version_number = ?")
                params.append(version_number)
            
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            
            query += " ORDER BY model_number, version_number, item_number"
            
            results = execute_query(query, tuple(params) if params else None)
            
            standards = []
            for row in results:
                standards.append({
                    'model_number': row.model_number,
                    'item_number': row.item_number,
                    'version_number': row.version_number,
                    'standard': row.standard,
                    'item_description': row.item_description,
                    'upper_limit': float(row.upper_limit) if row.upper_limit is not None else None,
                    'lower_limit': float(row.lower_limit) if row.lower_limit is not None else None,
                    'median': float(row.median) if row.median is not None else None,
                    'unit': row.unit,
                    'aql_percentage': float(row.aql_percentage) if row.aql_percentage is not None else None,
                    'measurement_equipment': row.measurement_equipment,
                    'measurement_count': row.measurement_count
                })
            
            logger.info(f"✅ 獲取到 {len(standards)} 個檢驗標準")
            return standards
            
        except Exception as e:
            logger.error(f"❌ 獲取檢驗標準失敗: {e}")
            return []
    
    def get_available_versions(self, model_number: str) -> tuple[List[int], List[str]]:
        """獲取某個型號的完整版本（所有項目都存在的版本）
        
        Args:
            model_number: 型號
            
        Returns:
            (完整版本號列表, 警告訊息列表)
        """
        try:
            # 獲取該型號的所有項目數量（基於版本1）
            item_count_query = """
                SELECT COUNT(DISTINCT item_number) as item_count
                FROM standards 
                WHERE model_number = ? AND version_number = 1
            """
            item_count_result = execute_query(item_count_query, (model_number,))
            expected_item_count = item_count_result[0].item_count if item_count_result else 0
            
            # 獲取所有版本的項目數量
            all_versions_query = """
                SELECT version_number, COUNT(DISTINCT item_number) as item_count
                FROM standards 
                WHERE model_number = ?
                GROUP BY version_number
                ORDER BY version_number DESC
            """
            
            all_results = execute_query(all_versions_query, (model_number,))
            
            complete_versions = []
            warnings = []
            
            for row in all_results:
                version_num = row.version_number
                item_count = row.item_count
                
                if item_count == expected_item_count:
                    complete_versions.append(version_num)
                    logger.info(f"✅ 版本 {version_num}: 完整 ({item_count}/{expected_item_count} 項目)")
                else:
                    warning_msg = f"⚠️ 版本 {version_num} 不完整: 只有 {item_count}/{expected_item_count} 個項目"
                    warnings.append(warning_msg)
                    logger.warning(warning_msg)
            
            if warnings:
                logger.warning(f"🚨 型號 {model_number} 有不完整的版本更新")
            
            complete_versions = complete_versions or [1]
            
            logger.info(f"✅ 型號 {model_number} 的完整版本: {complete_versions}")
            return complete_versions, warnings
            
        except Exception as e:
            logger.error(f"❌ 獲取版本列表失敗: {e}")
            return [1], []
    
    def get_records(self, ois_number: str = None, model_number: str = None) -> List[Dict]:
        """獲取測量記錄數據
        
        Args:
            ois_number: OIS 編號過濾器
            model_number: 型號過濾器
            
        Returns:
            測量記錄列表
        """
        try:
            query = """
                SELECT 
                    record_id,
                    ois_number,
                    model_number,
                    item_number,
                    version_number,
                    measurement_index,
                    value
                FROM records
            """
            
            conditions = []
            params = []
            
            if ois_number:
                conditions.append("ois_number = ?")
                params.append(ois_number)
            
            if model_number:
                conditions.append("model_number = ?")
                params.append(model_number)
            
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            
            query += " ORDER BY ois_number, item_number, measurement_index"
            
            results = execute_query(query, tuple(params) if params else None)
            
            records = []
            for row in results:
                records.append({
                    'record_id': row.record_id,
                    'ois_number': row.ois_number,
                    'model_number': row.model_number,
                    'item_number': row.item_number,
                    'version_number': row.version_number,
                    'measurement_index': row.measurement_index,
                    'value': float(row.value) if row.value is not None else None
                })
            
            logger.info(f"✅ 獲取到 {len(records)} 個測量記錄")
            return records
            
        except Exception as e:
            logger.error(f"❌ 獲取測量記錄失敗: {e}")
            return []
    
    def insert_work_order(self, work_order_data: Dict) -> bool:
        """插入新的工作訂單
        
        Args:
            work_order_data: 工作訂單數據
            
        Returns:
            是否成功
        """
        try:
            query = """
                INSERT INTO work_order 
                (work_order_date, model_number, ois_number, lot_number, 
                 shipment_size, location, operator)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            
            params = (
                work_order_data['work_order_date'],
                work_order_data['model_number'],
                work_order_data['ois_number'],
                work_order_data['lot_number'],
                work_order_data['shipment_size'],
                work_order_data['location'],
                work_order_data['operator']
            )
            
            rowcount = execute_non_query(query, params)
            
            if rowcount > 0:
                logger.info(f"✅ 成功插入工作訂單: {work_order_data['ois_number']}")
                return True
            else:
                logger.warning(f"⚠️ 插入工作訂單失敗: {work_order_data['ois_number']}")
                return False
                
        except Exception as e:
            logger.error(f"❌ 插入工作訂單失敗: {e}")
            return False
    
    def insert_measurements(self, measurements: List[Dict]) -> bool:
        """批量插入測量數據
        
        Args:
            measurements: 測量數據列表
            
        Returns:
            是否成功
        """
        try:
            query = """
                INSERT INTO records 
                (ois_number, model_number, item_number, version_number, 
                 measurement_index, value)
                VALUES (?, ?, ?, ?, ?, ?)
            """
            
            success_count = 0
            for measurement in measurements:
                params = (
                    measurement['ois_number'],
                    measurement['model_number'],
                    measurement['item_number'],
                    measurement['version_number'],
                    measurement['measurement_index'],
                    measurement['value']
                )
                
                rowcount = execute_non_query(query, params)
                if rowcount > 0:
                    success_count += 1
            
            logger.info(f"✅ 成功插入 {success_count}/{len(measurements)} 個測量記錄")
            return success_count == len(measurements)
            
        except Exception as e:
            logger.error(f"❌ 批量插入測量數據失敗: {e}")
            return False

class SQLReportGenerator:
    """SQL Server 報告生成器"""
    
    def __init__(self, data_processor: SQLDataProcessor):
        self.data_processor = data_processor
    
    def generate_inspection_report(self, ois_number: str) -> Dict:
        """生成檢驗報告數據
        
        Args:
            ois_number: OIS 編號
            
        Returns:
            報告數據字典
        """
        # 獲取工作訂單信息
        work_order = self.data_processor.get_work_order_by_ois(ois_number)
        
        if not work_order:
            raise ValueError(f"找不到OIS編號: {ois_number}")
        
        # 獲取記錄
        records = self.data_processor.get_records(ois_number)
        
        # 從記錄中取得版本號（使用最常見的版本）
        version_numbers = [record.get('version_number', 1) for record in records if record.get('version_number')]
        if version_numbers:
            # 使用最常見的版本號
            from collections import Counter
            version_number = Counter(version_numbers).most_common(1)[0][0]
            logger.info(f"📋 從記錄中檢測到版本號: {version_number}")
        else:
            version_number = 1
            logger.warning(f"⚠️ 未找到版本號，使用預設版本1")
        
        # 獲取對應版本的標準
        standards = self.data_processor.get_standards(work_order['model_number'], version_number)
        
        # 組織測量數據
        measurements_by_item = {}
        for record in records:
            item_number = record['item_number']
            if item_number not in measurements_by_item:
                measurements_by_item[item_number] = []
            measurements_by_item[item_number].append(record['value'])
        
        # 計算統計數據
        report_items = []
        for standard in standards:
            item_number = standard['item_number']
            measurements = measurements_by_item.get(item_number, [])
            
            if measurements:
                stats = self.calculate_statistics(measurements, standard)
                report_items.append({
                    'item_number': item_number,
                    'item_description': standard['standard'],  # Excel模板使用這個欄位作為Standard
                    'standard': standard['standard'],         # 新的standard欄位
                    'upper_limit': standard['upper_limit'],
                    'lower_limit': standard['lower_limit'],
                    'unit': standard['unit'],
                    'measurement_count': standard['measurement_count'],
                    'measurements': measurements,
                    'statistics': stats
                })
        
        return {
            'work_order': work_order,
            'report_items': report_items,
            'generated_at': datetime.now().isoformat()
        }
    
    def calculate_statistics(self, measurements: List[float], standard: Dict) -> Dict:
        """計算統計數據"""
        measurements = np.array([m for m in measurements if m is not None])
        
        if len(measurements) == 0:
            return {
                'count': 0,
                'mean': 0,
                'median': 0,
                'std': 0,
                'min': 0,
                'max': 0,
                'range': 0,
                'cv_percent': 0,
                'out_of_spec_count': 0,
                'pass_rate': 0,
                'result': 'NO_DATA'
            }
        
        stats = {
            'count': len(measurements),
            'mean': float(np.mean(measurements)),
            'median': float(np.median(measurements)),
            'std': float(np.std(measurements, ddof=1)) if len(measurements) > 1 else 0,
            'min': float(np.min(measurements)),
            'max': float(np.max(measurements)),
            'range': float(np.max(measurements) - np.min(measurements))
        }
        
        # 計算CV%
        if stats['mean'] != 0:
            stats['cv_percent'] = (stats['std'] / stats['mean']) * 100
        else:
            stats['cv_percent'] = 0
        
        # 檢查合格性
        upper_limit = standard.get('upper_limit')
        lower_limit = standard.get('lower_limit')
        
        out_of_spec_count = 0
        if upper_limit is not None and lower_limit is not None:
            out_of_spec = (measurements > upper_limit) | (measurements < lower_limit)
            out_of_spec_count = int(np.sum(out_of_spec))
        
        stats['out_of_spec_count'] = out_of_spec_count
        stats['pass_rate'] = (len(measurements) - out_of_spec_count) / len(measurements) * 100
        stats['result'] = 'PASS' if out_of_spec_count == 0 else 'FAIL'
        
        return stats

class MeasurementValidator:
    """測量數據驗證器（與原有版本相同）"""
    
    @staticmethod
    def validate_measurement(value: float, upper_limit: float, lower_limit: float) -> Dict:
        """驗證單個測量值"""
        result = {
            'value': value,
            'valid': True,
            'status': 'PASS',
            'message': ''
        }
        
        if pd.isna(value) or value is None:
            result['valid'] = False
            result['status'] = 'INVALID'
            result['message'] = '無效數值'
        elif upper_limit is not None and value > upper_limit:
            result['valid'] = False
            result['status'] = 'HIGH'
            result['message'] = f'超出上限 ({upper_limit})'
        elif lower_limit is not None and value < lower_limit:
            result['valid'] = False
            result['status'] = 'LOW'
            result['message'] = f'低於下限 ({lower_limit})'
        
        return result

# 測試函數
if __name__ == "__main__":
    print("🔧 測試 SQL Server 數據模型...")
    
    # 初始化數據處理器
    processor = SQLDataProcessor()
    
    # 測試獲取工作訂單
    work_orders = processor.get_work_orders()
    print(f"📋 工作訂單數量: {len(work_orders)}")
    
    # 測試獲取標準
    standards = processor.get_standards('HC677LG-1061539')
    print(f"📊 檢驗標準數量: {len(standards)}")
    
    # 如果有標準，顯示詳細信息
    if standards:
        print("標準詳細信息:")
        for std in standards:
            print(f"  - 項目 {std['item_number']}: {std['item_description']}")
            print(f"    範圍: {std['lower_limit']} - {std['upper_limit']} {std['unit']}")
    
    print("✅ SQL Server 數據模型測試完成")
