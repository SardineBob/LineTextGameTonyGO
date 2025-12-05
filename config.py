"""
TonyGO! 遊戲設定檔
"""
import os
from dotenv import load_dotenv

# 載入環境變數
load_dotenv()


class Config:
    """遊戲設定類別"""

    # LINE Bot 設定
    LINE_CHANNEL_ACCESS_TOKEN = os.getenv('LINE_CHANNEL_ACCESS_TOKEN', '')
    LINE_CHANNEL_SECRET = os.getenv('LINE_CHANNEL_SECRET', '')

    # Flask 設定
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'

    # 資料庫設定
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'database/tonygo.db')

    # 遊戲設定
    AP_RECOVERY_RATE = int(os.getenv('AP_RECOVERY_RATE', 1))  # 每分鐘恢復 AP
    MAX_LEVEL = int(os.getenv('MAX_LEVEL', 100))

    # 初始角色屬性
    INITIAL_HP = 200
    INITIAL_MP = 50
    INITIAL_AP = 200
    INITIAL_STR = 10
    INITIAL_AGI = 5
    INITIAL_VIT = 10
    INITIAL_INT = 3
    INITIAL_DEX = 10
    INITIAL_LUK = 0
    INITIAL_GOLD = 20000
    INITIAL_LEVEL = 1
    INITIAL_EXP = 0

    # 資料檔路徑
    DATA_DIR = 'data'
    FORMULA_FILE = os.path.join(DATA_DIR, 'formula.json')
    JOB_FILE = os.path.join(DATA_DIR, 'job.json')
    JOB_MISSION_FILE = os.path.join(DATA_DIR, 'job-mission.json')
    SKILL_FILE = os.path.join(DATA_DIR, 'skill.json')
    ITEM_FILE = os.path.join(DATA_DIR, 'item.json')
    MONSTER_FILE = os.path.join(DATA_DIR, 'monster.json')
    WORK_FILE = os.path.join(DATA_DIR, 'work.json')
    WORK_MISSION_FILE = os.path.join(DATA_DIR, 'work-mission.json')
    EXPLORE_FILE = os.path.join(DATA_DIR, 'explore.json')
    EXPLORE_MISSION_FILE = os.path.join(DATA_DIR, 'explore-mission.json')
    TRAIN_FILE = os.path.join(DATA_DIR, 'train.json')
    MAIN_MISSION_FILE = os.path.join(DATA_DIR, 'main-mission.json')
    VILLAGE_FILE = os.path.join(DATA_DIR, 'village.json')
    STORE_FILE = os.path.join(DATA_DIR, 'store.json')
