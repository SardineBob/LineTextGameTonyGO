"""
Console 測試模式 - 主程式
模擬 LINE Bot 遊戲環境，在終端機中進行測試
"""
import sys
import os

# 將專案根目錄加入路徑
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.init_db import init_database
from game.character import Character
from game.battle import Battle, Monster
from line_game_bot.game_controller import GameController
from line_game_bot.state_manager import state_manager
from utils.data_loader import data_loader
from config import Config
import random


# 模擬 LINE Bot Event 物件
class MockSource:
    """模擬訊息來源"""
    def __init__(self, user_id, group_id):
        self.user_id = user_id
        self.group_id = group_id


class MockMessage:
    """模擬訊息內容"""
    def __init__(self, text):
        self.text = text


class MockEvent:
    """模擬 LINE Bot Event"""
    def __init__(self, user_id, group_id, text):
        self.source = MockSource(user_id, group_id)
        self.message = MockMessage(text)
        self.reply_token = "console_reply_token"


class ConsoleGame:
    """Console 遊戲管理器"""

    def __init__(self):
        # 使用統一的 GameController
        self.game = GameController()
        self.player_id = "console_player"
        self.group_id = "console_group"
        self.character = None

        self.in_battle = False
        self.current_battle = None

    def start(self):
        """啟動遊戲"""
        print("=" * 60)
        print("歡迎來到 TonyGO! Console 測試模式".center(60))
        print("=" * 60)
        print()

        # 檢查是否已有角色
        player_data = self.game.get_or_create_player(self.player_id, self.group_id)

        if player_data:
            print("檢測到已存在的角色！")
            choice = input("是否載入角色？(y/n): ").strip().lower()

            if choice == 'y':
                self.character = Character(player_data)
                print(f"\n歡迎回來，{self.character.name}！")
            else:
                choice = input("是否刪除舊角色並重新創建？(y/n): ").strip().lower()
                if choice == 'y':
                    self.game.db.delete_player(self.player_id, self.group_id)
                    self.create_character()
                else:
                    print("載入現有角色...")
                    self.character = Character(player_data)
        else:
            self.create_character()

        # 進入主循環
        self.main_loop()

    def create_character(self):
        """創建角色"""
        print("\n" + "=" * 60)
        print("創建角色".center(60))
        print("=" * 60)

        # 輸入名字
        name = input("\n請輸入角色名字: ").strip()
        if not name:
            name = "測試角色"

        # 選擇特質
        print("\n請選擇特質：")
        traits = ['勇氣', '友情', '愛心', '知識', '純真', '誠實', '希望', '光明', '溫柔']
        for i, trait in enumerate(traits, 1):
            print(f"{i}. {trait}")

        while True:
            try:
                choice = int(input("\n請輸入編號 (1-9): "))
                if 1 <= choice <= 9:
                    trait = traits[choice - 1]
                    break
                else:
                    print("請輸入 1-9 的數字！")
            except ValueError:
                print("請輸入有效的數字！")

        # 建立角色（使用 GameController）
        success, message = self.game.create_character(self.player_id, self.group_id, name, trait)
        print(f"\n{message}")

        # 載入角色
        player_data = self.game.get_or_create_player(self.player_id, self.group_id)
        self.character = Character(player_data)

        print(f"\n角色創建成功！")
        print(f"名字：{name}")
        print(f"特質：{trait}")
        print(f"\n你現在位於【新手村】")

    def main_loop(self):
        """主遊戲循環 - 直接使用 app.py 的 handle_message"""
        # 導入 app.py 的 handle_message
        import app

        # 建立模擬的 reply_message 函數
        def mock_reply_message(reply_token, text):
            """模擬 LINE Bot 回覆訊息"""
            print(f"\n{text}")

        # 替換 app.py 中的 reply_message 函數
        original_reply_message = app.reply_message
        app.reply_message = mock_reply_message

        print("\n輸入 /幫助 查看可用指令")
        print("輸入 /離開 結束遊戲\n")

        while True:
            try:
                # 顯示角色當前狀態簡要資訊
                if self.character:
                    print(f"\n【{self.character.name}】 Lv.{self.character.level} | HP:{self.character.HP}/{self.character.max_HP} | AP:{self.character.AP}/{self.character.max_AP} | 金幣:{self.character.gold}")

                # 讀取指令
                command = input("> ").strip()

                if not command:
                    continue

                # 處理特殊的 console 專屬指令
                if command.lower() in ["/離開", "/exit"]:
                    self.save_character()
                    print("\n感謝遊玩！再見！")
                    break
                elif command.lower() == "/備份":
                    self.create_backup()
                    continue
                elif command.lower() == "/存檔":
                    self.save_character()
                    print("\n✅ 存檔成功！")
                    continue

                # 創建模擬的 event 物件
                mock_event = MockEvent(self.player_id, self.group_id, command)

                # 調用 app.py 的 handle_message
                try:
                    app.handle_message(mock_event)

                    # 重新載入角色資料
                    player_data = self.game.get_or_create_player(self.player_id, self.group_id)
                    if player_data:
                        self.character = Character(player_data)

                except Exception as e:
                    print(f"\n處理指令時發生錯誤：{e}")
                    import traceback
                    traceback.print_exc()

            except KeyboardInterrupt:
                print("\n\n遊戲中斷")
                self.save_character()
                break
            except Exception as e:
                print(f"\n發生錯誤：{e}")
                import traceback
                traceback.print_exc()

        # 恢復原始的 reply_message
        app.reply_message = original_reply_message
        print("遊戲已結束")

    def show_help(self):
        """顯示幫助"""
        help_text = """
【可用指令】

=== 角色相關 ===
/狀態          - 查看角色狀態
/背包          - 查看背包道具
/技能          - 查看已解鎖技能
/轉職 [職業]   - 查看/轉職到指定職業
/簽到          - 每日簽到

=== 活動相關 ===
/工作 <工作名>  - 執行工作（消耗5 AP）
/探索 <地點名>  - 進行探索（消耗5 AP）
/訓練 <訓練名>  - 進行訓練（消耗10 AP）

=== 戰鬥相關 ===
/戰鬥          - 隨機遭遇怪物
/攻擊          - 戰鬥中普通攻擊
/技能 <技能名>  - 戰鬥中使用技能
/逃跑          - 逃離戰鬥

=== 道具相關 ===
/使用 <道具名>  - 使用道具
/商店          - 查看商店商品
/購買 <道具名>  - 購買道具
/販售 <道具名>  - 販售道具

=== 村莊相關 ===
/村莊          - 查看已發現的村莊
/前往 <村莊名>  - 前往指定村莊

=== 系統相關 ===
/存檔          - 手動儲存進度
/備份          - 建立資料庫備份
/離開          - 存檔並離開遊戲
"""
        print(help_text)

    def show_status(self):
        """顯示角色狀態"""
        message = self.game.handle_status(self.player_id, self.group_id)
        print(f"\n{message}")

    def show_backpack(self):
        """顯示背包"""
        message = self.game.handle_backpack(self.player_id, self.group_id)
        print(f"\n{message}")

    def show_skills(self):
        """顯示技能"""
        message = self.game.handle_skills(self.player_id, self.group_id)
        print(f"\n{message}")

    def do_view_works(self, arg: str):
        """檢視可用工作"""
        message = self.game.handle_view_works(self.player_id, self.group_id)
        print(f"\n{message}")

    def do_work(self, work_name: str):
        """執行工作 - 從可用工作中隨機選擇一個"""
        message = self.game.handle_work(self.player_id, self.group_id)
        print(f"\n{message}")
        # 重新載入角色資料
        player_data = self.game.get_or_create_player(self.player_id, self.group_id)
        self.character = Character(player_data)

    def do_view_explores(self, arg: str):
        """檢視可探索地點"""
        message = self.game.handle_view_explores(self.player_id, self.group_id)
        print(f"\n{message}")

    def do_explore(self, explore_name: str):
        """執行探索 - 從可用探索地點中隨機選擇一個"""
        message, has_monster, monster_id = self.game.handle_explore(self.player_id, self.group_id)

        print(f"\n{message}")

        # 重新載入角色資料
        player_data = self.game.get_or_create_player(self.player_id, self.group_id)
        self.character = Character(player_data)

        # 檢查是否遭遇怪物
        if has_monster and monster_id:
            self.encounter_monster(monster_id)

    def do_train(self, train_name: str):
        """執行訓練"""
        if not train_name:
            # 顯示可用訓練
            trains = self.train_system.get_available_trains(self.character.current_village_id)
            if not trains:
                print("\n此村莊沒有可用的訓練")
                return

            print("\n【可用訓練】")
            for train in trains:
                print(f"  {train['name']} - {train['description']}")
            return

        # 找到訓練
        trains = self.train_system.get_available_trains(self.character.current_village_id)
        train_data = None
        for t in trains:
            if t['name'] == train_name:
                train_data = t
                break

        if not train_data:
            print(f"\n找不到訓練：{train_name}")
            return

        # 執行訓練
        success, message, result = self.train_system.execute_train(self.character, train_data['id'])

        if success:
            print(f"\n{message}")

            # 套用結果
            if 'HP_damage' in result:
                self.character.take_damage(result['HP_damage'])

            for stat, value in result.get('stat_bonus', {}).items():
                if stat in ['HP', 'MP']:
                    setattr(self.character, f'max_{stat}', getattr(self.character, f'max_{stat}') + value)
                else:
                    setattr(self.character, stat, getattr(self.character, stat) + value)

            self.character.update_derived_stats()
            self.save_character()
        else:
            print(f"\n{message}")

    def start_battle(self, target: str):
        """開始戰鬥"""
        if self.in_battle:
            print("\n你已經在戰鬥中了！")
            return

        # 隨機遭遇怪物
        monsters = data_loader.get_monsters()

        # 過濾符合等級的怪物
        suitable_monsters = []
        for m in monsters:
            if abs(m['level'] - self.character.level) <= 5:
                if self.character.current_village_id in m.get('village_ids', []):
                    suitable_monsters.append(m)

        if not suitable_monsters:
            print("\n這附近沒有怪物")
            return

        # 隨機選擇
        monster_data = random.choice(suitable_monsters)
        self.encounter_monster(monster_data['id'])

    def encounter_monster(self, monster_id: str):
        """遭遇怪物"""
        monster_data = data_loader.get_monster_by_id(monster_id)
        if not monster_data:
            print("\n怪物資料錯誤")
            return

        monster = Monster(monster_data)
        self.current_battle = Battle(self.character, monster=monster)
        self.in_battle = True

        print(f"\n⚔️ 遭遇 {monster.name} (Lv.{monster.level})！")
        print(f"HP: {monster.HP}/{monster.max_HP}")
        print(f"\n戰鬥開始！輸入 /攻擊、/技能、/逃跑 進行戰鬥")

    def battle_attack(self):
        """戰鬥中普通攻擊"""
        if not self.in_battle:
            print("\n你不在戰鬥中")
            return

        action = {'type': 'attack'}
        is_end, message = self.current_battle.execute_turn(action)

        print(message)

        if is_end:
            self.end_battle()

    def battle_skill(self, skill_name: str):
        """戰鬥中使用技能"""
        if not self.in_battle:
            print("\n你不在戰鬥中")
            return

        if not skill_name:
            self.show_skills()
            return

        # 找到技能
        skills = self.skill_system.get_available_skills(self.player_id, self.group_id)
        skill_data = None
        for s in skills:
            if s['name'] == skill_name:
                skill_data = s
                break

        if not skill_data:
            print(f"\n你沒有此技能：{skill_name}")
            return

        action = {'type': 'skill', 'skill_id': skill_data['id']}
        is_end, message = self.current_battle.execute_turn(action)

        print(message)

        if is_end:
            self.end_battle()

    def battle_escape(self):
        """逃離戰鬥"""
        if not self.in_battle:
            print("\n你不在戰鬥中")
            return

        action = {'type': 'escape'}
        is_end, message = self.current_battle.execute_turn(action)

        print(message)

        if is_end:
            self.in_battle = False
            self.current_battle = None
            self.save_character()

    def end_battle(self):
        """結束戰鬥"""
        if self.character.HP <= 0:
            # 玩家死亡
            print("\n💀 你被擊敗了...")
            self.character.death_count += 1

            # 死亡懲罰
            self.character.gold = int(self.character.gold * 0.7)
            print(f"金幣減少 30%，剩餘：{self.character.gold}")

            # 恢復少量 HP
            self.character.HP = int(self.character.max_HP * 0.1)
        else:
            # 玩家勝利
            print("\n🎉 戰鬥勝利！")

            # 取得獎勵
            rewards = self.current_battle.get_battle_rewards()

            if rewards:
                print("\n【獲得獎勵】")
                print(f"經驗值：{rewards['exp']}")
                print(f"金幣：{rewards['gold']}")

                self.character.add_exp(rewards['exp'])
                self.character.add_gold(rewards['gold'])

                # 道具
                for item in rewards.get('items', []):
                    self.db.add_item(self.player_id, self.group_id, item['item_id'], item['quantity'])
                    print(f"獲得道具：{item['item_name']} x{item['quantity']}")

                # 屬性獎勵
                for stat, value in rewards.get('stat_bonus', {}).items():
                    if stat in ['HP', 'MP', 'AP']:
                        setattr(self.character, f'max_{stat}', getattr(self.character, f'max_{stat}') + value)
                    else:
                        setattr(self.character, stat, getattr(self.character, stat) + value)
                    print(f"{stat} +{value}")

                self.character.update_derived_stats()

            # 檢查技能解鎖
            new_skills = self.skill_system.check_unlock_skills(self.character, self.player_id, self.group_id)
            if new_skills:
                print("\n✨ 解鎖新技能！")
                for skill_id in new_skills:
                    skill = data_loader.get_skill_by_id(skill_id)
                    if skill:
                        print(f"  {skill['name']}")

        self.in_battle = False
        self.current_battle = None
        self.save_character()

    def show_store(self):
        """顯示商店"""
        message = self.game.handle_store(self.player_id, self.group_id)
        print(f"\n{message}")

    def buy_item(self, item_name: str):
        """購買道具"""
        message = self.game.handle_buy(self.player_id, self.group_id, item_name)
        print(f"\n{message}")
        # 重新載入角色資料
        player_data = self.game.get_or_create_player(self.player_id, self.group_id)
        self.character = Character(player_data)

    def sell_item(self, item_name: str):
        """販售道具"""
        if not item_name:
            print("\n請指定要販售的道具名稱")
            return
        # 販售功能未在 GameController 中實作，保持原樣
        print("\n販售功能暫未開放")

    def use_item(self, item_name: str):
        """使用道具"""
        message = self.game.handle_use_item(self.player_id, self.group_id, item_name)
        print(f"\n{message}")
        # 重新載入角色資料
        player_data = self.game.get_or_create_player(self.player_id, self.group_id)
        self.character = Character(player_data)

    def transfer_job(self, job_name: str):
        """轉職"""
        message = self.game.handle_transfer_job(self.player_id, self.group_id, job_name)
        print(f"\n{message}")
        # 重新載入角色資料
        player_data = self.game.get_or_create_player(self.player_id, self.group_id)
        self.character = Character(player_data)

    def show_villages(self):
        """顯示村莊"""
        message = self.game.handle_villages(self.player_id, self.group_id)
        print(f"\n{message}")

    def travel_to(self, village_name: str):
        """前往村莊"""
        if not village_name:
            print("\n請指定村莊名稱")
            return

        success, message = self.village_system.travel_to_village(self.character, self.player_id, self.group_id, village_name)
        print(f"\n{message}")

        if success:
            self.save_character()

    def daily_checkin(self):
        """每日簽到"""
        message = self.game.handle_checkin(self.player_id, self.group_id)
        print(f"\n{message}")
        # 重新載入角色資料
        player_data = self.game.get_or_create_player(self.player_id, self.group_id)
        self.character = Character(player_data)

    def create_backup(self):
        """建立備份"""
        success, result = self.backup_system.create_backup(Config.DATABASE_PATH)

        if success:
            print(f"\n✅ 備份成功！")
            print(f"備份檔案：{result}")
        else:
            print(f"\n❌ {result}")

    def save_character(self):
        """儲存角色"""
        # 使用 GameController 的內部方法儲存
        self.game._save_character(self.player_id, self.group_id, self.character)


def main():
    """主程式入口"""
    # 初始化資料庫
    try:
        init_database()
    except Exception as e:
        print(f"資料庫初始化失敗：{e}")
        return

    # 啟動遊戲
    game = ConsoleGame()
    game.start()


if __name__ == "__main__":
    main()
