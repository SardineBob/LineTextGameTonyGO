# TonyGO! LINE Bot 文字 RPG 遊戲

一款可在 LINE 群組中多人同樂的文字 RPG 遊戲。

## 功能特色

- 創建角色與選擇特質
- 多職業轉職系統
- 豐富的戰鬥系統（PvE & PvP）
- 工作、探索、訓練系統
- 道具與商店系統
- 多村莊探索
- 主線與支線任務

## 技術架構

- **後端**: Python 3 + Flask
- **LINE Bot**: LINE Messaging API SDK v3
- **資料庫**: SQLite
- **狀態管理**: transitions

## 安裝步驟

1. 建立虛擬環境
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

2. 安裝套件
```bash
pip install -r requirements.txt
```

3. 設定環境變數
```bash
cp .env.example .env
# 編輯 .env 填入 LINE Bot 金鑰
```

4. 初始化資料庫
```bash
python database/init_db.py
```

5. 啟動應用程式
```bash
python app.py
```

## Console 測試模式

可以使用 Console 模式進行遊戲測試：
```bash
python console/console_game.py
```

## 專案結構

```
LineTextGameTonyGo/
├── app.py                 # Flask 主程式
├── config.py              # 設定檔
├── data/                  # JSON 遊戲資料
├── database/              # 資料庫相關
├── game/                  # 遊戲邏輯
├── linebot/               # LINE Bot 整合
├── console/               # Console 測試模式
└── utils/                 # 工具函數
```

## 開發進度

請參考 [開發進度表.md](開發進度表.md)

## 授權

此專案僅供學習與個人使用。
