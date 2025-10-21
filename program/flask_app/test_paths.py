#!/usr/bin/env python3
"""
測試路徑配置是否正確
"""
import os

# 模擬 app_sql.py 的路徑計算
current_file = os.path.abspath(__file__)
print("=" * 80)
print("📁 路徑計算測試")
print("=" * 80)
print(f"當前檔案 (__file__): {current_file}")
print()

# 第一次 dirname
step1 = os.path.dirname(current_file)
print(f"第1次 dirname: {step1}")
print(f"  → 應該是: flask_app 資料夾")
print()

# 第二次 dirname
step2 = os.path.dirname(step1)
print(f"第2次 dirname: {step2}")
print(f"  → 應該是: program 資料夾")
print()

# 第三次 dirname
step3 = os.path.dirname(step2)
print(f"第3次 dirname: {step3}")
print(f"  → 應該是: P12_demo 資料夾 (根目錄)")
print()

BASE_DIR = step3
EXCEL_REPORT_FOLDER = os.path.join(BASE_DIR, 'excel_report')
TEMPLATE_PATH = os.path.join(BASE_DIR, 'template', 'template.xlsx')

print("=" * 80)
print("📋 最終路徑配置:")
print("=" * 80)
print(f"BASE_DIR: {BASE_DIR}")
print(f"EXCEL_REPORT_FOLDER: {EXCEL_REPORT_FOLDER}")
print(f"TEMPLATE_PATH: {TEMPLATE_PATH}")
print()

print("=" * 80)
print("✅ 驗證:")
print("=" * 80)
print(f"BASE_DIR 存在: {os.path.exists(BASE_DIR)}")
print(f"模板檔案存在: {os.path.exists(TEMPLATE_PATH)}")
print(f"excel_report 資料夾存在: {os.path.exists(EXCEL_REPORT_FOLDER)}")
print()

# 檢查是否在 program 資料夾裡
if 'program' in EXCEL_REPORT_FOLDER and EXCEL_REPORT_FOLDER.endswith('program\\excel_report'):
    print("❌ 錯誤! excel_report 在 program 資料夾裡!")
elif EXCEL_REPORT_FOLDER.endswith('P12_demo\\excel_report'):
    print("✅ 正確! excel_report 在 P12_demo 根目錄!")
else:
    print(f"⚠️ 路徑不太對: {EXCEL_REPORT_FOLDER}")

print("=" * 80)

