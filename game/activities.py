"""
活動系統 - 工作、探索、訓練
"""
import random
from typing import Dict, Tuple, Optional, List
from utils.data_loader import data_loader
from game.character import Character


class WorkSystem:
    """工作系統"""

    @staticmethod
    def get_available_works(village_id: str) -> List[Dict]:
        """取得指定村莊的工作列表"""
        works = data_loader.get_works()
        return [w for w in works if w.get('village_id') == village_id]

    @staticmethod
    def execute_work(character: Character, work_id: str) -> Tuple[bool, str, Dict]:
        """
        執行工作
        :return: (是否成功, 訊息, 獎勵資料)
        """
        # 找到工作資料
        works = data_loader.get_works()
        work_data = None
        for w in works:
            if w['id'] == work_id:
                work_data = w
                break

        if not work_data:
            return (False, "找不到此工作", {})

        # 檢查 AP
        ap_cost = work_data.get('ap_cost', 5)
        if not character.consume_ap(ap_cost):
            return (False, f"AP 不足（需要 {ap_cost} AP）", {})

        # 計算基本獎勵
        rewards = work_data.get('rewards', {})
        gold = random.randint(rewards['gold']['min'], rewards['gold']['max'])
        exp = random.randint(rewards['exp']['min'], rewards['exp']['max'])

        result_data = {
            'gold': gold,
            'exp': exp,
            'stat_bonus': {},
            'mission_triggered': None
        }

        message = f"【{work_data['name']}】\n"
        message += f"{work_data['description']}\n\n"
        message += f"獲得：{gold} 金幣、{exp} 經驗值\n"

        # 隨機屬性獎勵
        stat_bonus = rewards.get('stat_bonus', {})
        if stat_bonus and random.random() < stat_bonus.get('probability', 0):
            for stat in ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK']:
                if stat in stat_bonus:
                    value = random.randint(stat_bonus[stat]['min'], stat_bonus[stat]['max'])
                    result_data['stat_bonus'][stat] = value
                    message += f"{stat} +{value}\n"

        # 檢查是否觸發工作任務
        trigger_prob = work_data.get('trigger_mission_probability', 0)
        if random.random() < trigger_prob:
            possible_missions = work_data.get('possible_missions', [])
            if possible_missions:
                mission_id = random.choice(possible_missions)
                result_data['mission_triggered'] = mission_id
                message += f"\n[特殊事件觸發！]"

        return (True, message, result_data)


class ExploreSystem:
    """探索系統"""

    @staticmethod
    def get_available_explores(village_id: str) -> List[Dict]:
        """取得指定村莊的探索地點"""
        explores = data_loader.get_explores()
        return [e for e in explores if e.get('village_id') == village_id]

    @staticmethod
    def execute_explore(character: Character, explore_id: str) -> Tuple[bool, str, Dict]:
        """
        執行探索
        :return: (是否成功, 訊息, 結果資料)
        """
        # 找到探索資料
        explores = data_loader.get_explores()
        explore_data = None
        for e in explores:
            if e['id'] == explore_id:
                explore_data = e
                break

        if not explore_data:
            return (False, "找不到此探索地點", {})

        # 檢查 AP
        ap_cost = explore_data.get('ap_cost', 5)
        if not character.consume_ap(ap_cost):
            return (False, f"AP 不足（需要 {ap_cost} AP）", {})

        # 計算基本獎勵
        rewards = explore_data.get('rewards', {})
        gold = random.randint(rewards['gold']['min'], rewards['gold']['max'])
        exp = random.randint(rewards['exp']['min'], rewards['exp']['max'])

        result_data = {
            'gold': gold,
            'exp': exp,
            'stat_bonus': {},
            'encounter_monster': None,
            'mission_triggered': None
        }

        message = f"【探索 - {explore_data['name']}】\n"
        message += f"{explore_data['description']}\n\n"
        message += f"獲得：{gold} 金幣、{exp} 經驗值\n"

        # 隨機屬性獎勵
        stat_bonus = rewards.get('stat_bonus', {})
        if stat_bonus and random.random() < stat_bonus.get('probability', 0):
            if stat_bonus.get('random'):
                # 隨機屬性
                stats = ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK']
                stat = random.choice(stats)
                value = random.randint(1, 3)
                result_data['stat_bonus'][stat] = value
                message += f"{stat} +{value}\n"
            else:
                for stat in ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK']:
                    if stat in stat_bonus:
                        value = random.randint(stat_bonus[stat]['min'], stat_bonus[stat]['max'])
                        result_data['stat_bonus'][stat] = value
                        message += f"{stat} +{value}\n"

        # 檢查是否遭遇怪物
        encounter_prob = explore_data.get('encounter_monster_probability', 0)
        if random.random() < encounter_prob:
            possible_monsters = explore_data.get('possible_monsters', [])
            if possible_monsters:
                monster_id = random.choice(possible_monsters)
                result_data['encounter_monster'] = monster_id
                message += f"\n[遭遇怪物！]"
                return (True, message, result_data)

        # 檢查是否觸發探索任務
        trigger_prob = explore_data.get('trigger_mission_probability', 0)
        if random.random() < trigger_prob:
            possible_missions = explore_data.get('possible_missions', [])
            if possible_missions:
                mission_id = random.choice(possible_missions)
                result_data['mission_triggered'] = mission_id
                message += f"\n[特殊事件觸發！]"

        return (True, message, result_data)


class TrainSystem:
    """訓練系統"""

    @staticmethod
    def get_available_trains(village_id: str) -> List[Dict]:
        """取得指定村莊的訓練項目"""
        trains = data_loader.get_trains()
        return [t for t in trains if village_id in t.get('village_ids', [])]

    @staticmethod
    def execute_train(character: Character, train_id: str) -> Tuple[bool, str, Dict]:
        """
        執行訓練
        :return: (是否成功, 訊息, 結果資料)
        """
        # 找到訓練資料
        trains = data_loader.get_trains()
        train_data = None
        for t in trains:
            if t['id'] == train_id:
                train_data = t
                break

        if not train_data:
            return (False, "找不到此訓練項目", {})

        # 檢查 AP
        ap_cost = train_data.get('ap_cost', 10)
        if not character.consume_ap(ap_cost):
            return (False, f"AP 不足（需要 {ap_cost} AP）", {})

        result_data = {
            'stat_bonus': {},
            'success': True
        }

        message = f"【訓練 - {train_data['name']}】\n"
        message += f"{train_data['description']}\n\n"

        # 檢查是否受傷（訓練失敗）
        injury = train_data.get('injury', {})
        injury_prob = injury.get('probability', 0)

        if random.random() < injury_prob:
            # 訓練失敗
            result_data['success'] = False
            penalty = injury.get('penalty', {})

            message += "[訓練失敗！]\n"
            message += penalty.get('message', '訓練時受傷了') + "\n\n"

            # 扣除 HP
            if 'HP_damage' in penalty:
                hp_damage = penalty['HP_damage']
                result_data['HP_damage'] = hp_damage
                message += f"HP -{hp_damage}\n"

            # 扣除屬性
            for stat in ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK']:
                if stat in penalty:
                    result_data['stat_bonus'][stat] = penalty[stat]
                    message += f"{stat} {penalty[stat]}\n"

            # 隨機扣除
            if 'random_stat' in penalty:
                stats = ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK']
                stat = random.choice(stats)
                result_data['stat_bonus'][stat] = penalty['random_stat']
                message += f"{stat} {penalty['random_stat']}\n"

        else:
            # 訓練成功
            message += "[訓練成功！]\n\n"
            rewards = train_data.get('rewards', {})

            # 增加屬性
            for stat in ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK', 'HP', 'MP']:
                if stat in rewards:
                    value = random.randint(rewards[stat]['min'], rewards[stat]['max'])
                    result_data['stat_bonus'][stat] = value
                    message += f"{stat} +{value}\n"

            # 隨機屬性
            if 'random_stat' in rewards:
                stats = ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK']
                stat = random.choice(stats)
                value = random.randint(rewards['random_stat']['min'], rewards['random_stat']['max'])
                result_data['stat_bonus'][stat] = value
                message += f"{stat} +{value}\n"

        return (True, message, result_data)


class MissionSystem:
    """任務系統"""

    @staticmethod
    def execute_work_mission(character: Character, mission_data: Dict) -> Tuple[bool, str, Dict]:
        """
        執行工作任務
        :return: (是否成功, 訊息, 獎勵)
        """
        mission_type = mission_data.get('mission_type')
        message = f"【{mission_data['name']}】\n{mission_data['description']}\n\n"
        rewards = {}

        if mission_type == 'simple':
            # 簡單機率判定
            success_prob = mission_data.get('success_probability', 0.5)
            if random.random() < success_prob:
                rewards = mission_data.get('rewards', {})
                message += rewards.get('message', '任務成功！')
                return (True, message, rewards)
            else:
                penalty = mission_data.get('failure_penalty', {})
                message += penalty.get('message', '任務失敗！')
                return (False, message, penalty)

        elif mission_type == 'choice':
            # 選擇類型（需要外部處理選擇）
            return (True, message, mission_data.get('choices', []))

        elif mission_type == 'stat_check':
            # 屬性檢查
            required_stat = mission_data.get('required_stat', {})
            success = True

            for stat, value in required_stat.items():
                if getattr(character, stat, 0) < value:
                    success = False
                    break

            if success:
                rewards = mission_data.get('success_rewards', {})
                message += rewards.get('message', '任務成功！')
                return (True, message, rewards)
            else:
                rewards = mission_data.get('failure_rewards', {})
                message += rewards.get('message', '能力不足，任務失敗！')
                return (False, message, rewards)

        elif mission_type == 'battle':
            # 戰鬥類型（需要外部處理戰鬥）
            enemy = mission_data.get('enemy', {})
            return (True, message + f"需要擊敗：{enemy.get('monster_name')}", mission_data)

        return (False, "未知的任務類型", {})

    @staticmethod
    def execute_explore_mission(character: Character, mission_data: Dict) -> Tuple[bool, str, Dict]:
        """
        執行探索任務
        :return: (是否成功, 訊息, 結果)
        """
        mission_type = mission_data.get('mission_type')
        message = f"【{mission_data['name']}】\n{mission_data['description']}\n\n"

        if mission_type == 'story':
            # 劇情類型
            story = mission_data.get('story', '')
            rewards = mission_data.get('rewards', {})
            message += story + "\n\n"
            message += rewards.get('message', '')
            return (True, message, rewards)

        elif mission_type == 'discover_village':
            # 發現村莊
            village_id = mission_data.get('village_id')
            village_name = mission_data.get('village_name')
            rewards = mission_data.get('rewards', {})
            message += f"你發現了新村莊：{village_name}！\n"
            message += rewards.get('message', '')
            rewards['village_id'] = village_id
            return (True, message, rewards)

        elif mission_type == 'collect':
            # 收集類型
            rewards = mission_data.get('rewards', {})
            message += rewards.get('message', '收集成功！')
            return (True, message, rewards)

        elif mission_type == 'quest_item':
            # 需要道具的任務（需要外部檢查背包）
            required_item = mission_data.get('required_item')
            required_quantity = mission_data.get('required_quantity', 1)
            return (True, message, {
                'type': 'quest_item',
                'required_item': required_item,
                'required_quantity': required_quantity,
                'rewards': mission_data.get('rewards', {})
            })

        else:
            # 其他類型使用工作任務的邏輯
            return MissionSystem.execute_work_mission(character, mission_data)
