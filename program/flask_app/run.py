#!/usr/bin/env python3
"""
OIR P12 Flask應用程式啟動腳本
使用 SQL Server 2022 數據庫
"""

import os
import sys
import socket
from app_sql import app

def get_local_ip():
    """獲取本機區域網IP地址"""
    try:
        # 創建一個UDP socket（不會實際發送數據）
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "無法獲取"

if __name__ == '__main__':
    # 設置環境變數
    os.environ['FLASK_APP'] = 'app_sql.py'
    os.environ['FLASK_ENV'] = 'development'
    
    # 獲取本機IP
    local_ip = get_local_ip()
    port = 8080
    
    print("=" * 60)
    print("🚀 OIR P12 檢驗系統正在啟動... (SQL Server版本)")
    print("=" * 60)
    print(f"📍 應用程式路徑: {os.getcwd()}")
    print(f"🔧 調試模式: 已啟用")
    print("=" * 60)
    print("🌐 訪問地址:")
    print(f"   - 本機: http://127.0.0.1:{port}")
    print(f"   - 區域網: http://{local_ip}:{port}")
    print("=" * 60)
    print("💡 功能說明:")
    print(f"   - 數據輸入: http://127.0.0.1:{port}/")
    print(f"   - 報告預覽: http://127.0.0.1:{port}/preview")
    print(f"   - 健康檢查: http://127.0.0.1:{port}/api/health")
    print("=" * 60)
    print("⚠️  注意事項:")
    print("   - 使用 SQL Server 2022 數據庫")
    print("   - 支援動態測量點數（依據標準配置）")
    print("   - 自動生成 Excel 報告")
    print(f"   - 分享給同事: http://{local_ip}:{port}")
    print("=" * 60)
    
    try:
        # 啟動Flask應用程式
        app.run(
            host='0.0.0.0',  # 允許外部訪問
            port=8080,       # 端口 (改為 8080)
            debug=True,      # 調試模式_
            threaded=True    # 多線程支援
        )
    except KeyboardInterrupt:
        print("\n👋 應用程式已停止")
    except Exception as e:
        print(f"❌ 啟動失敗: {e}")
        sys.exit(1)
