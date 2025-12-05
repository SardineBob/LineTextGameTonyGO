"""
LINE Bot 遊戲控制器
處理所有遊戲邏輯與指令
"""
from database.db_manager import DatabaseManager
from game.character import Character
from game.battle import Battle, Monster
from game.activities import WorkSystem, ExploreSystem, TrainSystem
from game.item_store import ItemSystem, StoreSystem
from game.job_skill import JobSystem, SkillSystem
from game.village_mission import VillageSystem, CheckinSystem
from utils.data_loader import data_loader
import random


class GameController:
    """遊戲控制器"""

    def __init__(self):
        self.db = DatabaseManager()
        self.work_system = WorkSystem()
        self.explore_system = ExploreSystem()
        self.train_system = TrainSystem()
        self.item_system = ItemSystem(self.db)
        self.store_system = StoreSystem(self.db)
        self.job_system = JobSystem(self.db)
        self.skill_system = SkillSystem(self.db)
        self.village_system = VillageSystem(self.db)
        self.checkin_system = CheckinSystem()

    def get_or_create_player(self, user_id: str, group_id: str) -> dict:
        """取得或檢查玩家"""
        player_data = self.db.get_player(user_id, group_id)
        return player_data

    def create_character(self, user_id: str, group_id: str, name: str, trait: str) -> tuple:
        """創建角色"""
        # 確保群組存在
        self.db.create_group(group_id, "")

        # 創建玩家
        success = self.db.create_player(user_id, group_id, name, trait)

        if success:
            player_data = self.db.get_player(user_id, group_id)
            character = Character(player_data)
            return (True, f"角色創建成功！\n\n{character.get_status_message()}")
        else:
            return (False, "角色已存在")

    def handle_status(self, user_id: str, group_id: str) -> str:
        """查看狀態"""
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return "請先使用 /開始 創建角色"

        character = Character(player_data)
        return character.get_status_message()

    def handle_backpack(self, user_id: str, group_id: str) -> str:
        """查看背包"""
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return "請先使用 /開始 創建角色"

        return self.item_system.get_backpack(user_id, group_id)

    def handle_view_works(self, user_id: str, group_id: str) -> str:
        """檢視可用工作列表"""
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return "請先使用 /開始 創建角色"

        character = Character(player_data)
        works = self.work_system.get_available_works(character.current_village_id)

        if not works:
            return "此村莊沒有可用的工作"

        message = "【可用工作】\n\n"
        for work in works:
            message += f"📋 {work['name']}\n"
            message += f"   {work['description']}\n"
            message += f"   消耗：5 AP\n\n"

        return message

    def handle_work(self, user_id: str, group_id: str, work_name: str = None) -> tuple:
        """
        執行工作 - 從可用工作中隨機選擇一個
        :return: (訊息, 是否觸發任務, 任務ID)
        """
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return ("請先使用 /開始 創建角色", False, None)

        character = Character(player_data)

        # 取得可用工作
        works = self.work_system.get_available_works(character.current_village_id)
        if not works:
            return ("此村莊沒有可用的工作", False, None)

        # 隨機選擇一個工作
        work_data = random.choice(works)

        # 執行工作
        success, message, result = self.work_system.execute_work(character, work_data['id'])

        if success:
            # 套用獎勵
            character.add_gold(result['gold'])
            character.add_exp(result['exp'])

            for stat, value in result.get('stat_bonus', {}).items():
                setattr(character, stat, getattr(character, stat) + value)

            character.update_derived_stats()
            self._save_character(user_id, group_id, character)

            # 檢查是否觸發任務
            mission_id = result.get('mission_triggered')
            if mission_id:
                # 取得任務資料
                mission_data = data_loader.get_work_mission_by_id(mission_id)
                if mission_data:
                    message += f"\n\n✨ 【特殊事件】{mission_data['name']}\n"
                    message += f"{mission_data['description']}"
                    return (message, True, mission_id)

            return (message, False, None)
        else:
            return (message, False, None)

    def handle_view_explores(self, user_id: str, group_id: str) -> str:
        """檢視可探索地點列表"""
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return "請先使用 /開始 創建角色"

        character = Character(player_data)
        explores = self.explore_system.get_available_explores(character.current_village_id)

        if not explores:
            return "此村莊沒有可探索的地點"

        message = "【可探索地點】\n\n"
        for explore in explores:
            message += f"🗺️ {explore['name']}\n"
            message += f"   {explore['description']}\n"
            message += f"   消耗：5 AP\n\n"

        return message

    def handle_explore(self, user_id: str, group_id: str, explore_name: str = None) -> tuple:
        """
        執行探索 - 從可用探索地點中隨機選擇一個
        :return: (訊息, 是否遭遇怪物, 怪物ID)
        """
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return ("請先使用 /開始 創建角色", False, None)

        character = Character(player_data)

        # 取得可探索地點
        explores = self.explore_system.get_available_explores(character.current_village_id)
        if not explores:
            return ("此村莊沒有可探索的地點", False, None)

        # 隨機選擇一個探索地點
        explore_data = random.choice(explores)

        # 執行探索
        success, message, result = self.explore_system.execute_explore(character, explore_data['id'])

        if not success:
            return (message, False, None)

        # 套用獎勵
        character.add_gold(result['gold'])
        character.add_exp(result['exp'])

        for stat, value in result.get('stat_bonus', {}).items():
            setattr(character, stat, getattr(character, stat) + value)

        character.update_derived_stats()
        self._save_character(user_id, group_id, character)

        # 檢查是否遭遇怪物
        monster_id = result.get('encounter_monster')
        return (message, monster_id is not None, monster_id)

    def handle_train(self, user_id: str, group_id: str, train_name: str = None) -> str:
        """執行訓練"""
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return "請先使用 /開始 創建角色"

        character = Character(player_data)

        if not train_name:
            # 顯示可用訓練
            trains = self.train_system.get_available_trains(character.current_village_id)
            if not trains:
                return "此村莊沒有可用的訓練"

            message = "【可用訓練】\n\n"
            for train in trains:
                message += f"{train['name']}\n{train['description']}\n消耗：10 AP\n\n"
            message += "使用 /訓練 <訓練名稱> 來訓練"
            return message

        # 找到訓練
        trains = self.train_system.get_available_trains(character.current_village_id)
        train_data = None
        for t in trains:
            if t['name'] == train_name:
                train_data = t
                break

        if not train_data:
            return f"找不到訓練：{train_name}"

        # 執行訓練
        success, message, result = self.train_system.execute_train(character, train_data['id'])

        if success:
            # 套用結果
            if 'HP_damage' in result:
                character.take_damage(result['HP_damage'])

            for stat, value in result.get('stat_bonus', {}).items():
                if stat in ['HP', 'MP']:
                    setattr(character, f'max_{stat}', getattr(character, f'max_{stat}') + value)
                else:
                    setattr(character, stat, getattr(character, stat) + value)

            character.update_derived_stats()
            self._save_character(user_id, group_id, character)

        return message

    def handle_battle(self, user_id: str, group_id: str) -> tuple:
        """
        開始戰鬥
        :return: (訊息, 怪物ID)
        """
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return ("請先使用 /開始 創建角色", None)

        character = Character(player_data)

        # 隨機遭遇怪物
        monsters = data_loader.get_monsters()

        # 過濾符合等級的怪物
        suitable_monsters = []
        for m in monsters:
            if abs(m['level'] - character.level) <= 5:
                if character.current_village_id in m.get('village_ids', []):
                    suitable_monsters.append(m)

        if not suitable_monsters:
            return ("這附近沒有怪物", None)

        # 隨機選擇
        monster_data = random.choice(suitable_monsters)
        monster = Monster(monster_data)

        message = f"⚔️ 遭遇 {monster.name} (Lv.{monster.level})！\n"
        message += f"HP: {monster.HP}/{monster.max_HP}\n\n"
        message += "戰鬥開始！\n"
        message += "使用 /攻擊 進行普通攻擊\n"
        message += "使用 /技能 查看可用技能\n"
        message += "使用 /逃跑 嘗試逃離"

        return (message, monster_data['id'])

    def handle_store(self, user_id: str, group_id: str) -> str:
        """查看商店"""
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return "請先使用 /開始 創建角色"

        character = Character(player_data)
        return self.store_system.show_store(character.current_village_id)

    def handle_buy(self, user_id: str, group_id: str, item_name: str) -> str:
        """購買道具"""
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return "請先使用 /開始 創建角色"

        character = Character(player_data)

        if not item_name:
            return "請指定要購買的道具名稱\n使用 /購買 <道具名稱>"

        success, message = self.store_system.buy_item(character, user_id, group_id, item_name)

        if success:
            self._save_character(user_id, group_id, character)

        return message

    def handle_use_item(self, user_id: str, group_id: str, item_name: str) -> str:
        """使用道具"""
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return "請先使用 /開始 創建角色"

        character = Character(player_data)

        if not item_name:
            return "請指定要使用的道具名稱\n使用 /使用 <道具名稱>"

        # 找到道具
        items = data_loader.get_items()
        item_data = None
        for item in items:
            if item['name'] == item_name:
                item_data = item
                break

        if not item_data:
            return f"找不到道具：{item_name}"

        success, message = self.item_system.use_item(character, user_id, group_id, item_data['id'])

        if success:
            self._save_character(user_id, group_id, character)

        return message

    def handle_villages(self, user_id: str, group_id: str) -> str:
        """查看村莊"""
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return "請先使用 /開始 創建角色"

        character = Character(player_data)
        return self.village_system.show_villages(user_id, group_id, character.current_village_id)

    def handle_transfer_job(self, user_id: str, group_id: str, job_name: str = None) -> str:
        """轉職"""
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return "請先使用 /開始 創建角色"

        character = Character(player_data)

        if not job_name:
            # 顯示轉職資訊
            can_transfer, jobs, message = self.job_system.can_transfer(character)
            return message

        success, message, mission_data = self.job_system.transfer_job(character, job_name)

        if success and not mission_data:
            # 直接轉職成功
            self._save_character(user_id, group_id, character)

        return message

    def handle_checkin(self, user_id: str, group_id: str) -> str:
        """每日簽到"""
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return "請先使用 /開始 創建角色"

        character = Character(player_data)
        last_checkin = player_data.get('last_checkin_date')

        success, message, rewards = self.checkin_system.daily_checkin(character, last_checkin)

        if success:
            character.add_exp(rewards['exp'])
            character.add_gold(rewards['gold'])
            character.restore_ap(rewards['AP'])

            # 更新簽到日期
            from datetime import date
            self.db.update_player(user_id, group_id, last_checkin_date=str(date.today()))
            self._save_character(user_id, group_id, character)

        return message

    def handle_skills(self, user_id: str, group_id: str) -> str:
        """查看技能"""
        player_data = self.db.get_player(user_id, group_id)
        if not player_data:
            return "請先使用 /開始 創建角色"

        return self.skill_system.show_skills(user_id, group_id)

    def handle_help(self) -> str:
        """幫助訊息"""
        return """【TonyGO! 指令列表】

🎭 角色
/開始 - 創建角色
/狀態 - 查看狀態
/背包 - 查看背包
/轉職 [職業] - 轉職

🎯 活動（隨機執行）
/工作 - 隨機工作
/探索 - 隨機探索
/訓練 [項目] - 訓練
/檢視工作 - 查看可用工作
/檢視探索 - 查看可探索地點

⚔️ 戰鬥
/戰鬥 - 隨機遇怪
/攻擊 - 普通攻擊
/技能 - 查看技能
/逃跑 - 逃離戰鬥

🎒 道具
/使用 <道具> - 使用道具
/商店 - 查看商店
/購買 <道具> - 購買道具

🏘️ 其他
/村莊 - 查看村莊
/簽到 - 每日簽到
/幫助 - 顯示此訊息"""

    def _save_character(self, user_id: str, group_id: str, character: Character):
        """儲存角色資料"""
        char_dict = character.to_dict()
        char_dict.pop('player_id', None)
        char_dict.pop('group_id', None)
        self.db.update_player(user_id, group_id, **char_dict)
