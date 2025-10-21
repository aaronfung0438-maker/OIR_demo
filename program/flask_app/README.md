# OIR P12 Flask 檢驗系統

基於Flask的動態檢驗報告生成系統，支援可變測量點數的Excel報告生成。

## 🌟 主要特性

- **動態測量點數**: 根據標準配置自動調整測量點數（最小10個，最大無限制）
- **Excel數據整合**: 直接讀取Excel數據庫文件
- **實時驗證**: 輸入數據即時驗證是否符合規格
- **專業報告**: 生成符合工業標準的檢驗報告
- **響應式UI**: 支援桌面和移動設備

## 📁 專案結構

```
flask_app/
├── app.py                 # 主應用程式
├── data_models.py         # 數據處理模型
├── report_generator.py    # 動態報告生成器
├── run.py                # 啟動腳本
├── requirements.txt      # 依賴套件
├── templates/           # HTML模板
│   ├── base.html        # 基礎模板
│   ├── data_input.html  # 數據輸入頁面
│   └── preview_report.html # 報告預覽頁面
└── static/             # 靜態文件
    ├── css/
    └── js/
```

## 🚀 快速開始

### 1. 安裝依賴

```bash
cd program/flask_app
pip install -r requirements.txt
```

### 2. 準備數據

確保Excel數據庫文件存在：
- 路徑: `../../database/OIR Database_P12.xlsx`
- 包含工作表: `work_orders`, `standards`, `records`

### 3. 啟動應用程式

```bash
python run.py
```

或者直接運行：

```bash
python app.py
```

### 4. 訪問系統

- 主頁（數據輸入）: http://localhost:5000
- 報告預覽: http://localhost:5000/preview

## 🔧 API 接口

### 獲取OIS信息
```
GET /api/ois/<ois_number>
```

### 獲取測量數據
```
GET /api/measurements/<ois_number>
```

### 保存測量數據
```
POST /api/save_measurements
Content-Type: application/json

{
  "ois_number": "OIS001",
  "measurements": {...}
}
```

### 生成報告
```
POST /api/generate_report
Content-Type: application/json

{
  "report_data": {...}
}
```

### 下載報告
```
GET /api/download_report
```

## 💡 動態測量點功能

系統會自動檢測每個型號的最大測量點數：

1. **讀取標準配置**: 從`standards`表獲取每個項目的`measurement_count`
2. **計算最大值**: 找出所有項目中的最大測量點數
3. **動態生成界面**: 根據最大測量點數生成相應的輸入欄位
4. **智能填充**: 未使用的欄位自動顯示為灰色
5. **報告適配**: Excel報告自動調整欄位寬度和佈局

### 示例

如果一個型號有以下項目：
- 項目1: 5個測量點
- 項目2: 12個測量點  
- 項目3: 8個測量點

系統會自動生成12個測量點欄位，項目1只使用前5個，項目3只使用前8個。

## 📊 報告格式

生成的Excel報告包含：

1. **報告標題**: 出貨檢驗報告
2. **基本信息**: 日期、OIS編號、型號等
3. **測量數據**: 動態欄位數的測量值
4. **統計分析**: 平均值、標準差、CV%等
5. **合格判定**: 自動標示超出規格的數值
6. **簽名區域**: 檢驗員和主管簽名欄

## 🎨 UI特色

- **Bootstrap 5**: 現代化響應式設計
- **Font Awesome**: 豐富的圖示系統
- **即時驗證**: 輸入時即時顯示合格/不合格狀態
- **顏色標示**: 
  - 綠色: 合格數值
  - 紅色: 超出上限
  - 黃色: 低於下限
- **Toast通知**: 友善的操作反饋

## 🔧 自定義配置

### 修改數據庫路徑
在`app.py`中修改：
```python
DATABASE_PATH = '你的數據庫路徑'
```

### 調整報告樣式
在`report_generator.py`中的`setup_styles()`方法中修改顏色和字體。

### 新增測量項目
在Excel的`standards`工作表中添加新行，系統會自動識別。

## 🐛 故障排除

### 常見問題

1. **Excel文件讀取失敗**
   - 檢查文件路徑是否正確
   - 確認文件未被其他程式佔用
   - 驗證工作表名稱是否正確

2. **報告生成失敗**
   - 檢查測量數據是否完整
   - 確認標準配置是否正確
   - 查看控制台錯誤訊息

3. **頁面顯示異常**
   - 清除瀏覽器緩存
   - 檢查網路連接
   - 確認Flask應用程式正在運行

### 日誌查看

Flask會在控制台輸出詳細的錯誤信息，有助於診斷問題。

## 📝 開發說明

### 添加新功能

1. **新增API接口**: 在`app.py`中添加路由
2. **擴展數據模型**: 修改`data_models.py`
3. **自定義報告**: 修改`report_generator.py`
4. **UI改進**: 編輯模板文件

### 測試

```bash
# 測試報告生成器
python report_generator.py

# 測試數據模型
python data_models.py
```

## 📞 支援

如有問題或建議，請聯繫開發團隊。

---

**版本**: 1.0.0  
**更新日期**: 2024-12-20  
**開發者**: OIR P12 Team
