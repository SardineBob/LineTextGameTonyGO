"""
狀態管理器 - 管理創角流程與戰鬥狀態
"""
import json
from typing import Dict, Optional


class StateManager:
    """狀態管理器（使用記憶體儲存）"""

    def __init__(self):
        # 創角狀態：{(user_id, group_id): {'step': 'name'/'trait', 'name': xxx}}
        self.character_creation_states = {}

        # 戰鬥狀態：{(user_id, group_id): {'monster_id': xxx, 'monster_hp': xxx, 'turn': 1}}
        self.battle_states = {}

    # ==================== 創角流程 ====================

    def start_character_creation(self, user_id: str, group_id: str):
        """開始創角流程"""
        key = (user_id, group_id)
        self.character_creation_states[key] = {
            'step': 'name'
        }

    def set_character_name(self, user_id: str, group_id: str, name: str):
        """設定角色名字"""
        key = (user_id, group_id)
        if key in self.character_creation_states:
            self.character_creation_states[key]['name'] = name
            self.character_creation_states[key]['step'] = 'trait'

    def set_character_trait(self, user_id: str, group_id: str, trait: str):
        """設定特質並完成創角"""
        key = (user_id, group_id)
        if key in self.character_creation_states:
            self.character_creation_states[key]['trait'] = trait
            self.character_creation_states[key]['step'] = 'completed'

    def get_character_creation_state(self, user_id: str, group_id: str) -> Optional[Dict]:
        """取得創角狀態"""
        key = (user_id, group_id)
        return self.character_creation_states.get(key)

    def clear_character_creation(self, user_id: str, group_id: str):
        """清除創角狀態"""
        key = (user_id, group_id)
        if key in self.character_creation_states:
            del self.character_creation_states[key]

    def is_in_character_creation(self, user_id: str, group_id: str) -> bool:
        """檢查是否在創角流程中"""
        key = (user_id, group_id)
        return key in self.character_creation_states

    # ==================== 戰鬥狀態 ====================

    def start_battle(self, user_id: str, group_id: str, monster_id: str):
        """開始戰鬥"""
        from utils.data_loader import data_loader
        from game.battle import Monster

        monster_data = data_loader.get_monster_by_id(monster_id)
        if not monster_data:
            return False

        monster = Monster(monster_data)

        key = (user_id, group_id)
        self.battle_states[key] = {
            'monster_id': monster_id,
            'monster_name': monster.name,
            'monster_hp': monster.HP,
            'monster_max_hp': monster.max_HP,
            'monster_level': monster.level,
            'turn': 1,
            'skill_cooldowns': {},
            'monster_data': monster_data  # 保存完整怪物資料
        }
        return True

    def get_battle_state(self, user_id: str, group_id: str) -> Optional[Dict]:
        """取得戰鬥狀態"""
        key = (user_id, group_id)
        return self.battle_states.get(key)

    def update_monster_hp(self, user_id: str, group_id: str, hp: int):
        """更新怪物 HP"""
        key = (user_id, group_id)
        if key in self.battle_states:
            self.battle_states[key]['monster_hp'] = max(0, hp)

    def increment_battle_turn(self, user_id: str, group_id: str):
        """增加戰鬥回合"""
        key = (user_id, group_id)
        if key in self.battle_states:
            self.battle_states[key]['turn'] += 1

    def end_battle(self, user_id: str, group_id: str):
        """結束戰鬥"""
        key = (user_id, group_id)
        if key in self.battle_states:
            del self.battle_states[key]

    def is_in_battle(self, user_id: str, group_id: str) -> bool:
        """檢查是否在戰鬥中"""
        key = (user_id, group_id)
        return key in self.battle_states


# 全域實例
state_manager = StateManager()
