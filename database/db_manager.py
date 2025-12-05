"""
資料庫管理類別
提供資料庫操作的封裝
"""
import sqlite3
import json
from datetime import datetime
from typing import Optional, Dict, List, Any
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'tonygo.db')


class DatabaseManager:
    """資料庫管理器"""

    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path

    def get_connection(self):
        """取得資料庫連接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # 使用字典式存取
        return conn

    # ==================== 群組相關 ====================

    def create_group(self, group_id: str, group_name: str = "") -> bool:
        """建立群組"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO groups (group_id, group_name) VALUES (?, ?)",
                (group_id, group_name)
            )
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            # 群組已存在
            return False
        finally:
            conn.close()

    def get_group(self, group_id: str) -> Optional[Dict]:
        """取得群組資訊"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM groups WHERE group_id = ?", (group_id,))
        row = cursor.fetchone()
        conn.close()

        return dict(row) if row else None

    # ==================== 玩家相關 ====================

    def create_player(self, player_id: str, group_id: str, name: str, trait: str) -> bool:
        """建立玩家角色"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO players (player_id, group_id, name, trait)
                VALUES (?, ?, ?, ?)
            """, (player_id, group_id, name, trait))

            # 同時建立統計資料
            cursor.execute("""
                INSERT INTO player_stats (player_id, group_id)
                VALUES (?, ?)
            """, (player_id, group_id))

            # 新手村設為已發現
            cursor.execute("""
                INSERT INTO player_villages (player_id, group_id, village_id)
                VALUES (?, ?, 'V001')
            """, (player_id, group_id))

            # 給予初始道具（治療藥水 x5）
            cursor.execute("""
                INSERT INTO player_items (player_id, group_id, item_id, quantity)
                VALUES (?, ?, 'IT_CONSUME_001', 5)
            """, (player_id, group_id))

            conn.commit()
            return True
        except sqlite3.IntegrityError:
            # 玩家已存在
            return False
        finally:
            conn.close()

    def get_player(self, player_id: str, group_id: str) -> Optional[Dict]:
        """取得玩家資料"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM players
            WHERE player_id = ? AND group_id = ?
        """, (player_id, group_id))

        row = cursor.fetchone()
        conn.close()

        return dict(row) if row else None

    def update_player(self, player_id: str, group_id: str, **kwargs) -> bool:
        """更新玩家資料"""
        if not kwargs:
            return False

        # 自動更新 updated_at
        kwargs['updated_at'] = datetime.now()

        conn = self.get_connection()
        cursor = conn.cursor()

        set_clause = ", ".join([f"{k} = ?" for k in kwargs.keys()])
        values = list(kwargs.values()) + [player_id, group_id]

        cursor.execute(f"""
            UPDATE players
            SET {set_clause}
            WHERE player_id = ? AND group_id = ?
        """, values)

        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()

        return affected_rows > 0

    def delete_player(self, player_id: str, group_id: str) -> bool:
        """刪除玩家角色"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # 刪除玩家相關的所有資料
        cursor.execute("DELETE FROM player_items WHERE player_id = ? AND group_id = ?", (player_id, group_id))
        cursor.execute("DELETE FROM player_villages WHERE player_id = ? AND group_id = ?", (player_id, group_id))
        cursor.execute("DELETE FROM player_missions WHERE player_id = ? AND group_id = ?", (player_id, group_id))
        cursor.execute("DELETE FROM player_skills WHERE player_id = ? AND group_id = ?", (player_id, group_id))
        cursor.execute("DELETE FROM player_stats WHERE player_id = ? AND group_id = ?", (player_id, group_id))
        cursor.execute("DELETE FROM players WHERE player_id = ? AND group_id = ?", (player_id, group_id))

        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()

        return affected_rows > 0

    # ==================== 道具相關 ====================

    def get_player_items(self, player_id: str, group_id: str) -> List[Dict]:
        """取得玩家所有道具"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM player_items
            WHERE player_id = ? AND group_id = ?
        """, (player_id, group_id))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def add_item(self, player_id: str, group_id: str, item_id: str, quantity: int = 1) -> bool:
        """增加道具"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # 檢查是否已有此道具
        cursor.execute("""
            SELECT quantity FROM player_items
            WHERE player_id = ? AND group_id = ? AND item_id = ?
        """, (player_id, group_id, item_id))

        row = cursor.fetchone()

        if row:
            # 已有此道具，增加數量
            new_quantity = row['quantity'] + quantity
            cursor.execute("""
                UPDATE player_items
                SET quantity = ?
                WHERE player_id = ? AND group_id = ? AND item_id = ?
            """, (new_quantity, player_id, group_id, item_id))
        else:
            # 新增道具
            cursor.execute("""
                INSERT INTO player_items (player_id, group_id, item_id, quantity)
                VALUES (?, ?, ?, ?)
            """, (player_id, group_id, item_id, quantity))

        conn.commit()
        conn.close()
        return True

    def remove_item(self, player_id: str, group_id: str, item_id: str, quantity: int = 1) -> bool:
        """移除道具"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT quantity FROM player_items
            WHERE player_id = ? AND group_id = ? AND item_id = ?
        """, (player_id, group_id, item_id))

        row = cursor.fetchone()

        if not row or row['quantity'] < quantity:
            conn.close()
            return False

        new_quantity = row['quantity'] - quantity

        if new_quantity > 0:
            cursor.execute("""
                UPDATE player_items
                SET quantity = ?
                WHERE player_id = ? AND group_id = ? AND item_id = ?
            """, (new_quantity, player_id, group_id, item_id))
        else:
            cursor.execute("""
                DELETE FROM player_items
                WHERE player_id = ? AND group_id = ? AND item_id = ?
            """, (player_id, group_id, item_id))

        conn.commit()
        conn.close()
        return True

    # ==================== 村莊相關 ====================

    def get_discovered_villages(self, player_id: str, group_id: str) -> List[str]:
        """取得玩家已發現的村莊"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT village_id FROM player_villages
            WHERE player_id = ? AND group_id = ?
        """, (player_id, group_id))

        rows = cursor.fetchall()
        conn.close()

        return [row['village_id'] for row in rows]

    def discover_village(self, player_id: str, group_id: str, village_id: str) -> bool:
        """發現新村莊"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO player_villages (player_id, group_id, village_id)
                VALUES (?, ?, ?)
            """, (player_id, group_id, village_id))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            # 已發現過
            return False
        finally:
            conn.close()

    # ==================== 技能相關 ====================

    def unlock_skill(self, player_id: str, group_id: str, skill_id: str) -> bool:
        """解鎖技能"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO player_skills (player_id, group_id, skill_id)
                VALUES (?, ?, ?)
            """, (player_id, group_id, skill_id))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            # 已解鎖
            return False
        finally:
            conn.close()

    def get_player_skills(self, player_id: str, group_id: str) -> List[str]:
        """取得玩家已解鎖的技能"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT skill_id FROM player_skills
            WHERE player_id = ? AND group_id = ?
        """, (player_id, group_id))

        rows = cursor.fetchall()
        conn.close()

        return [row['skill_id'] for row in rows]
