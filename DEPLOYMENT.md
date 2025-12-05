# TonyGO! LINE Bot 部署指南

## 📋 部署前準備

### 1. LINE Developers 設定

#### 步驟一：建立 LINE Bot
1. 前往 [LINE Developers Console](https://developers.line.biz/console/)
2. 建立新的 Provider（如果還沒有）
3. 建立新的 Messaging API Channel
4. 填寫基本資訊：
   - Channel name: TonyGO!
   - Channel description: 文字 RPG 遊戲
   - Category: 遊戲

#### 步驟二：取得 API 金鑰
1. 進入剛建立的 Channel
2. 在「Basic settings」頁籤找到：
   - **Channel Secret**（記下來）
3. 在「Messaging API」頁籤：
   - 點擊「Issue」產生 **Channel Access Token**（長期）
   - 記下這個 Token

#### 步驟三：設定 Webhook
1. 在「Messaging API」頁籤
2. 設定 Webhook URL：`https://your-domain.com/callback`
   - 本機測試可用 ngrok（見下方說明）
3. 啟用「Use webhook」
4. 關閉「Auto-reply messages」
5. 關閉「Greeting messages」

---

## 🚀 部署方式

### 方案一：本機測試（使用 ngrok）

#### 1. 安裝 ngrok
```bash
# 前往 https://ngrok.com/ 下載並安裝
# 或使用 Chocolatey (Windows)
choco install ngrok
```

#### 2. 設定環境變數
複製 `.env.example` 為 `.env`：
```bash
copy .env.example .env
```

編輯 `.env`，填入 LINE Bot 金鑰：
```env
LINE_CHANNEL_ACCESS_TOKEN=你的_channel_access_token
LINE_CHANNEL_SECRET=你的_channel_secret

FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your_secret_key_here

DATABASE_PATH=database/tonygo.db
AP_RECOVERY_RATE=1
MAX_LEVEL=100
```

#### 3. 啟動應用程式
```bash
# 啟動 Flask
python app.py
```

#### 4. 啟動 ngrok
開新的終端機：
```bash
ngrok http 5000
```

複製 ngrok 提供的 HTTPS 網址（例如：`https://abc123.ngrok.io`）

#### 5. 設定 LINE Webhook
回到 LINE Developers Console，設定 Webhook URL：
```
https://abc123.ngrok.io/callback
```

點擊「Verify」測試連線

#### 6. 加入 Bot 到群組
1. 掃描 QR Code 加 Bot 為好友
2. 將 Bot 加入測試群組
3. 在群組中輸入 `/開始` 測試

---

### 方案二：Heroku 部署（推薦正式環境）

#### 1. 安裝 Heroku CLI
```bash
# 前往 https://devcenter.heroku.com/articles/heroku-cli 下載安裝
```

#### 2. 建立 Procfile
已建立在專案根目錄：
```
web: gunicorn app:app
```

#### 3. 更新 requirements.txt
確認包含：
```
Flask==3.0.0
line-bot-sdk==3.8.0
python-dotenv==1.0.0
transitions==0.9.0
APScheduler==3.10.4
gunicorn==21.2.0
```

#### 4. 登入 Heroku
```bash
heroku login
```

#### 5. 建立 Heroku 應用程式
```bash
heroku create tonygo-linebot
```

#### 6. 設定環境變數
```bash
heroku config:set LINE_CHANNEL_ACCESS_TOKEN=你的token
heroku config:set LINE_CHANNEL_SECRET=你的secret
heroku config:set SECRET_KEY=隨機字串
```

#### 7. 部署
```bash
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

#### 8. 設定 LINE Webhook
```
https://tonygo-linebot.herokuapp.com/callback
```

#### 9. 檢查 Log
```bash
heroku logs --tail
```

---

### 方案三：Railway 部署（簡單快速）

#### 1. 前往 [Railway.app](https://railway.app/)
- 使用 GitHub 登入

#### 2. 建立新專案
- 選擇「Deploy from GitHub repo」
- 授權並選擇此專案

#### 3. 設定環境變數
在 Railway Dashboard 設定：
- `LINE_CHANNEL_ACCESS_TOKEN`
- `LINE_CHANNEL_SECRET`
- `SECRET_KEY`

#### 4. 部署
- Railway 會自動偵測 Python 專案並部署
- 取得部署網址（例如：`https://tonygo.up.railway.app`）

#### 5. 設定 LINE Webhook
```
https://tonygo.up.railway.app/callback
```

---

## 🔧 必要檔案

### Procfile（Heroku 必須）
```
web: gunicorn app:app
```

### runtime.txt（可選，指定 Python 版本）
```
python-3.11.0
```

### .gitignore
確保不要上傳：
- `.env`
- `*.db`
- `__pycache__/`
- `database/*.db`

---

## ✅ 部署檢查清單

### 部署前
- [ ] LINE Bot Channel 已建立
- [ ] 取得 Channel Access Token 和 Secret
- [ ] `.env` 檔案已設定（本機）或環境變數已設定（雲端）
- [ ] 資料庫已初始化：`python database/init_db.py`

### 部署後
- [ ] 訪問首頁確認運作：`https://your-domain.com/`
- [ ] LINE Webhook 驗證成功
- [ ] 加入 Bot 到測試群組
- [ ] 測試 `/開始` 指令
- [ ] 測試創角流程
- [ ] 測試基本遊戲功能

---

## 🎮 測試指令

加入 Bot 到群組後，依序測試：

```
/開始              # 創建角色
你的名字            # 輸入角色名
1                 # 選擇特質
/狀態              # 查看狀態
/幫助              # 查看所有指令
/工作              # 查看可用工作
/工作 便利商店打工   # 執行工作
/商店              # 查看商店
/購買 治療藥水      # 購買道具
/背包              # 查看背包
/戰鬥              # 遭遇怪物
/攻擊              # 戰鬥中攻擊
```

---

## ⚠️ 常見問題

### Q1: Webhook 驗證失敗
**解決方法：**
- 確認 Flask 應用程式正在運行
- 確認 ngrok/部署網址可以訪問
- 檢查 `.env` 中的 Secret 是否正確

### Q2: Bot 沒有回應
**解決方法：**
- 確認 Bot 在群組中（不支援私訊）
- 檢查 Heroku/Railway logs
- 確認指令格式正確（必須以 `/` 開頭）

### Q3: 資料庫錯誤
**解決方法：**
- 本機：執行 `python database/init_db.py`
- Heroku：資料庫會在第一次啟動時自動初始化
- 檢查 `DATABASE_PATH` 環境變數

### Q4: 多群組資料混亂
**解決方法：**
- 每個群組的玩家資料是獨立的
- 確認使用正確的 `group_id`
- 如需重置，刪除資料庫重新初始化

---

## 📊 監控與維護

### 查看 Log（Heroku）
```bash
heroku logs --tail -a tonygo-linebot
```

### 重啟應用程式
```bash
heroku restart -a tonygo-linebot
```

### 備份資料庫
```bash
# 本機
python -c "from game.village_mission import BackupSystem; BackupSystem.create_backup('database/tonygo.db')"
```

### 下載 Heroku 資料庫
```bash
heroku run bash -a tonygo-linebot
# 在 Heroku bash 中
python database/init_db.py
exit
```

---

## 🎯 上線建議

1. **先用 ngrok 本機測試**，確認所有功能正常
2. **部署到 Heroku/Railway** 進行小規模測試
3. **邀請 5-10 人測試**，收集回饋
4. **調整數值平衡**（怪物難度、獎勵等）
5. **正式開放**給更多玩家

---

## 🔐 安全性建議

1. **絕對不要**將 `.env` 或包含 Token 的檔案上傳到 GitHub
2. 定期更換 `SECRET_KEY`
3. 如果 Token 洩漏，立即到 LINE Developers 重新產生
4. 考慮使用環境變數管理工具（如 Heroku Config Vars）

---

## 📞 支援

如遇到問題：
1. 檢查 [開發進度表.md](開發進度表.md)
2. 查看 [專案總結.md](專案總結.md)
3. 查看 Console 或 Heroku logs
4. 回報問題時請附上 log 訊息

祝您部署順利！🎉
