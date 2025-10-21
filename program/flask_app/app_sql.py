#!/usr/bin/env python3
"""
OIR P12 Flask 應用程式
使用 SQL Server 2022 數據庫的檢驗報告系統
"""

from flask import Flask, render_template, request, jsonify, send_file, flash, redirect, url_for
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os
from werkzeug.utils import secure_filename
import io
from openpyxl import Workbook
from database_config import execute_non_query, execute_query
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows

# 導入 SQL Server 數據模型
from sql_data_models import SQLDataProcessor, SQLReportGenerator, MeasurementValidator
# 導入翻譯模組
from translations import get_all_translations
import logging

# 配置日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 自定義JSON編碼器，處理NaN值
class NaNJSONEncoder(json.JSONEncoder):
    def encode(self, obj):
        if isinstance(obj, dict):
            return super().encode({k: None if pd.isna(v) else v for k, v in obj.items()})
        elif isinstance(obj, list):
            return super().encode([None if pd.isna(item) else item for item in obj])
        return super().encode(obj)

app = Flask(__name__)
app.secret_key = 'CHANGE-THIS-TO-A-RANDOM-SECRET-KEY-IN-PRODUCTION'
app.json_encoder = NaNJSONEncoder

# 配置
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'xlsx', 'xls'}
# 使用相對路徑，自動適應不同用戶環境
# 從 app_sql.py → flask_app/ → program/ → P12_demo/
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 回到 P12_demo 根目錄
EXCEL_REPORT_FOLDER = os.path.join(BASE_DIR, 'excel_report')
TEMPLATE_PATH = os.path.join(BASE_DIR, 'template', 'template.xlsx')


app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 確保目錄存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(EXCEL_REPORT_FOLDER, exist_ok=True)

# 日誌輸出路徑信息（方便檢查）
logger.info("=" * 60)
logger.info("📁 路徑配置:")
logger.info(f"   BASE_DIR: {BASE_DIR}")
logger.info(f"   EXCEL_REPORT_FOLDER: {EXCEL_REPORT_FOLDER}")
logger.info(f"   TEMPLATE_PATH: {TEMPLATE_PATH}")
logger.info(f"   模板檔案存在: {os.path.exists(TEMPLATE_PATH)}")
logger.info("=" * 60)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

class SQLOIRDataManager:
    """SQL Server OIR 數據管理器"""
    
    def __init__(self):
        self.data_processor = SQLDataProcessor()
        self.report_generator = SQLReportGenerator(self.data_processor)
        logger.info("🔧 SQL Server OIR 數據管理器初始化完成")
    
    def get_ois_list(self, date_filter: str = None):
        """獲取所有OIS編號列表"""
        work_orders = self.data_processor.get_work_orders(date_filter)
        return [wo['ois_number'] for wo in work_orders]
    
    def get_ois_info(self, ois_number: str):
        """獲取特定OIS的信息"""
        return self.data_processor.get_work_order_by_ois(ois_number)
    
    def get_standards_for_model(self, model_number: str, version_number: int = 1):
        """獲取特定型號的標準，簡單版本處理"""
        standards = self.data_processor.get_standards(model_number, version_number)
        
        # 確保上下限正確性
        for standard in standards:
            upper_limit = standard.get('upper_limit')
            lower_limit = standard.get('lower_limit')
            if upper_limit is not None and lower_limit is not None and upper_limit < lower_limit:
                logger.warning(f"⚠️ 自動修正項目 {standard.get('item_number')} 的上下限: {upper_limit} <-> {lower_limit}")
                standard['upper_limit'], standard['lower_limit'] = lower_limit, upper_limit
        
        return standards
    
    def save_measurements(self, ois_number: str, measurements_data: dict):
        """保存測量數據到 SQL Server"""
        try:
            # 獲取工作訂單信息
            work_order = self.data_processor.get_work_order_by_ois(ois_number)
            if not work_order:
                raise ValueError(f"找不到工作訂單: {ois_number}")
            
            model_number = work_order['model_number']
            
            # 準備測量記錄
            measurements = []
            for item_number, item_data in measurements_data.items():
                version_number = item_data.get('version_number', 1)
                values = item_data.get('values', [])
                
                for index, value in enumerate(values, 1):
                    if value is not None and value != '':
                        measurements.append({
                            'ois_number': ois_number,
                            'model_number': model_number,
                            'item_number': int(item_number),
                            'version_number': version_number,
                            'measurement_index': index,
                            'value': float(value)
                        })
            
            # 插入測量數據
            success = self.data_processor.insert_measurements(measurements)
            
            if success:
                logger.info(f"✅ 成功保存 {len(measurements)} 個測量記錄")
                return True
            else:
                logger.error(f"❌ 保存測量數據失敗")
                return False
                
        except Exception as e:
            logger.error(f"❌ 保存測量數據時出錯: {e}")
            return False
    
    def generate_report(self, ois_number: str):
        """生成檢驗報告"""
        try:
            return self.report_generator.generate_inspection_report(ois_number)
        except Exception as e:
            logger.error(f"❌ 生成報告失敗: {e}")
            raise

# 全局數據管理器
data_manager = SQLOIRDataManager()

@app.route('/')
def index():
    """主頁 - 數據輸入頁面"""
    # 預設不載入任何 OIS 編號，等用戶選擇日期後再動態載入
    logger.info("✅ 載入首頁，等待用戶選擇日期來載入對應的 OIS 編號")
    # 獲取語言參數，預設為繁體中文
    lang = request.args.get('lang', 'zh-TW')
    translations = get_all_translations(lang)
    return render_template('data_input.html', ois_list=[], translations=translations, current_lang=lang)

@app.route('/api/work_orders')
def get_work_orders():
    """API: 獲取工作訂單列表"""
    try:
        date_filter = request.args.get('date')
        work_orders = data_manager.data_processor.get_work_orders(date_filter)
        
        return jsonify({
            'success': True,
            'work_orders': work_orders
        })
    except Exception as e:
        logger.error(f"❌ 獲取工作訂單失敗: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ois_list')
def get_ois_list():
    """API: 根據日期獲取 OIS 編號列表"""
    try:
        date_filter = request.args.get('date')
        ois_list = data_manager.get_ois_list(date_filter)
        
        logger.info(f"✅ 根據日期 '{date_filter}' 獲取到 {len(ois_list)} 個 OIS 編號")
        logger.info(f"📋 OIS 編號列表: {ois_list}")
        
        return jsonify({
            'success': True,
            'ois_list': ois_list,
            'date_filter': date_filter
        })
    except Exception as e:
        logger.error(f"❌ 獲取 OIS 列表失敗: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/check_existing_report/<ois_number>')
def check_existing_report(ois_number):
    """API: 檢查 OIS 編號是否已有報告"""
    try:
        # 快速檢查 files 表中是否有該 OIS 的報告
        check_query = """
            SELECT COUNT(*) as report_count, 
                   MAX(uploaded_at) as latest_report_date
            FROM files 
            WHERE file_name LIKE ?
        """
        
        search_pattern = f"%{ois_number}%"
        result = execute_query(check_query, (search_pattern,))
        
        if result:
            count = result[0].report_count
            latest_date = result[0].latest_report_date
            
            return jsonify({
                'success': True,
                'has_existing_report': count > 0,
                'report_count': count,
                'latest_report_date': str(latest_date) if latest_date else None,
                'ois_number': ois_number
            })
        else:
            return jsonify({
                'success': True,
                'has_existing_report': False,
                'report_count': 0,
                'latest_report_date': None,
                'ois_number': ois_number
            })
            
    except Exception as e:
        logger.error(f"❌ 檢查現有報告失敗: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ois/<ois_number>')
def get_ois_info(ois_number):
    """API: 獲取特定OIS信息和對應的檢驗標準"""
    try:
        ois_info = data_manager.get_ois_info(ois_number)
        
        if ois_info:
            # 獲取對應的檢驗標準
            model_number = ois_info['model_number']
            
            # 獲取可用版本和警告
            available_versions, version_warnings = data_manager.data_processor.get_available_versions(model_number)
            latest_version = available_versions[0] if available_versions else 1
            
            # 獲取最新版本的標準
            standards = data_manager.get_standards_for_model(model_number, latest_version)
            
            return jsonify({
                'success': True,
                'ois_info': ois_info,
                'standards': standards,
                'model_number': model_number,
                'lot_number': ois_info['lot_number'],
                'shipment_size': ois_info['shipment_size'],
                'location': ois_info['location'],
                'operator': ois_info['operator'],
                'available_versions': available_versions,
                'current_version': latest_version,
                'version_warnings': version_warnings
            })
        else:
            return jsonify({
                'success': False,
                'error': f'找不到OIS編號: {ois_number}'
            }), 404
            
    except Exception as e:
        logger.error(f"❌ 獲取OIS信息失敗: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/standards/<model_number>')
def get_standards(model_number):
    """API: 獲取檢驗標準"""
    try:
        version_number = request.args.get('version', 1, type=int)
        standards = data_manager.get_standards_for_model(model_number, version_number)
        
        return jsonify({
            'success': True,
            'standards': standards
        })
        
    except Exception as e:
        logger.error(f"❌ 獲取檢驗標準失敗: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/submit_measurements', methods=['POST'])
def submit_measurements():
    """API: 提交測量數據"""
    try:
        data = request.get_json()
        ois_number = data.get('ois_number')
        measurements_data = data.get('measurements')
        
        if not ois_number or not measurements_data:
            return jsonify({
                'success': False,
                'error': '缺少必要參數'
            }), 400
        
        # 保存測量數據
        success = data_manager.save_measurements(ois_number, measurements_data)
        
        if success:
            # 生成報告
            report_data = data_manager.generate_report(ois_number)
            
            return jsonify({
                'success': True,
                'message': '測量數據保存成功',
                'report_data': report_data
            })
        else:
            return jsonify({
                'success': False,
                'error': '保存測量數據失敗'
            }), 500
            
    except Exception as e:
        logger.error(f"❌ 提交測量數據失敗: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/generate_report', methods=['POST'])
def generate_report_api():
    """API: 生成檢驗報告並返回 JSON 數據"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': '無效的請求數據'
            }), 400
            
        ois_number = data.get('ois_number')
        inspection_date = data.get('inspection_date')
        
        # 數據驗證和清理
        if not ois_number or ois_number == 'undefined':
            return jsonify({
                'success': False,
                'error': '請提供有效的 OIS 編號'
            }), 400
            
        # 清理 undefined 值
        cleaned_data = {}
        for key, value in data.items():
            if value == 'undefined' or value == 'null':
                cleaned_data[key] = None
            else:
                cleaned_data[key] = value
                
        logger.info(f"🔧 處理報告生成請求: OIS={ois_number}, Date={inspection_date}")
        logger.debug(f"📊 清理後的數據: {cleaned_data}")
        
        # 首先保存測量數據到數據庫
        measurements_data = cleaned_data.get('measurements', {})
        if measurements_data:
            logger.info(f"💾 保存測量數據到數據庫...")
            
            # 轉換前端數據格式為後端需要的格式
            formatted_measurements = {}
            selected_version = cleaned_data.get('version_number', 1)
            logger.info(f"📋 使用版本號: {selected_version}")
            
            for item_number, values in measurements_data.items():
                formatted_measurements[str(item_number)] = {
                    'version_number': selected_version, # 使用選定的版本號
                    'values': values
                }
            
            logger.info(f"📊 轉換後的測量數據: {formatted_measurements}")
            
            # 保存測量數據
            save_success = data_manager.save_measurements(ois_number, formatted_measurements)
            if save_success:
                logger.info(f"✅ 測量數據保存成功")
            else:
                logger.warning(f"⚠️ 測量數據保存失敗，但繼續生成報告")
        
        # 生成報告數據
        logger.info(f"🔄 開始生成報告數據 for OIS: {ois_number}")
        try:
            report_data = data_manager.generate_report(ois_number)
            logger.info(f"✅ 報告數據生成成功，項目數: {len(report_data.get('report_items', [])) if report_data else 0}")
        except Exception as report_error:
            logger.error(f"❌ 生成報告數據失敗: {report_error}")
            logger.error(f"❌ 錯誤類型: {type(report_error).__name__}")
            import traceback
            logger.error(f"❌ 完整錯誤堆棧: {traceback.format_exc()}")
            raise
        
        if report_data:
            # 使用模板文件生成 Excel 報告
            from openpyxl import load_workbook
            import shutil
            
            # 使用正確的模板路徑
            template_path = TEMPLATE_PATH
            logger.info(f"📋 使用模板路徑: {template_path}")
            logger.info(f"📁 模板文件存在: {os.path.exists(template_path)}")
            
            if template_path and os.path.exists(template_path):
                try:
                    # 載入模板
                    logger.info(f"📋 正在載入模板文件...")
                    wb = load_workbook(template_path)
                    ws = wb.active
                    logger.info(f"✅ 模板載入成功，工作表名稱: {ws.title}")
                    logger.info(f"📏 模板尺寸: {ws.max_row}行 x {ws.max_column}列")
                except PermissionError:
                    logger.error("❌ 模板文件被鎖定，請關閉 Excel 中的 template.xlsx 文件")
                    return jsonify({
                        'success': False,
                        'error': '模板文件被鎖定，請關閉 Excel 中的 template.xlsx 文件後重試'
                    }), 500
                except Exception as load_error:
                    logger.error(f"❌ 載入模板失敗: {load_error}")
                    return jsonify({
                        'success': False,
                        'error': f'載入模板失敗: {load_error}'
                    }), 500
                
                # 填入工作訂單信息到模板中
                work_order = report_data['work_order']
                
                # 填入基本信息到模板指定位置
                try:
                    # 填入基本信息（按照你之前提供的位置）
                    ws['D3'] = work_order.get('model_number', '')      # Model Number
                    ws['D4'] = work_order.get('ois_number', '')        # Order No. (OIS編號)
                    ws['D5'] = work_order.get('shipment_size', '')     # Shipment Size 出貨數量
                    ws['D6'] = work_order.get('lot_number', '')        # Lot No. 批號
                    
                    # 日期和檢測信息
                    ws['L3'] = work_order.get('work_order_date', '')   # Date 日期
                    ws['L4'] = work_order.get('operator', '')          # Inspected By 測量人
                    ws['L5'] = work_order.get('location', '')          # Location 位置
                    ws['L6'] = work_order.get('ois_number', '')        # OIS No. OIS編號
                    
                    logger.info(f"✅ 成功填入基本信息: 型號={work_order.get('model_number')}, OIS={work_order.get('ois_number')}")
                except Exception as basic_info_error:
                    logger.error(f"❌ 填入基本信息失敗: {basic_info_error}")
                
                try:
                    # 只填入測量數據（從第9行開始，因為第8行是表頭）
                    start_row = 9
                    logger.info(f"📊 開始填入 {len(report_data['report_items'])} 個檢驗項目")
                    
                    for i, item in enumerate(report_data['report_items']):
                        row = start_row + i
                        
                        # 只填入必要的數據
                        item_no = item['item_number']
                        description = item['item_description']
                        measurements = item.get('measurements', [])
                        
                        logger.info(f"📝 填入項目 {item_no}: {description}, 測量數: {len(measurements)}")
                        
                        ws[f'A{row}'] = item_no        # Item No.
                        ws[f'B{row}'] = description    # Standard (描述)
                        
                        # 填入測量值，根據 measurement_count 限制數量
                        measurement_count = item.get('measurement_count', 10)  # 獲取該項目的測量點數量
                        actual_points = min(measurement_count, len(measurements), 10)  # 不超過10個測量點
                        
                        logger.info(f"   測量點數量: 需要={measurement_count}, 實際數據={len(measurements)}, 填入={actual_points}")
                        
                        for j in range(actual_points):  # 只填入應該有的測量點數量
                            col_letter = chr(ord('C') + j)  # C, D, E, F, G, H, I, J, K, L
                            if j < len(measurements):
                                value = round(measurements[j], 4)
                                ws[f'{col_letter}{row}'] = value
                                logger.debug(f"   {col_letter}{row} = {value}")
                        
                        # 清空多餘的欄位（如果有的話）
                        for j in range(actual_points, 10):
                            col_letter = chr(ord('C') + j)
                            ws[f'{col_letter}{row}'] = None
                        
                        # 添加 Accept/Reject 結果 (M和N欄)
                        upper_limit = item.get('upper_limit')
                        lower_limit = item.get('lower_limit')
                        
                        # 檢查所有測量值是否都通過
                        all_pass = True
                        for j in range(actual_points):
                            if j < len(measurements):
                                value = measurements[j]
                                # 檢查是否在上下限內
                                if upper_limit is not None and value > upper_limit:
                                    all_pass = False
                                    break
                                if lower_limit is not None and value < lower_limit:
                                    all_pass = False
                                    break
                        
                        # 在 M 欄填入 Accept 結果
                        if all_pass:
                            ws[f'M{row}'] = '✓'  # 黑色勾
                        else:
                            ws[f'M{row}'] = ''  # Accept 欄位空白
                        
                        # 在 N 欄填入 Reject 結果
                        if not all_pass:
                            ws[f'N{row}'] = '✗'  # 黑色叉
                        else:
                            ws[f'N{row}'] = ''  # Reject 欄位空白
                        
                        logger.info(f"   結果: {'Accept ✓' if all_pass else 'Reject ✗'}")
                    
                    logger.info(f"✅ 成功填入 {len(report_data['report_items'])} 個項目到模板")
                except Exception as template_error:
                    logger.warning(f"⚠️ 使用模板時出現問題: {template_error}")
                    logger.info("🔄 改為使用預設格式")
                    # 如果模板有問題，回到原始方法
                    wb = Workbook()
                    ws = wb.active
                    ws['A1'] = "OIR 檢驗報告 (預設格式)"
            else:
                logger.warning(f"⚠️ 找不到模板文件: {template_path}")
                logger.info("🔄 使用預設格式")
                # 如果找不到模板，使用簡單格式
                wb = Workbook()
                ws = wb.active
                ws['A1'] = "OIR 檢驗報告 (無模板)"
            
            # 保存Excel文件
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"OIR_Report_{ois_number}_{timestamp}.xlsx"
            filepath = os.path.join(EXCEL_REPORT_FOLDER, filename)
            wb.save(filepath)
            
            logger.info(f"✅ 成功生成報告: {ois_number}")
            logger.info(f"📁 報告保存至: {filepath}")
            
            # 保存報告到數據庫 files 表
            try:
                logger.info(f"💾 保存報告到 files 表...")
                with open(filepath, 'rb') as file:
                    file_data = file.read()
                    
                # 插入到 files 表
                insert_query = """
                    INSERT INTO [files] (file_name, mime_type, data)
                    VALUES (?, ?, ?)
                """
                result = execute_non_query(insert_query, (filename, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', file_data))
                
                if result > 0:
                    logger.info(f"✅ 報告已保存到 files 表: {filename}")
                else:
                    logger.warning(f"⚠️ 保存報告到 files 表失敗")
                    
            except Exception as files_error:
                logger.error(f"❌ 保存報告到 files 表時出錯: {files_error}")
            
            return jsonify({
                'success': True,
                'message': '報告生成成功並已保存到系統',
                'report_data': report_data,
                'ois_number': ois_number,
                'inspection_date': inspection_date,
                'filename': filename,
                'saved_to_folder': True,
                'saved_to_database': True
            })
        else:
            return jsonify({
                'success': False,
                'error': '無法生成報告，請檢查數據是否完整'
            }), 400
            
    except Exception as e:
        logger.error(f"❌ 生成報告失敗: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/validate_measurement', methods=['POST'])
def validate_measurement():
    """API: 驗證測量值"""
    try:
        data = request.get_json()
        value = data.get('value')
        upper_limit = data.get('upper_limit')
        lower_limit = data.get('lower_limit')
        
        if value is None:
            return jsonify({
                'success': False,
                'error': '無效的測量值'
            }), 400
        
        validation_result = MeasurementValidator.validate_measurement(
            float(value), 
            float(upper_limit) if upper_limit is not None else float('inf'),
            float(lower_limit) if lower_limit is not None else float('-inf')
        )
        
        return jsonify({
            'success': True,
            'validation': validation_result
        })
        
    except Exception as e:
        logger.error(f"❌ 驗證測量值失敗: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/check_report_status/<filename>')
def check_report_status(filename):
    """API: 檢查報告檔案狀態"""
    try:
        filepath = os.path.join(EXCEL_REPORT_FOLDER, filename)
        
        file_exists = os.path.exists(filepath)
        
        # 檢查是否在數據庫中
        from database_config import execute_query
        db_query = "SELECT COUNT(*) as count FROM files WHERE file_name = ?"
        db_result = execute_query(db_query, (filename,))
        in_database = db_result[0].count > 0 if db_result else False
        
        return jsonify({
            'success': True,
            'filename': filename,
            'file_exists': file_exists,
            'in_database': in_database,
            'message': f'報告已保存到系統 (檔案: {"✅" if file_exists else "❌"}, 資料庫: {"✅" if in_database else "❌"})'
        })
        
    except Exception as e:
        logger.error(f"❌ 檢查報告狀態失敗: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/generate_excel_report/<ois_number>')
def generate_excel_report(ois_number):
    """API: 生成Excel報告"""
    try:
        # 生成報告數據
        report_data = data_manager.generate_report(ois_number)
        
        # 使用模板文件生成 Excel 報告
        from openpyxl import load_workbook
        
        template_path = TEMPLATE_PATH
        logger.info(f"📋 使用模板路徑: {template_path}")
        logger.info(f"📁 模板文件存在: {os.path.exists(template_path)}")
        
        if os.path.exists(template_path):
            # 載入模板
            logger.info(f"📋 使用模板文件: {template_path}")
            wb = load_workbook(template_path)
            ws = wb.active
            
            # 填入工作訂單信息到模板中
            work_order = report_data['work_order']
            
            # 填入基本信息到模板指定位置
            try:
                # 填入基本信息（按照你之前提供的位置）
                ws['D3'] = work_order.get('model_number', '')      # Model Number
                ws['D4'] = work_order.get('ois_number', '')        # Order No. (OIS編號)
                ws['D5'] = work_order.get('shipment_size', '')     # Shipment Size 出貨數量
                ws['D6'] = work_order.get('lot_number', '')        # Lot No. 批號
                
                # 日期和檢測信息
                ws['L3'] = work_order.get('work_order_date', '')   # Date 日期
                ws['L4'] = work_order.get('operator', '')          # Inspected By 測量人
                ws['L5'] = work_order.get('location', '')          # Location 位置
                ws['L6'] = work_order.get('ois_number', '')        # OIS No. OIS編號
                
                logger.info(f"✅ 成功填入基本信息到模板")
            except Exception as basic_info_error:
                logger.error(f"❌ 填入基本信息失敗: {basic_info_error}")
            
            try:
                # 只填入測量數據（從第9行開始，因為第8行是表頭）
                start_row = 9
                for i, item in enumerate(report_data['report_items']):
                    row = start_row + i
                    
                    # 只填入必要的數據
                    ws[f'A{row}'] = item['item_number']        # Item No.
                    ws[f'B{row}'] = item['item_description']   # Standard (描述)
                    
                    # 填入測量值，根據 measurement_count 限制數量
                    measurements = item.get('measurements', [])
                    measurement_count = item.get('measurement_count', 10)  # 獲取該項目的測量點數量
                    actual_points = min(measurement_count, len(measurements), 10)  # 不超過10個測量點
                    
                    for j in range(actual_points):  # 只填入應該有的測量點數量
                        col_letter = chr(ord('C') + j)  # C, D, E, F, G, H, I, J, K, L
                        if j < len(measurements):
                            ws[f'{col_letter}{row}'] = round(measurements[j], 4)
                    
                    # 清空多餘的欄位（如果有的話）
                    for j in range(actual_points, 10):
                        col_letter = chr(ord('C') + j)
                        ws[f'{col_letter}{row}'] = None
                    
                    # 添加 Accept/Reject 結果 (M和N欄)
                    upper_limit = item.get('upper_limit')
                    lower_limit = item.get('lower_limit')
                    
                    # 檢查所有測量值是否都通過
                    all_pass = True
                    for j in range(actual_points):
                        if j < len(measurements):
                            value = measurements[j]
                            # 檢查是否在上下限內
                            if upper_limit is not None and value > upper_limit:
                                all_pass = False
                                break
                            if lower_limit is not None and value < lower_limit:
                                all_pass = False
                                break
                    
                    # 在 M 欄填入 Accept 結果
                    if all_pass:
                        ws[f'M{row}'] = '✓'  # 黑色勾
                    else:
                        ws[f'M{row}'] = ''  # Accept 欄位空白
                    
                    # 在 N 欄填入 Reject 結果
                    if not all_pass:
                        ws[f'N{row}'] = '✗'  # 黑色叉
                    else:
                        ws[f'N{row}'] = ''  # Reject 欄位空白
            except Exception as template_error:
                logger.warning(f"⚠️ 使用模板時出現問題: {template_error}")
                # 如果模板有問題，使用簡單格式
                wb = Workbook()
                ws = wb.active
                ws.title = "檢驗報告 (預設格式)"
        else:
            logger.warning(f"⚠️ 找不到模板文件: {template_path}")
            # 如果找不到模板，使用簡單格式
            wb = Workbook()
            ws = wb.active
            ws.title = "檢驗報告 (無模板)"
        
        
        # 保存Excel文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"OIR_Report_{ois_number}_{timestamp}.xlsx"
        filepath = os.path.join(EXCEL_REPORT_FOLDER, filename)
        wb.save(filepath)
        
        # 保存報告到數據庫 files 表
        try:
            logger.info(f"💾 保存報告到 files 表...")
            with open(filepath, 'rb') as file:
                file_data = file.read()
                
            # 插入到 files 表
            insert_query = """
                INSERT INTO [files] (file_name, mime_type, data)
                VALUES (?, ?, ?)
            """
            result = execute_non_query(insert_query, (filename, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', file_data))
            
            if result > 0:
                logger.info(f"✅ 報告已保存到 files 表: {filename}")
            else:
                logger.warning(f"⚠️ 保存報告到 files 表失敗")
                
        except Exception as files_error:
            logger.error(f"❌ 保存報告到 files 表時出錯: {files_error}")
        
        # 返回成功訊息 (不下載檔案)
        return jsonify({
            'success': True,
            'message': '報告生成完成並已保存到系統',
            'filename': filename,
            'saved_to_folder': True,
            'saved_to_database': True
        })
        
    except Exception as e:
        logger.error(f"❌ 生成Excel報告失敗: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/health')
def health_check():
    """API: 健康檢查"""
    try:
        # 測試數據庫連接
        from database_config import DatabaseConfig
        db_status = DatabaseConfig.test_connection()
        
        return jsonify({
            'success': True,
            'status': 'healthy',
            'database': 'connected' if db_status else 'disconnected',
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"❌ 健康檢查失敗: {e}")
        return jsonify({
            'success': False,
            'status': 'unhealthy',
            'error': str(e)
        }), 500

@app.route('/api/translations/<lang>')
def get_translations(lang):
    """API: 獲取翻譯"""
    try:
        translations = get_all_translations(lang)
        return jsonify({
            'success': True,
            'translations': translations,
            'lang': lang
        })
    except Exception as e:
        logger.error(f"❌ 獲取翻譯失敗: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/favicon.ico')
def favicon():
    """處理 favicon 請求,避免 500 錯誤"""
    return '', 204  # 返回空內容,狀態碼 204 (No Content)

@app.errorhandler(404)
def not_found_error(error):
    """處理 404 錯誤"""
    return jsonify({
        'success': False,
        'error': 'Page not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """處理 500 錯誤"""
    logger.error(f"Internal server error: {error}")
    import traceback
    logger.error(f"詳細錯誤: {traceback.format_exc()}")
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500

if __name__ == '__main__':
    logger.info("🚀 啟動 OIR P12 Flask 應用程式 (SQL Server 版本)")
    logger.info("=" * 60)
    logger.info(f"📍 應用程式路徑: {os.getcwd()}")
    logger.info(f"🌐 訪問地址: http://localhost:5000")
    logger.info(f"🔧 調試模式: 已啟用")
    logger.info("=" * 60)
    logger.info("💡 功能說明:")
    logger.info("   - 數據輸入: http://localhost:5000/")
    logger.info("   - 健康檢查: http://localhost:5000/api/health")
    logger.info("   - Excel報告: 自動保存到 excel_report 資料夾")
    logger.info("=" * 60)
    logger.info("⚠️  注意事項:")
    logger.info("   - 使用 SQL Server 2022 數據庫")
    logger.info("   - 支援動態測量點數（依據標準配置）")
    logger.info("   - 自動生成 Excel 報告")
    logger.info("=" * 60)
    
    try:
        # 啟動Flask應用程式
        app.run(
            host='0.0.0.0',  # 允許外部訪問
            port=5000,       # 端口
            debug=True,      # 調試模式
            threaded=True    # 多線程支援
        )
    except KeyboardInterrupt:
        logger.info("\n👋 應用程式已停止")
    except Exception as e:
        logger.error(f"❌ 啟動失敗: {e}")
        exit(1)
