#!/usr/bin/env python3
"""
多語言翻譯模組
支援繁體中文、簡體中文、英文
"""

# 翻譯字典
TRANSLATIONS = {
    'zh-TW': {
        # 導航欄
        'system_title': 'OIR P12 檢驗系統',
        'data_input': '數據輸入',
        
        # 基本信息
        'basic_info': '基本信息',
        'inspection_date': '檢驗日期',
        'today': '今天',
        'yesterday': '昨天',
        'ois_number': 'OIS編號',
        'please_select': '請選擇',
        'model_number': '型號',
        'lot_number': '批號',
        'quantity': '數量',
        'location': '位置',
        'operator': '操作員',
        'version_number': '版本號',
        'version': '版本',
        
        # 測量數據
        'measurement_data': '測量數據',
        'item_no': 'Item No.',
        'standard': 'Standard',
        'upper_limit': 'Upper Limit',
        'lower_limit': 'Lower Limit',
        'unit': 'Unit',
        'accept': 'Acc',
        'reject': 'Rej',
        
        # 按鈕
        'fill_sample': '填入範例數據',
        'generate_report': '生成報告',
        'generating': '生成中...',
        
        # 訊息提示
        'loading': '載入中...',
        'load_failed': '載入失敗',
        'success': '成功',
        'error': '錯誤',
        'warning': '警告',
        
        # JavaScript 訊息
        'loaded_ois': '載入了 {count} 個 OIS 編號 (日期: {date})',
        'no_ois_found': '日期 {date} 沒有找到任何 OIS 編號',
        'load_ois_failed': '載入 OIS 編號失敗: {error}',
        'existing_report_warning': '⚠️ 該 OIS 已有 {count} 個報告，最新：{date}',
        'no_report_yet': '✅ OIS {ois} 尚無報告記錄',
        'version_switched': '已切換到版本 {version}',
        'version_switch_failed': '切換版本失敗: {error}',
        'sample_data_filled': '範例數據填入完成',
        'report_success': '報告生成成功！檔案已保存為 {filename}',
        'report_saved': '✅ 報告已保存至系統：\n\n📁 檔案位置: excel_report\\{filename}\n💾 資料庫: SQL Server files 表\n\n報告已完成，無需下載。',
        'report_failed': '報告生成失敗: {error}',
        'network_error': '生成報告時出錯，請檢查網絡連接',
        'select_ois_date': '請先選擇OIS編號和檢驗日期',
        'complete_all_data': '請完成所有測量數據的輸入',
        'select_ois': '請先選擇 OIS 編號',
        
        # Toast 訊息
        'inspection_data_input': '檢驗數據輸入',
    },
    
    'zh-CN': {
        # 导航栏
        'system_title': 'OIR P12 检验系统',
        'data_input': '数据输入',
        
        # 基本信息
        'basic_info': '基本信息',
        'inspection_date': '检验日期',
        'today': '今天',
        'yesterday': '昨天',
        'ois_number': 'OIS编号',
        'please_select': '请选择',
        'model_number': '型号',
        'lot_number': '批号',
        'quantity': '数量',
        'location': '位置',
        'operator': '操作员',
        'version_number': '版本号',
        'version': '版本',
        
        # 测量数据
        'measurement_data': '测量数据',
        'item_no': 'Item No.',
        'standard': 'Standard',
        'upper_limit': 'Upper Limit',
        'lower_limit': 'Lower Limit',
        'unit': 'Unit',
        'accept': 'Acc',
        'reject': 'Rej',
        
        # 按钮
        'fill_sample': '填入范例数据',
        'generate_report': '生成报告',
        'generating': '生成中...',
        
        # 消息提示
        'loading': '载入中...',
        'load_failed': '载入失败',
        'success': '成功',
        'error': '错误',
        'warning': '警告',
        
        # JavaScript 消息
        'loaded_ois': '载入了 {count} 个 OIS 编号 (日期: {date})',
        'no_ois_found': '日期 {date} 没有找到任何 OIS 编号',
        'load_ois_failed': '载入 OIS 编号失败: {error}',
        'existing_report_warning': '⚠️ 该 OIS 已有 {count} 个报告，最新：{date}',
        'no_report_yet': '✅ OIS {ois} 尚无报告记录',
        'version_switched': '已切换到版本 {version}',
        'version_switch_failed': '切换版本失败: {error}',
        'sample_data_filled': '范例数据填入完成',
        'report_success': '报告生成成功！档案已保存为 {filename}',
        'report_saved': '✅ 报告已保存至系统：\n\n📁 档案位置: excel_report\\{filename}\n💾 数据库: SQL Server files 表\n\n报告已完成，无需下载。',
        'report_failed': '报告生成失败: {error}',
        'network_error': '生成报告时出错，请检查网络连接',
        'select_ois_date': '请先选择OIS编号和检验日期',
        'complete_all_data': '请完成所有测量数据的输入',
        'select_ois': '请先选择 OIS 编号',
        
        # Toast 消息
        'inspection_data_input': '检验数据输入',
    },
    
    'en': {
        # Navigation
        'system_title': 'OIR P12 Inspection System',
        'data_input': 'Data Input',
        
        # Basic Information
        'basic_info': 'Basic Information',
        'inspection_date': 'Inspection Date',
        'today': 'Today',
        'yesterday': 'Yesterday',
        'ois_number': 'OIS Number',
        'please_select': 'Please Select',
        'model_number': 'Model Number',
        'lot_number': 'Lot Number',
        'quantity': 'Quantity',
        'location': 'Location',
        'operator': 'Operator',
        'version_number': 'Version Number',
        'version': 'Version',
        
        # Measurement Data
        'measurement_data': 'Measurement Data',
        'item_no': 'Item No.',
        'standard': 'Standard',
        'upper_limit': 'Upper Limit',
        'lower_limit': 'Lower Limit',
        'unit': 'Unit',
        'accept': 'Acc',
        'reject': 'Rej',
        
        # Buttons
        'fill_sample': 'Fill Sample Data',
        'generate_report': 'Generate Report',
        'generating': 'Generating...',
        
        # Messages
        'loading': 'Loading...',
        'load_failed': 'Load Failed',
        'success': 'Success',
        'error': 'Error',
        'warning': 'Warning',
        
        # JavaScript Messages
        'loaded_ois': 'Loaded {count} OIS numbers (Date: {date})',
        'no_ois_found': 'No OIS numbers found for date {date}',
        'load_ois_failed': 'Failed to load OIS numbers: {error}',
        'existing_report_warning': '⚠️ This OIS already has {count} reports, latest: {date}',
        'no_report_yet': '✅ OIS {ois} has no reports yet',
        'version_switched': 'Switched to version {version}',
        'version_switch_failed': 'Failed to switch version: {error}',
        'sample_data_filled': 'Sample data filled',
        'report_success': 'Report generated successfully! Saved as {filename}',
        'report_saved': '✅ Report saved to system:\n\n📁 File location: excel_report\\{filename}\n💾 Database: SQL Server files table\n\nReport completed, no download needed.',
        'report_failed': 'Failed to generate report: {error}',
        'network_error': 'Error generating report, please check network connection',
        'select_ois_date': 'Please select OIS number and inspection date first',
        'complete_all_data': 'Please complete all measurement data',
        'select_ois': 'Please select OIS number first',
        
        # Toast Messages
        'inspection_data_input': 'Inspection Data Input',
    }
}

def get_translation(key: str, lang: str = 'zh-TW', **kwargs) -> str:
    """
    獲取翻譯文字
    
    Args:
        key: 翻譯鍵值
        lang: 語言代碼 ('zh-TW', 'zh-CN', 'en')
        **kwargs: 格式化參數
    
    Returns:
        翻譯後的文字
    """
    # 如果語言不存在，使用預設語言
    if lang not in TRANSLATIONS:
        lang = 'zh-TW'
    
    # 獲取翻譯
    text = TRANSLATIONS[lang].get(key, key)
    
    # 如果有格式化參數，進行格式化
    if kwargs:
        try:
            text = text.format(**kwargs)
        except KeyError:
            pass
    
    return text

def get_all_translations(lang: str = 'zh-TW') -> dict:
    """
    獲取某個語言的所有翻譯
    
    Args:
        lang: 語言代碼
    
    Returns:
        翻譯字典
    """
    if lang not in TRANSLATIONS:
        lang = 'zh-TW'
    
    return TRANSLATIONS[lang]


