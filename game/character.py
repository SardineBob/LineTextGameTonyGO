"""
角色系統 - 管理角色屬性與計算
"""
import random
from typing import Dict, Optional
from utils.data_loader import data_loader
from config import Config
import math


class Character:
    """角色類別"""

    def __init__(self, player_data: Dict):
        """初始化角色"""
        self.player_id = player_data.get('player_id')
        self.group_id = player_data.get('group_id')
        self.name = player_data.get('name')
        self.trait = player_data.get('trait')
        self.job_id = player_data.get('job_id', 'J001')
        self.level = player_data.get('level', 1)
        self.exp = player_data.get('exp', 0)

        # 基礎屬性
        self.HP = player_data.get('HP', Config.INITIAL_HP)
        self.max_HP = player_data.get('max_HP', Config.INITIAL_HP)
        self.MP = player_data.get('MP', Config.INITIAL_MP)
        self.max_MP = player_data.get('max_MP', Config.INITIAL_MP)
        self.AP = player_data.get('AP', Config.INITIAL_AP)
        self.max_AP = player_data.get('max_AP', Config.INITIAL_AP)

        self.STR = player_data.get('STR', Config.INITIAL_STR)
        self.AGI = player_data.get('AGI', Config.INITIAL_AGI)
        self.VIT = player_data.get('VIT', Config.INITIAL_VIT)
        self.INT = player_data.get('INT', Config.INITIAL_INT)
        self.DEX = player_data.get('DEX', Config.INITIAL_DEX)
        self.LUK = player_data.get('LUK', Config.INITIAL_LUK)

        self.gold = player_data.get('gold', Config.INITIAL_GOLD)
        self.current_village_id = player_data.get('current_village_id', 'V001')
        self.death_count = player_data.get('death_count', 0)

        # 計算衍生屬性
        self.update_derived_stats()

    def update_derived_stats(self):
        """更新衍生屬性（ATK, DEF, MATK, MDEF, FLEE, CRIT, ASPD）"""
        # 先取得特質加成後的基礎屬性
        trait_stats = self.get_trait_bonus_stats()

        # 取得公式
        formula_data = data_loader.get_formula()
        attributes = formula_data.get('attributes', {})

        # 計算各項衍生屬性
        self.ATK = self._calculate_stat(attributes.get('ATK', {}).get('formula', ''), trait_stats)
        self.DEF = self._calculate_stat(attributes.get('DEF', {}).get('formula', ''), trait_stats)
        self.MATK = self._calculate_stat(attributes.get('MATK', {}).get('formula', ''), trait_stats)
        self.MDEF = self._calculate_stat(attributes.get('MDEF', {}).get('formula', ''), trait_stats)
        self.FLEE = self._calculate_stat(attributes.get('FLEE', {}).get('formula', ''), trait_stats)
        self.CRIT = self._calculate_stat(attributes.get('CRIT', {}).get('formula', ''), trait_stats)
        self.ASPD = self._calculate_stat(attributes.get('ASPD', {}).get('formula', ''), trait_stats)

    def get_trait_bonus_stats(self) -> Dict:
        """取得特質加成後的基礎屬性"""
        formula_data = data_loader.get_formula()
        trait_bonus = formula_data.get('trait_bonus', {}).get(self.trait, {})

        return {
            'STR': self.STR * (1 + trait_bonus.get('STR', 0)),
            'AGI': self.AGI * (1 + trait_bonus.get('AGI', 0)),
            'VIT': self.VIT * (1 + trait_bonus.get('VIT', 0)),
            'INT': self.INT * (1 + trait_bonus.get('INT', 0)),
            'DEX': self.DEX * (1 + trait_bonus.get('DEX', 0)),
            'LUK': self.LUK * (1 + trait_bonus.get('LUK', 0))
        }

    def _calculate_stat(self, formula: str, stats: Dict) -> float:
        """計算單一屬性值"""
        if not formula:
            return 0.0

        try:
            # 替換公式中的變數
            formula = formula.replace('STR', str(stats['STR']))
            formula = formula.replace('AGI', str(stats['AGI']))
            formula = formula.replace('VIT', str(stats['VIT']))
            formula = formula.replace('INT', str(stats['INT']))
            formula = formula.replace('DEX', str(stats['DEX']))
            formula = formula.replace('LUK', str(stats['LUK']))

            # 計算結果
            result = eval(formula)
            return round(result, 2)
        except Exception as e:
            print(f"計算公式錯誤: {formula}, {e}")
            return 0.0

    def add_exp(self, exp: int) -> bool:
        """增加經驗值，回傳是否升級"""
        self.exp += exp
        exp_needed = self.get_exp_needed()

        if self.exp >= exp_needed:
            self.level_up()
            return True
        return False

    def get_exp_needed(self) -> int:
        """取得升級所需經驗值"""
        # 簡單的經驗值計算：100 * level^1.5
        return int(100 * (self.level ** 1.5))

    def level_up(self):
        """升級"""
        self.level += 1
        self.exp = 0

        # 根據職業取得升級獎勵
        job_data = data_loader.get_job_by_id(self.job_id)
        if not job_data:
            return

        bonus = job_data.get('level_up_bonus', {})

        # 隨機增加屬性
        hp_gain = random.randint(bonus.get('HP', {}).get('min', 10), bonus.get('HP', {}).get('max', 20))
        mp_gain = random.randint(bonus.get('MP', {}).get('min', 3), bonus.get('MP', {}).get('max', 8))
        ap_gain = random.randint(bonus.get('AP', {}).get('min', 1), bonus.get('AP', {}).get('max', 20))

        self.max_HP += hp_gain
        self.max_MP += mp_gain
        self.max_AP += ap_gain

        # 完全恢復
        self.HP = self.max_HP
        self.MP = self.max_MP
        self.AP = self.max_AP

        # 增加基礎屬性
        self.STR += random.randint(bonus.get('STR', {}).get('min', 0), bonus.get('STR', {}).get('max', 1))
        self.AGI += random.randint(bonus.get('AGI', {}).get('min', 0), bonus.get('AGI', {}).get('max', 1))
        self.VIT += random.randint(bonus.get('VIT', {}).get('min', 0), bonus.get('VIT', {}).get('max', 1))
        self.INT += random.randint(bonus.get('INT', {}).get('min', 0), bonus.get('INT', {}).get('max', 1))
        self.DEX += random.randint(bonus.get('DEX', {}).get('min', 0), bonus.get('DEX', {}).get('max', 1))
        self.LUK += random.randint(bonus.get('LUK', {}).get('min', 0), bonus.get('LUK', {}).get('max', 1))

        # 更新衍生屬性
        self.update_derived_stats()

    def take_damage(self, damage: int) -> bool:
        """受到傷害，回傳是否死亡"""
        self.HP -= damage
        if self.HP < 0:
            self.HP = 0

        return self.HP == 0

    def heal(self, amount: int):
        """恢復HP"""
        self.HP += amount
        if self.HP > self.max_HP:
            self.HP = self.max_HP

    def restore_mp(self, amount: int):
        """恢復MP"""
        self.MP += amount
        if self.MP > self.max_MP:
            self.MP = self.max_MP

    def restore_ap(self, amount: int):
        """恢復AP"""
        self.AP += amount
        if self.AP > self.max_AP:
            self.AP = self.max_AP

    def consume_ap(self, amount: int) -> bool:
        """消耗AP，回傳是否成功"""
        if self.AP >= amount:
            self.AP -= amount
            return True
        return False

    def consume_mp(self, amount: int) -> bool:
        """消耗MP，回傳是否成功"""
        if self.MP >= amount:
            self.MP -= amount
            return True
        return False

    def add_gold(self, amount: int):
        """增加金幣"""
        self.gold += amount

    def remove_gold(self, amount: int) -> bool:
        """扣除金幣，回傳是否成功"""
        if self.gold >= amount:
            self.gold -= amount
            return True
        return False

    def to_dict(self) -> Dict:
        """轉換為字典格式（用於儲存資料庫）"""
        return {
            'player_id': self.player_id,
            'group_id': self.group_id,
            'name': self.name,
            'trait': self.trait,
            'job_id': self.job_id,
            'level': self.level,
            'exp': self.exp,
            'HP': self.HP,
            'max_HP': self.max_HP,
            'MP': self.MP,
            'max_MP': self.max_MP,
            'AP': self.AP,
            'max_AP': self.max_AP,
            'STR': self.STR,
            'AGI': self.AGI,
            'VIT': self.VIT,
            'INT': self.INT,
            'DEX': self.DEX,
            'LUK': self.LUK,
            'ATK': self.ATK,
            'DEF': self.DEF,
            'MATK': self.MATK,
            'MDEF': self.MDEF,
            'FLEE': self.FLEE,
            'CRIT': self.CRIT,
            'ASPD': self.ASPD,
            'gold': self.gold,
            'current_village_id': self.current_village_id,
            'death_count': self.death_count
        }

    def get_status_message(self) -> str:
        """取得狀態訊息"""
        job_data = data_loader.get_job_by_id(self.job_id)
        job_name = job_data['name'] if job_data else '未知'
        village_data = data_loader.get_village_by_id(self.current_village_id)
        village_name = village_data['name'] if village_data else '未知'

        exp_needed = self.get_exp_needed()

        return f"""
【角色狀態】
名稱：{self.name}
職業：{job_name}
等級：Lv.{self.level}
經驗：{self.exp}/{exp_needed}
特質：{self.trait}

【血量/魔力/行動力】
HP：{self.HP}/{self.max_HP}
MP：{self.MP}/{self.max_MP}
AP：{self.AP}/{self.max_AP}

【基礎屬性】
STR：{self.STR} | AGI：{self.AGI} | VIT：{self.VIT}
INT：{self.INT} | DEX：{self.DEX} | LUK：{self.LUK}

【戰鬥屬性】
ATK：{self.ATK:.1f} | DEF：{self.DEF:.1f}
MATK：{self.MATK:.1f} | MDEF：{self.MDEF:.1f}
FLEE：{self.FLEE:.1f} | CRIT：{self.CRIT:.1f}
ASPD：{self.ASPD:.1f}

【其他】
金幣：{self.gold}
所在村莊：{village_name}
死亡次數：{self.death_count}
"""
