# 多語言功能說明 / Multilingual Feature Guide

## 🌐 支援的語言 / Supported Languages

本系統現在支援三種語言:
- 🇹🇼 **繁體中文** (Traditional Chinese) - 預設語言
- 🇨🇳 **簡體中文** (Simplified Chinese)
- 🇬🇧 **英文** (English)

---

## ✨ 功能特點 / Features

### ✅ 已實現的功能
1. **網頁界面多語言** - 所有按鈕、標籤、表格標題都支援三種語言
2. **JavaScript 提示訊息** - 成功/錯誤/警告訊息都會根據選擇的語言顯示
3. **動態語言切換** - 無需重新載入頁面,即時切換語言
4. **保持預設語言** - 每次打開網站都回到繁體中文(可配置)

### 📊 保持不變的部分
1. **Excel 報告** - 保持英文格式(標準商業格式)
2. **後端日誌** - 保持繁體中文(內部使用)
3. **資料庫數據** - 不受語言切換影響

---

## 🎯 使用方法 / How to Use

### 切換語言 / Switch Language

1. 打開網站 `http://127.0.0.1:8080`
2. 點擊右上角的 **🌐 語言選擇器**
3. 選擇你想要的語言:
   - 繁體中文
   - 简体中文
   - English

### 效果 / Effects

切換語言後,以下內容會立即改變:
- ✅ 導航欄文字
- ✅ 頁面標題
- ✅ 所有標籤和按鈕
- ✅ 下拉選單選項
- ✅ 提示訊息(Toast)
- ✅ 錯誤訊息
- ✅ 測量表格表頭

---

## 🔧 技術細節 / Technical Details

### 文件結構 / File Structure

```
flask_app/
├── translations.py          # 翻譯字典主檔案
├── app_sql.py              # 後端 API (包含翻譯 API)
└── templates/
    ├── base.html           # 基礎模板(語言切換邏輯)
    └── data_input.html     # 數據輸入頁面(多語言支援)
```

### 翻譯系統 / Translation System

#### 1. 翻譯字典 (`translations.py`)
所有翻譯都儲存在 `TRANSLATIONS` 字典中:
```python
TRANSLATIONS = {
    'zh-TW': {...},  # 繁體中文
    'zh-CN': {...},  # 簡體中文
    'en': {...}      # 英文
}
```

#### 2. 後端 API (`app_sql.py`)
提供翻譯 API 端點:
```
GET /api/translations/<lang>
```

#### 3. 前端 JavaScript
- 全局變數 `translations` 儲存當前語言的翻譯
- 函數 `switchLanguage(lang, langName)` 切換語言
- 函數 `updatePageText()` 更新頁面文字
- 函數 `formatTranslation(key, params)` 格式化翻譯(支援參數替換)

---

## 📝 添加新翻譯 / Adding New Translations

如果需要添加新的翻譯文字:

### 步驟 1: 更新 `translations.py`

在 `TRANSLATIONS` 字典中添加新的鍵值:

```python
TRANSLATIONS = {
    'zh-TW': {
        'new_key': '新文字',
        # ... 其他翻譯
    },
    'zh-CN': {
        'new_key': '新文字',
        # ... 其他翻譯
    },
    'en': {
        'new_key': 'New Text',
        # ... 其他翻譯
    }
}
```

### 步驟 2: 在 HTML 中使用

```html
<span id="myNewText">{{ translations.new_key|default('預設文字') }}</span>
```

### 步驟 3: 在 JavaScript 中更新

在 `updateDataInputPageText()` 函數中添加:

```javascript
document.getElementById('myNewText').textContent = translations.new_key;
```

---

## 🚀 啟動系統 / Start the System

```powershell
cd "D:\Documents and Settings\Aaron sc Fung\Desktop\P12_demo\program\flask_app"
python run.py
```

然後打開瀏覽器訪問: `http://127.0.0.1:8080`

---

## ⚙️ 配置選項 / Configuration Options

### 修改預設語言 / Change Default Language

在 `app_sql.py` 中修改:

```python
@app.route('/')
def index():
    lang = request.args.get('lang', 'zh-TW')  # 改成 'en' 或 'zh-CN'
    # ...
```

在 `base.html` 中修改:

```javascript
let currentLang = 'zh-TW';  // 改成 'en' 或 'zh-CN'
```

---

## 💡 注意事項 / Notes

1. **Excel 報告語言**: 報告保持英文格式,因為這是國際標準
2. **後端日誌**: 日誌保持繁體中文,方便內部人員查看
3. **語言記憶**: 目前不會記住用戶選擇的語言,每次打開都回到預設語言
4. **瀏覽器兼容性**: 支援所有現代瀏覽器(Chrome, Firefox, Edge, Safari)

---

## 🐛 常見問題 / FAQ

### Q: 切換語言後部分文字沒有改變?
A: 確保在 `updateDataInputPageText()` 中添加了對應的更新代碼。

### Q: 如何添加第四種語言?
A: 在 `translations.py` 中添加新語言的翻譯字典,並在 `base.html` 的語言選擇器中添加新選項。

### Q: 為什麼 Excel 報告不會改變語言?
A: 這是設計決定,報告使用英文標準格式以保持專業性和國際通用性。

---

## 📞 支援 / Support

如有問題,請檢查:
1. 瀏覽器控制台(F12)是否有錯誤訊息
2. PowerShell 終端是否有錯誤日誌
3. `translations.py` 中是否有對應的翻譯鍵值

---

**最後更新**: 2025-10-02
**版本**: 1.0.0





