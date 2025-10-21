# OIR_P12 系統架構設計

## 架構概述
- 架構類型：Three-Tier Architecture
- 技術棧選擇：Python Flask + HTML/CSS/JavaScript + MS Excel
- 部署模式：Local Deployment

## 系統組件

### 前端層 (Presentation Layer)
- 技術選擇：HTML5 + CSS3 + JavaScript, Bootstrap 響應式框架, Jinja2 模板引擎
- 主要功能：
    - 多語言用戶界面 (英文/繁體中文/簡體中文)
    - 檢驗報告數據輸入表單
    - 歷史報告查詢界面
    - 報告預覽和導出功能
- 用戶界面設計：
    - 響應式設計，支援平板和PC
    - 直觀的步驟式操作流程
    - 即時數據驗證和統計計算

### 後端層 (Application Layer)
- 技術選擇：Python Flask Web框架
- 主要功能：
  - 檢驗報告數據處理和驗證
  - Excel格式報告生成
  - 多語言文本管理
  - 會話管理和用戶狀態維護
- 業務邏輯處理：
  - OIS (Outgoing Inspection Standard) 數據驗證
  - 檢驗項目數據統計計算
  - 報告模板填充和格式化

### 數據層 (Data Layer)
- 數據庫選擇：MS Excel (原型階段) / SQL Server 2022 (生產環境)
- 數據存儲策略：
  - **work_orders表**：工單基本信息存儲
    - 主鍵：ois_number (OIS編號)
    - 包含：工單日期、型號、批號、出貨數量、位置、操作員、時間戳記
  - **standards表**：檢驗標準和規格定義
    - 主鍵：model_number + item_number + version_number (複合主鍵)
    - 包含：項目描述、上下限值、中位數、單位、A.QAL%、測量設備、測量次數
  - **records表**：實際檢驗測量數據
    - 主鍵：record_id (自增ID)
    - 外鍵：ois_number → work_orders.ois_number
    - 包含：型號、項目編號、版本號、測量索引、測量值
- 數據備份方案：
  - 定期自動備份Excel文件
  - 版本控制管理
  - 異地備份存儲

## 系統架構圖

### 三層架構設計

**前端層 (Presentation Layer)**
- HTML5 + CSS3 + JavaScript
- Bootstrap 響應式框架
- Jinja2 模板引擎
- 功能：用戶界面、數據輸入、即時驗證

**後端層 (Application Layer)**
- Python Flask Web框架
- Pandas 數據處理庫
- OpenPyXL Excel操作庫
- 功能：業務邏輯處理、數據驗證、報告生成

**數據層 (Data Layer)**
- Excel文件數據庫
  - work_orders表：工單信息
  - standards表：檢驗標準
  - records表：測量數據
- 功能：數據存儲、查詢、管理

### 數據流向
1. 前端層 ←→ 後端層：HTTP請求/響應
2. 後端層 ←→ 數據層：Excel文件讀寫
3. 前端層 ←→ 數據層：通過後端層間接訪問

## 組件關係圖

### 管理員操作流程
1. 管理員 → 直接編輯Excel文件 → work_orders表
2. 添加工單信息：日期、OIS編號、型號、批號、出貨數量、位置、操作員

### 操作員操作流程
1. 操作員 → 訪問Web界面 → 選擇日期和OIS編號
2. 系統 → 自動填入工單信息 → 顯示檢驗項目
3. 操作員 → 輸入測量數據 → 即時驗證
4. 系統 → 保存數據到records表 → 生成Excel報告
5. 操作員 → 下載Excel報告

### 系統內部流程
1. Web界面 ←→ Flask後端：處理用戶請求
2. Flask後端 ←→ Excel數據庫：讀寫數據
3. 報告生成 ←→ 模板引擎：選擇和填充報告模板

## 數據流圖

### 1. 管理員工單管理流程
**步驟：**
1. 管理員打開Excel文件
2. 在work_orders表中添加新行
3. 填入工單信息：日期、OIS編號、型號、批號、出貨數量、位置、操作員
4. 保存Excel文件

### 2. 操作員數據輸入流程
**步驟：**
1. 操作員訪問Web界面
2. 選擇日期
3. 從下拉選單選擇OIS編號
4. 系統自動填入model_number、lot_number等工單信息
5. 操作員輸入各項目的測量數據
6. 系統即時驗證數據（超出限制變紅色）
7. 點擊提交按鈕
8. 系統保存數據到records表

### 3. 報告生成流程
**步驟：**
1. 系統查詢work_orders表獲取工單信息
2. 系統查詢standards表獲取檢驗標準
3. 系統查詢records表獲取測量數據
4. 根據model_number + version_number選擇報告模板
5. 填充模板數據
6. 生成Excel格式報告
7. 顯示預覽頁面
8. 提供下載功能

## 詳細工作流程

### 管理員端 (Manager Side)
- **工單管理**：管理員直接更新Excel表格 (work_orders) 添加每日工單
- **不涉及Web應用程式**：管理員只操作Excel文件

### 操作員端 (Operator Side)

#### 步驟1：數據輸入頁面
- 操作員通過超連結在任何設備上輸入測量數據
- **單一滾動頁面設計**：
  - 首先選擇日期
  - 然後在下拉選單中選擇OIS編號
  - **選擇OIS編號後，系統自動填入model_number、lot_number和其他相關資訊**
  - 在同一頁面輸入測量點數據
  - **即時驗證**：例如超出限制時變紅色

#### 步驟2：提交和預覽
- 點擊提交按鈕
- 程式根據model_number + version_number選擇正確的報告模板
- 轉到預覽頁面（**預覽Excel格式，不是HTML格式**）

#### 步驟3：報告生成
- 返回Excel格式的報告

## 技術實現要點

### 前端技術
- **響應式設計**：支援平板和PC設備
- **即時驗證**：JavaScript實現數據驗證和統計計算
- **動態下拉選單**：AJAX實現OIS編號選擇和自動填入

### 後端技術
- **數據庫操作**：Pandas + OpenPyXL處理Excel文件
- **模板選擇**：根據model_number + version_number動態選擇報告模板
- **數據驗證**：對比standards表的上下限進行驗證

### 數據庫設計
- **work_orders表**：工單基本信息，主鍵為ois_number
- **standards表**：檢驗標準，複合主鍵為(model_number, item_number, version_number)
- **records表**：測量數據，主鍵為record_id，外鍵關聯work_orders表


---
*請在此文檔中填寫詳細的系統架構設計*

