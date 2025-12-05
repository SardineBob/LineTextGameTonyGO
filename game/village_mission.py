"""
村莊與任務系統
"""
from typing import Dict, List, Tuple, Optional
from datetime import datetime, date
from utils.data_loader import data_loader
from game.character import Character
from database.db_manager import DatabaseManager


class VillageSystem:
    """村莊系統"""

    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def get_discovered_villages(self, player_id: str, group_id: str) -> List[Dict]:
        """取得已發現的村莊列表"""
        village_ids = self.db.get_discovered_villages(player_id, group_id)
        villages = []

        for village_id in village_ids:
            village_data = data_loader.get_village_by_id(village_id)
            if village_data:
                villages.append(village_data)

        return villages

    def show_villages(self, player_id: str, group_id: str, current_village_id: str) -> str:
        """顯示村莊列表"""
        villages = self.get_discovered_villages(player_id, group_id)

        if not villages:
            return "尚未發現任何村莊"

        message = "【已發現的村莊】\n\n"

        for village in villages:
            is_current = " [當前位置]" if village['id'] == current_village_id else ""
            message += f"{village['name']}{is_current}\n"
            message += f"  {village['description']}\n\n"

        message += "使用 /前往 <村莊名稱> 來移動到該村莊"
        return message

    def travel_to_village(self, character: Character, player_id: str, group_id: str, village_name: str) -> Tuple[bool, str]:
        """
        前往村莊
        :return: (是否成功, 訊息)
        """
        # 找到村莊
        villages = self.get_discovered_villages(player_id, group_id)
        target_village = None

        for village in villages:
            if village['name'] == village_name:
                target_village = village
                break

        if not target_village:
            return (False, "尚未發現此村莊")

        if target_village['id'] == character.current_village_id:
            return (False, "你已經在此村莊了")

        # 移動
        character.current_village_id = target_village['id']

        message = f"你來到了【{village_name}】\n"
        message += f"{target_village['description']}\n\n"

        # 顯示特色
        features = target_village.get('features', [])
        if features:
            message += "村莊特色：\n"
            for feature in features:
                message += f"  - {feature}\n"

        return (True, message)

    def discover_village(self, player_id: str, group_id: str, village_id: str) -> Tuple[bool, str]:
        """
        發現新村莊
        :return: (是否新發現, 訊息)
        """
        village_data = data_loader.get_village_by_id(village_id)
        if not village_data:
            return (False, "村莊資料錯誤")

        # 嘗試發現
        newly_discovered = self.db.discover_village(player_id, group_id, village_id)

        if newly_discovered:
            message = f"🎉 發現新村莊：【{village_data['name']}】！\n"
            message += f"{village_data['description']}"
            return (True, message)
        else:
            return (False, "你已經發現過這個村莊了")


class CheckinSystem:
    """簽到系統"""

    @staticmethod
    def daily_checkin(character: Character, last_checkin_date: Optional[date]) -> Tuple[bool, str, Dict]:
        """
        每日簽到
        :return: (是否成功, 訊息, 獎勵)
        """
        today = date.today()

        # 檢查今天是否已簽到
        if last_checkin_date and last_checkin_date >= today:
            return (False, "今天已經簽到過了", {})

        # 簽到獎勵
        rewards = {
            'exp': 100,
            'gold': 500,
            'AP': 50
        }

        message = "【每日簽到】\n"
        message += f"獲得獎勵：\n"
        message += f"  經驗值：{rewards['exp']}\n"
        message += f"  金幣：{rewards['gold']}\n"
        message += f"  AP：{rewards['AP']}"

        return (True, message, rewards)


class BackupSystem:
    """備份系統"""

    @staticmethod
    def create_backup(db_path: str) -> Tuple[bool, str]:
        """
        建立資料庫備份
        :return: (是否成功, 備份檔案路徑或錯誤訊息)
        """
        import shutil
        import os

        try:
            # 產生備份檔名
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_dir = os.path.join(os.path.dirname(db_path), 'backups')
            os.makedirs(backup_dir, exist_ok=True)

            backup_path = os.path.join(backup_dir, f'tonygo_backup_{timestamp}.db')

            # 複製資料庫檔案
            shutil.copy2(db_path, backup_path)

            return (True, backup_path)

        except Exception as e:
            return (False, f"備份失敗：{str(e)}")

    @staticmethod
    def list_backups(db_path: str) -> List[Dict]:
        """列出所有備份檔案"""
        import os

        backup_dir = os.path.join(os.path.dirname(db_path), 'backups')

        if not os.path.exists(backup_dir):
            return []

        backups = []
        for filename in os.listdir(backup_dir):
            if filename.endswith('.db'):
                filepath = os.path.join(backup_dir, filename)
                stat = os.stat(filepath)

                backups.append({
                    'filename': filename,
                    'path': filepath,
                    'size': stat.st_size,
                    'created_time': datetime.fromtimestamp(stat.st_ctime)
                })

        # 按時間排序（最新的在前）
        backups.sort(key=lambda x: x['created_time'], reverse=True)

        return backups
