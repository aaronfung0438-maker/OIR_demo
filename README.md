# OIR_demo - 出貨檢驗報告系統

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-Private-red.svg)]()

## 📋 項目簡介

OIR (Outgoing Inspection Report) P12 是一個基於 Flask 的檢驗報告系統，專為製造業出貨檢驗流程設計。系統支援多語言介面，能夠自動生成 Excel 檢驗報告，並提供完整的數據管理功能。

## ✨ 主要功能

- 🔍 **檢驗數據輸入** - 直觀的網頁介面進行檢驗數據錄入
- 📊 **自動報告生成** - 基於模板自動生成 Excel 檢驗報告
- 🗄️ **數據庫整合** - 支援 SQL Server 2022 數據庫
- 🌐 **多語言支援** - 支援繁體中文、簡體中文、英文
- 📱 **響應式設計** - 支援平板和 PC 端操作
- 🔒 **安全配置** - 敏感資訊已安全化處理

## 🚀 快速開始

### 系統需求

- Python 3.8+
- SQL Server 2022
- 現代瀏覽器 (Chrome, Firefox, Edge)

### 安裝步驟

1. **克隆倉庫**
   ```bash
   git clone https://github.com/aaronfung0438-maker/OIR_demo.git
   cd OIR_demo
   ```

2. **安裝依賴**
   ```bash
   cd program/flask_app
   pip install -r requirements.txt
   ```

3. **配置數據庫**
   
   編輯 `program/flask_app/database_config.py`：
   ```python
   SERVER = 'your_server_name'      # 您的 SQL Server 名稱
   DATABASE = 'your_database_name'  # 您的數據庫名稱
   USERNAME = 'your_username'       # 您的數據庫使用者名稱
   PASSWORD = 'your_password'       # 您的數據庫密碼
   ```

4. **設置 Flask 密鑰**
   
   編輯 `program/flask_app/app_sql.py`：
   ```python
   app.secret_key = 'your-super-secret-key-here'
   ```

5. **啟動應用**
   ```bash
   python run.py
   ```

6. **訪問系統**
   
   開啟瀏覽器訪問：`http://localhost:8080`

## 📁 項目結構

```
OIR_demo/
├── program/flask_app/          # Flask 應用程式主目錄
│   ├── templates/              # HTML 模板
│   ├── app_sql.py             # 主應用程式
│   ├── database_config.py     # 數據庫配置
│   ├── sql_data_models.py     # 數據模型
│   ├── translations.py        # 多語言支援
│   └── requirements.txt       # Python 依賴
├── template/                   # Excel 報告模板
├── markdown/                   # 項目文檔
├── database/                   # 數據庫文件 (本地開發用)
├── SETUP_INSTRUCTIONS.md      # 詳細安裝說明
└── config.example             # 配置文件範例
```

## 🔧 配置說明

### 數據庫配置

系統支援 SQL Server 2022，需要配置以下連接參數：

- **伺服器名稱**: 您的 SQL Server 實例
- **數據庫名稱**: OIR 系統數據庫
- **認證方式**: SQL Server 認證
- **連接加密**: 已啟用

### 環境變數 (推薦)

為了提高安全性，建議使用環境變數：

```bash
# 複製配置範例
cp config.example config.ini

# 編輯配置文件
# 填入您的實際數據庫資訊
```

## 📊 功能模組

### 1. 數據輸入模組
- 支援動態測量點數配置
- 即時數據驗證
- 多語言表單介面

### 2. 報告生成模組
- 基於 Excel 模板生成報告
- 自動計算統計數據
- Accept/Reject 判定邏輯

### 3. 數據管理模組
- 工作訂單管理
- 檢驗標準管理
- 測量記錄追蹤

## 🌐 多語言支援

系統支援以下語言：
- 🇹🇼 繁體中文 (預設)
- 🇨🇳 簡體中文
- 🇺🇸 English

切換語言：在 URL 中添加 `?lang=zh-CN` 或 `?lang=en`

## 🔒 安全特性

- ✅ 敏感資訊已從代碼中移除
- ✅ 配置文件範例化
- ✅ .gitignore 防止意外提交
- ✅ 輸入數據驗證
- ✅ SQL 注入防護

## 📝 API 端點

主要 API 端點：

- `GET /` - 主頁面
- `GET /api/work_orders` - 獲取工作訂單
- `GET /api/ois/<ois_number>` - 獲取 OIS 資訊
- `POST /api/submit_measurements` - 提交測量數據
- `POST /api/generate_report` - 生成檢驗報告
- `GET /api/health` - 系統健康檢查

## 🛠️ 開發說明

### 本地開發

```bash
# 開發模式啟動
export FLASK_ENV=development
python run.py
```

### 測試

```bash
# 運行測試腳本
python test_paths.py
```

## 📋 待辦事項

- [ ] 添加用戶認證系統
- [ ] 實現數據備份功能
- [ ] 添加更多報告模板
- [ ] 優化移動端體驗
- [ ] 添加單元測試

## 🤝 貢獻指南

1. Fork 此倉庫
2. 創建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟 Pull Request

## 📄 許可證

此項目為私人項目，僅供內部使用。

## 📞 聯繫方式

如有問題或建議，請通過以下方式聯繫：

- GitHub Issues: [提交問題](https://github.com/aaronfung0438-maker/OIR_demo/issues)
- 項目維護者: aaronfung0438-maker

## 🙏 致謝

感謝所有為此項目做出貢獻的開發者和測試人員。

---

**注意**: 請在生產環境中使用前，確保已正確配置所有安全設置和數據庫連接。
