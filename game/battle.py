"""
戰鬥系統 - 處理 PvE 和 PvP 戰鬥
"""
import random
from typing import Dict, List, Optional, Tuple
from utils.data_loader import data_loader
from game.character import Character
import math


class Monster:
    """怪物類別"""

    def __init__(self, monster_data: Dict, level: int = None):
        """初始化怪物"""
        self.id = monster_data['id']
        self.name = monster_data['name']
        self.type = monster_data['type']
        self.level = level if level else monster_data['level']

        # 基礎屬性
        attrs = monster_data['attributes']
        self.max_HP = attrs['HP']
        self.HP = self.max_HP
        self.STR = attrs['STR']
        self.AGI = attrs['AGI']
        self.VIT = attrs['VIT']
        self.INT = attrs['INT']
        self.DEX = attrs['DEX']
        self.LUK = attrs['LUK']

        # 計算衍生屬性
        self.calculate_derived_stats()

        # 獎勵
        self.rewards = monster_data.get('rewards', {})

    def calculate_derived_stats(self):
        """計算衍生屬性"""
        formula_data = data_loader.get_formula()
        attributes = formula_data.get('attributes', {})

        stats = {
            'STR': self.STR,
            'AGI': self.AGI,
            'VIT': self.VIT,
            'INT': self.INT,
            'DEX': self.DEX,
            'LUK': self.LUK
        }

        self.ATK = self._calculate_stat(attributes.get('ATK', {}).get('formula', ''), stats)
        self.DEF = self._calculate_stat(attributes.get('DEF', {}).get('formula', ''), stats)
        self.MATK = self._calculate_stat(attributes.get('MATK', {}).get('formula', ''), stats)
        self.MDEF = self._calculate_stat(attributes.get('MDEF', {}).get('formula', ''), stats)
        self.FLEE = self._calculate_stat(attributes.get('FLEE', {}).get('formula', ''), stats)
        self.CRIT = self._calculate_stat(attributes.get('CRIT', {}).get('formula', ''), stats)
        self.ASPD = self._calculate_stat(attributes.get('ASPD', {}).get('formula', ''), stats)

    def _calculate_stat(self, formula: str, stats: Dict) -> float:
        """計算單一屬性值"""
        if not formula:
            return 0.0

        try:
            formula = formula.replace('STR', str(stats['STR']))
            formula = formula.replace('AGI', str(stats['AGI']))
            formula = formula.replace('VIT', str(stats['VIT']))
            formula = formula.replace('INT', str(stats['INT']))
            formula = formula.replace('DEX', str(stats['DEX']))
            formula = formula.replace('LUK', str(stats['LUK']))

            result = eval(formula)
            return round(result, 2)
        except Exception:
            return 0.0

    def take_damage(self, damage: int) -> bool:
        """受到傷害，回傳是否死亡"""
        self.HP -= damage
        if self.HP < 0:
            self.HP = 0
        return self.HP == 0


class Battle:
    """戰鬥管理類別"""

    def __init__(self, attacker: Character, defender=None, monster: Monster = None):
        """
        初始化戰鬥
        :param attacker: 攻擊方（玩家）
        :param defender: 防守方（玩家，PvP時使用）
        :param monster: 怪物（PvE時使用）
        """
        self.attacker = attacker
        self.defender = defender
        self.monster = monster

        self.turn = 1
        self.battle_log = []
        self.skill_cooldowns = {}  # 技能冷卻：{skill_id: remaining_turns}
        self.buffs = {
            'attacker': {},  # {stat_name: (bonus, remaining_turns)}
            'defender': {}
        }

        # 判斷戰鬥類型
        if monster:
            self.battle_type = 'pve'
            self.target = monster
        elif defender:
            self.battle_type = 'pvp'
            self.target = defender
        else:
            raise ValueError("必須提供 defender 或 monster")

    def calculate_damage(self, attacker_obj, defender_obj, damage_type: str = 'physical',
                        bonus_multiplier: float = 1.0) -> Tuple[int, bool, bool]:
        """
        計算傷害
        :return: (傷害值, 是否爆擊, 是否閃避)
        """
        formula_data = data_loader.get_formula()
        battle_formulas = formula_data.get('battle', {})

        # 檢查閃避
        dodge_chance = min(50, defender_obj.FLEE / 10)
        if random.random() * 100 < dodge_chance:
            return (0, False, True)

        # 檢查爆擊
        crit_chance = min(80, attacker_obj.CRIT / 10)
        is_crit = random.random() * 100 < crit_chance

        # 計算基礎傷害
        if damage_type == 'physical':
            # 物理傷害
            base_damage = max(1, (attacker_obj.ATK - defender_obj.DEF * 0.5) * (1 + attacker_obj.STR * 0.01))
        else:
            # 魔法傷害
            base_damage = max(1, (attacker_obj.MATK - defender_obj.MDEF * 0.5) * (1 + attacker_obj.INT * 0.01))

        # 套用技能加成
        damage = base_damage * bonus_multiplier

        # 爆擊傷害加倍
        if is_crit:
            damage *= 2

        return (int(damage), is_crit, False)

    def get_attack_count(self, attacker_obj) -> int:
        """取得每回合攻擊次數"""
        attack_count = int(attacker_obj.ASPD / 50) + 1
        return min(max(attack_count, 1), 5)  # 最少1次，最多5次

    def normal_attack(self, attacker_obj, defender_obj, attacker_name: str) -> str:
        """普通攻擊"""
        attack_count = self.get_attack_count(attacker_obj)
        total_damage = 0
        messages = []

        for i in range(attack_count):
            damage, is_crit, is_dodge = self.calculate_damage(attacker_obj, defender_obj)

            if is_dodge:
                messages.append(f"  第{i+1}擊：閃避！")
            else:
                defender_obj.take_damage(damage)
                total_damage += damage
                crit_text = " [爆擊！]" if is_crit else ""
                messages.append(f"  第{i+1}擊：造成 {damage} 點傷害{crit_text}")

        result = f"{attacker_name} 發動攻擊 (共{attack_count}次)：\n" + "\n".join(messages)
        result += f"\n總傷害：{total_damage}"

        return result

    def use_skill(self, skill_id: str, user_obj, target_obj, user_name: str) -> Tuple[bool, str]:
        """
        使用技能
        :return: (是否成功, 訊息)
        """
        skill_data = data_loader.get_skill_by_id(skill_id)
        if not skill_data:
            return (False, "技能不存在")

        # 檢查冷卻
        if skill_id in self.skill_cooldowns and self.skill_cooldowns[skill_id] > 0:
            return (False, f"技能冷卻中，剩餘 {self.skill_cooldowns[skill_id]} 回合")

        # 檢查 MP
        mp_cost = skill_data.get('mp_cost', 0)
        if not user_obj.consume_mp(mp_cost):
            return (False, f"MP 不足（需要 {mp_cost} MP）")

        # 取得技能效果
        effects = skill_data.get('effects', {})
        damage_type = skill_data.get('damage_type', 'physical')

        message = f"{user_name} 使用技能【{skill_data['name']}】！\n"

        # 根據技能類型執行效果
        if damage_type == 'heal':
            # 治療技能
            heal_formula = effects.get('heal_amount', '0')
            heal_amount = int(eval(heal_formula.replace('INT', str(user_obj.INT))))
            user_obj.heal(heal_amount)
            message += f"恢復了 {heal_amount} HP！"

        elif damage_type == 'buff':
            # 增益技能
            duration = effects.get('duration', 3)
            if 'ATK_bonus' in effects:
                self.buffs['attacker' if user_obj == self.attacker else 'defender']['ATK'] = (effects['ATK_bonus'], duration)
                message += f"攻擊力提升 {int((effects['ATK_bonus']-1)*100)}%！"
            if 'DEF_bonus' in effects:
                self.buffs['attacker' if user_obj == self.attacker else 'defender']['DEF'] = (effects['DEF_bonus'], duration)
                message += f"防禦力提升 {int((effects['DEF_bonus']-1)*100)}%！"

        else:
            # 攻擊技能
            hit_count = effects.get('hit_count', 1)
            atk_bonus = effects.get('ATK_bonus', 1.0)
            matk_bonus = effects.get('MATK_bonus', 1.0)
            guaranteed_crit = effects.get('guaranteed_crit', False)

            bonus = atk_bonus if damage_type == 'physical' else matk_bonus
            total_damage = 0

            for i in range(hit_count):
                damage, is_crit, is_dodge = self.calculate_damage(user_obj, target_obj, damage_type, bonus)

                if guaranteed_crit and not is_dodge:
                    damage *= 2
                    is_crit = True

                if is_dodge:
                    message += f"\n  第{i+1}擊：閃避！"
                else:
                    target_obj.take_damage(damage)
                    total_damage += damage
                    crit_text = " [爆擊！]" if is_crit else ""
                    message += f"\n  第{i+1}擊：造成 {damage} 點傷害{crit_text}"

            message += f"\n總傷害：{total_damage}"

            # 生命吸取
            if 'lifesteal' in effects:
                heal = int(total_damage * effects['lifesteal'])
                user_obj.heal(heal)
                message += f"\n吸取 {heal} HP！"

        # 設定冷卻
        cooldown = skill_data.get('cooldown', 0)
        if cooldown > 0:
            self.skill_cooldowns[skill_id] = cooldown

        return (True, message)

    def execute_turn(self, action: Dict) -> Tuple[bool, str]:
        """
        執行一個回合
        :param action: {'type': 'attack'/'skill'/'escape', 'skill_id': xxx}
        :return: (戰鬥是否結束, 訊息)
        """
        message = f"\n【第 {self.turn} 回合】\n"

        # 玩家行動
        action_type = action.get('type', 'attack')

        if action_type == 'escape':
            # 逃跑
            escape_chance = 50 + (self.attacker.AGI - self.target.AGI) * 0.5
            escape_chance = max(10, min(90, escape_chance))

            if random.random() * 100 < escape_chance:
                message += f"{self.attacker.name} 成功逃跑了！"
                return (True, message)
            else:
                message += f"{self.attacker.name} 逃跑失敗！\n"

        elif action_type == 'skill':
            skill_id = action.get('skill_id')
            success, skill_msg = self.use_skill(skill_id, self.attacker, self.target, self.attacker.name)
            message += skill_msg + "\n"

            if not success:
                # 技能失敗，改為普通攻擊
                message += "\n改為普通攻擊：\n"
                message += self.normal_attack(self.attacker, self.target, self.attacker.name) + "\n"
        else:
            # 普通攻擊
            message += self.normal_attack(self.attacker, self.target, self.attacker.name) + "\n"

        # 檢查目標是否死亡
        if self.target.HP <= 0:
            message += f"\n{self.target.name if isinstance(self.target, Character) else self.target.name} 被擊敗了！"
            return (True, message)

        # 目標反擊
        message += f"\n{self.target.name if isinstance(self.target, Character) else self.target.name} 的回合：\n"
        message += self.normal_attack(self.target, self.attacker,
                                     self.target.name if isinstance(self.target, Character) else self.target.name) + "\n"

        # 檢查玩家是否死亡
        if self.attacker.HP <= 0:
            message += f"\n{self.attacker.name} 被擊敗了！"
            return (True, message)

        # 更新冷卻和 Buff
        self.update_cooldowns()
        self.update_buffs()

        self.turn += 1
        return (False, message)

    def update_cooldowns(self):
        """更新技能冷卻"""
        for skill_id in list(self.skill_cooldowns.keys()):
            self.skill_cooldowns[skill_id] -= 1
            if self.skill_cooldowns[skill_id] <= 0:
                del self.skill_cooldowns[skill_id]

    def update_buffs(self):
        """更新 Buff 持續時間"""
        for side in ['attacker', 'defender']:
            for stat in list(self.buffs[side].keys()):
                bonus, remaining = self.buffs[side][stat]
                remaining -= 1
                if remaining <= 0:
                    del self.buffs[side][stat]
                else:
                    self.buffs[side][stat] = (bonus, remaining)

    def get_battle_rewards(self) -> Dict:
        """
        取得戰鬥獎勵（僅 PvE）
        """
        if self.battle_type != 'pve' or not self.monster:
            return {}

        rewards = self.monster.rewards
        result = {
            'exp': random.randint(rewards['exp']['min'], rewards['exp']['max']),
            'gold': random.randint(rewards['gold']['min'], rewards['gold']['max']),
            'items': [],
            'stat_bonus': {}
        }

        # 道具掉落
        for item_drop in rewards.get('items', []):
            if random.random() < item_drop['probability']:
                result['items'].append({
                    'item_id': item_drop['item_id'],
                    'item_name': item_drop['item_name'],
                    'quantity': 1
                })

        # 屬性獎勵
        stat_bonus = rewards.get('stat_bonus', {})
        if random.random() < stat_bonus.get('probability', 0):
            for stat_data in stat_bonus.get('stats', []):
                stat_name = stat_data['stat']
                value = random.randint(stat_data['value']['min'], stat_data['value']['max'])
                result['stat_bonus'][stat_name] = value

        return result
