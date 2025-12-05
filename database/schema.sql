-- TonyGO! 遊戲資料庫架構

-- 群組資料表
CREATE TABLE IF NOT EXISTS groups (
    group_id TEXT PRIMARY KEY,
    group_name TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 玩家資料表
CREATE TABLE IF NOT EXISTS players (
    player_id TEXT,
    group_id TEXT,
    name TEXT NOT NULL,
    trait TEXT NOT NULL,
    job_id TEXT DEFAULT 'J001',
    level INTEGER DEFAULT 1,
    exp INTEGER DEFAULT 0,

    -- 基礎屬性
    HP INTEGER DEFAULT 200,
    max_HP INTEGER DEFAULT 200,
    MP INTEGER DEFAULT 50,
    max_MP INTEGER DEFAULT 50,
    AP INTEGER DEFAULT 200,
    max_AP INTEGER DEFAULT 200,

    STR INTEGER DEFAULT 10,
    AGI INTEGER DEFAULT 5,
    VIT INTEGER DEFAULT 10,
    INT INTEGER DEFAULT 3,
    DEX INTEGER DEFAULT 10,
    LUK INTEGER DEFAULT 0,

    -- 衍生屬性（計算得出，但儲存以提高效能）
    ATK REAL DEFAULT 0,
    DEF REAL DEFAULT 0,
    MATK REAL DEFAULT 0,
    MDEF REAL DEFAULT 0,
    FLEE REAL DEFAULT 0,
    CRIT REAL DEFAULT 0,
    ASPD REAL DEFAULT 0,

    -- 金幣
    gold INTEGER DEFAULT 20000,

    -- 當前位置
    current_village_id TEXT DEFAULT 'V001',

    -- 死亡次數
    death_count INTEGER DEFAULT 0,

    -- 狀態
    state TEXT DEFAULT 'idle',  -- idle, in_battle, in_work, in_explore, creating_character
    state_data TEXT,  -- JSON 格式儲存狀態相關資料

    -- 最後 AP 恢復時間
    last_ap_recovery TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- 簽到
    last_checkin_date DATE,

    -- 時間戳記
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (player_id, group_id),
    FOREIGN KEY (group_id) REFERENCES groups(group_id)
);

-- 玩家道具表
CREATE TABLE IF NOT EXISTS player_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_id TEXT NOT NULL,
    group_id TEXT NOT NULL,
    item_id TEXT NOT NULL,
    quantity INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (player_id, group_id) REFERENCES players(player_id, group_id),
    UNIQUE(player_id, group_id, item_id)
);

-- 玩家已發現村莊表
CREATE TABLE IF NOT EXISTS player_villages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_id TEXT NOT NULL,
    group_id TEXT NOT NULL,
    village_id TEXT NOT NULL,
    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (player_id, group_id) REFERENCES players(player_id, group_id),
    UNIQUE(player_id, group_id, village_id)
);

-- 玩家任務表
CREATE TABLE IF NOT EXISTS player_missions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_id TEXT NOT NULL,
    group_id TEXT NOT NULL,
    mission_id TEXT NOT NULL,
    mission_type TEXT NOT NULL,  -- main, explore, work, job
    status TEXT DEFAULT 'active',  -- active, completed
    progress TEXT,  -- JSON 格式儲存進度
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,

    FOREIGN KEY (player_id, group_id) REFERENCES players(player_id, group_id)
);

-- 玩家技能表
CREATE TABLE IF NOT EXISTS player_skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_id TEXT NOT NULL,
    group_id TEXT NOT NULL,
    skill_id TEXT NOT NULL,
    unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_used TIMESTAMP,

    FOREIGN KEY (player_id, group_id) REFERENCES players(player_id, group_id),
    UNIQUE(player_id, group_id, skill_id)
);

-- 戰鬥狀態表（臨時資料，戰鬥結束後清除）
CREATE TABLE IF NOT EXISTS battle_state (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_id TEXT NOT NULL,
    attacker_id TEXT NOT NULL,
    defender_id TEXT,  -- 如果是 PvP，這裡是玩家ID；如果是 PvE，這裡是 NULL
    monster_id TEXT,  -- 如果是 PvE，這裡是怪物ID
    battle_type TEXT NOT NULL,  -- pve, pvp

    -- 戰鬥資料（JSON 格式）
    battle_data TEXT,  -- 包含怪物當前HP、技能冷卻、增益效果等

    turn INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (group_id) REFERENCES groups(group_id)
);

-- 玩家統計表
CREATE TABLE IF NOT EXISTS player_stats (
    player_id TEXT,
    group_id TEXT,

    -- 統計數據
    total_battles INTEGER DEFAULT 0,
    battles_won INTEGER DEFAULT 0,
    battles_lost INTEGER DEFAULT 0,
    monsters_defeated INTEGER DEFAULT 0,
    bosses_defeated INTEGER DEFAULT 0,
    pvp_wins INTEGER DEFAULT 0,
    pvp_losses INTEGER DEFAULT 0,

    total_work_count INTEGER DEFAULT 0,
    total_explore_count INTEGER DEFAULT 0,
    total_train_count INTEGER DEFAULT 0,

    total_gold_earned INTEGER DEFAULT 0,
    total_gold_spent INTEGER DEFAULT 0,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (player_id, group_id),
    FOREIGN KEY (player_id, group_id) REFERENCES players(player_id, group_id)
);

-- 建立索引以提高查詢效能
CREATE INDEX IF NOT EXISTS idx_players_group ON players(group_id);
CREATE INDEX IF NOT EXISTS idx_players_state ON players(state);
CREATE INDEX IF NOT EXISTS idx_player_items_player ON player_items(player_id, group_id);
CREATE INDEX IF NOT EXISTS idx_player_missions_player ON player_missions(player_id, group_id);
CREATE INDEX IF NOT EXISTS idx_player_missions_status ON player_missions(status);
CREATE INDEX IF NOT EXISTS idx_battle_state_group ON battle_state(group_id);
