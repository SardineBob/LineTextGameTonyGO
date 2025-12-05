"""
道具與商店系統
"""
import random
from typing import Dict, List, Tuple, Optional
from utils.data_loader import data_loader
from game.character import Character
from database.db_manager import DatabaseManager


class ItemSystem:
    """道具系統"""

    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def use_item(self, character: Character, player_id: str, group_id: str, item_id: str) -> Tuple[bool, str]:
        """
        使用道具
        :return: (是否成功, 訊息)
        """
        # 檢查是否擁有道具
        items = self.db.get_player_items(player_id, group_id)
        has_item = False
        for item in items:
            if item['item_id'] == item_id and item['quantity'] > 0:
                has_item = True
                break

        if not has_item:
            return (False, "你沒有這個道具")

        # 取得道具資料
        item_data = data_loader.get_item_by_id(item_id)
        if not item_data:
            return (False, "道具資料錯誤")

        # 檢查是否可使用
        category = item_data.get('category')
        if category in ['材料', '任務道具']:
            return (False, "此道具無法使用")

        item_type = item_data.get('type')
        effects = item_data.get('effects', {})
        message = f"使用了【{item_data['name']}】\n"

        # 根據道具類型執行效果
        if item_type == 'heal':
            # 恢復類
            if 'HP_restore' in effects:
                hp = effects['HP_restore']
                character.heal(hp)
                message += f"HP +{hp}\n"

            if 'MP_restore' in effects:
                mp = effects['MP_restore']
                character.restore_mp(mp)
                message += f"MP +{mp}\n"

            if 'AP_restore' in effects:
                ap = effects['AP_restore']
                character.restore_ap(ap)
                message += f"AP +{ap}\n"

        elif item_type == 'exp':
            # 經驗值
            exp_gain = effects.get('EXP_gain', 0)
            leveled_up = character.add_exp(exp_gain)
            message += f"EXP +{exp_gain}\n"
            if leveled_up:
                message += f"恭喜！升級到 Lv.{character.level}！\n"

        elif item_type == 'buff':
            # 暫時增益（需要外部系統處理時效）
            message += "獲得暫時增益效果！\n"
            for stat in ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK']:
                if f'{stat}_temp' in effects:
                    value = effects[f'{stat}_temp']
                    message += f"{stat} +{value} (暫時)\n"

        elif item_type == 'permanent_stat':
            # 永久屬性提升
            for stat in ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK', 'HP', 'MP', 'AP']:
                if f'{stat}_permanent' in effects:
                    value = effects[f'{stat}_permanent']
                    if stat in ['HP', 'MP', 'AP']:
                        setattr(character, f'max_{stat}', getattr(character, f'max_{stat}') + value)
                    else:
                        setattr(character, stat, getattr(character, stat) + value)
                    message += f"{stat} +{value} (永久)\n"

            # 更新衍生屬性
            character.update_derived_stats()

        elif item_type == 'trait_change':
            # 特質轉換
            new_trait = effects.get('change_trait')
            if new_trait:
                old_trait = character.trait
                character.trait = new_trait
                character.update_derived_stats()
                message += f"特質從【{old_trait}】變更為【{new_trait}】！\n"

        else:
            return (False, "未知的道具類型")

        # 移除道具
        self.db.remove_item(player_id, group_id, item_id, 1)

        return (True, message)

    def get_item_info(self, item_id: str) -> Optional[str]:
        """取得道具詳細資訊"""
        item_data = data_loader.get_item_by_id(item_id)
        if not item_data:
            return None

        message = f"【{item_data['name']}】\n"
        message += f"分類：{item_data['category']}\n"
        message += f"稀有度：{item_data['rarity']}\n"
        message += f"說明：{item_data['description']}\n\n"

        # 價格
        price = item_data.get('price', {})
        if price.get('buy'):
            message += f"購買價格：{price['buy']} 金幣\n"
        if price.get('sell'):
            message += f"販售價格：{price['sell']} 金幣\n"

        # 效果
        effects = item_data.get('effects', {})
        if effects:
            message += "\n效果：\n"
            for key, value in effects.items():
                message += f"  {key}: {value}\n"

        return message

    def get_backpack(self, player_id: str, group_id: str) -> str:
        """取得背包清單"""
        items = self.db.get_player_items(player_id, group_id)

        if not items:
            return "背包是空的"

        # 按分類整理
        categories = {
            '消耗品': [],
            '材料': [],
            '任務道具': [],
            '裝備': []
        }

        for item in items:
            item_data = data_loader.get_item_by_id(item['item_id'])
            if item_data:
                category = item_data.get('category', '其他')
                if category not in categories:
                    categories[category] = []

                categories[category].append({
                    'name': item_data['name'],
                    'quantity': item['quantity'],
                    'rarity': item_data.get('rarity', '普通')
                })

        # 產生訊息
        message = "【背包】\n\n"
        for category, category_items in categories.items():
            if category_items:
                message += f"=== {category} ===\n"
                for item in category_items:
                    message += f"  {item['name']} x{item['quantity']} [{item['rarity']}]\n"
                message += "\n"

        return message


class StoreSystem:
    """商店系統"""

    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def get_store_items(self, village_id: str) -> Optional[Dict]:
        """取得商店商品列表"""
        stores = data_loader.get_stores()

        # 找到對應村莊的商店
        store_data = None
        for store in stores:
            if store['village_id'] == village_id:
                store_data = store
                break

        if not store_data:
            return None

        # 檢查是否有特殊進貨
        special_stock = store_data.get('special_stock', {})
        special_probability = special_stock.get('probability', 0)

        items = {
            'regular': store_data.get('regular_items', []),
            'special': []
        }

        # 有機率出現特殊商品
        if random.random() < special_probability:
            items['special'] = special_stock.get('items', [])

        return {
            'store_data': store_data,
            'items': items
        }

    def show_store(self, village_id: str) -> str:
        """顯示商店商品"""
        store_info = self.get_store_items(village_id)

        if not store_info:
            return "這個村莊沒有商店"

        store_data = store_info['store_data']
        message = f"【{store_data['village_name']} - {store_data['description']}】\n\n"

        # 一般商品
        message += "=== 一般商品 ===\n"
        for item_info in store_info['items']['regular']:
            item_data = data_loader.get_item_by_id(item_info['item_id'])
            if item_data:
                price = item_data.get('price', {}).get('buy', 0)
                message += f"{item_data['name']} - {price} 金幣\n"

        # 特殊商品
        if store_info['items']['special']:
            message += "\n=== 🌟 特殊進貨 ===\n"
            for item_info in store_info['items']['special']:
                item_data = data_loader.get_item_by_id(item_info['item_id'])
                if item_data:
                    price = item_data.get('price', {}).get('buy', 0)
                    stock = item_info.get('stock', 0)
                    message += f"{item_data['name']} - {price} 金幣 (限量 {stock})\n"

        message += "\n使用 /購買 <道具名稱> 來購買商品"
        return message

    def buy_item(self, character: Character, player_id: str, group_id: str,
                 item_name: str, quantity: int = 1) -> Tuple[bool, str]:
        """
        購買道具
        :return: (是否成功, 訊息)
        """
        # 找到道具
        items = data_loader.get_items()
        item_data = None
        for item in items:
            if item['name'] == item_name:
                item_data = item
                break

        if not item_data:
            return (False, "找不到此道具")

        # 檢查是否在當前村莊的商店有販售
        village_id = character.current_village_id
        store_info = self.get_store_items(village_id)

        if not store_info:
            return (False, "這個村莊沒有商店")

        # 檢查商品是否在商店中
        item_id = item_data['id']
        in_store = False

        for item_info in store_info['items']['regular']:
            if item_info['item_id'] == item_id:
                in_store = True
                break

        if not in_store:
            for item_info in store_info['items']['special']:
                if item_info['item_id'] == item_id:
                    in_store = True
                    break

        if not in_store:
            return (False, "商店沒有販售此道具")

        # 計算總價
        price = item_data.get('price', {}).get('buy')
        if price is None:
            return (False, "此道具無法購買")

        total_price = price * quantity

        # 檢查金幣
        if not character.remove_gold(total_price):
            return (False, f"金幣不足（需要 {total_price} 金幣）")

        # 增加道具
        self.db.add_item(player_id, group_id, item_id, quantity)

        message = f"購買成功！\n"
        message += f"獲得：{item_name} x{quantity}\n"
        message += f"花費：{total_price} 金幣\n"
        message += f"剩餘金幣：{character.gold}"

        return (True, message)

    def sell_item(self, character: Character, player_id: str, group_id: str,
                  item_name: str, quantity: int = 1) -> Tuple[bool, str]:
        """
        販售道具
        :return: (是否成功, 訊息)
        """
        # 找到道具
        items_data = data_loader.get_items()
        item_data = None
        for item in items_data:
            if item['name'] == item_name:
                item_data = item
                break

        if not item_data:
            return (False, "找不到此道具")

        item_id = item_data['id']

        # 檢查是否擁有道具
        player_items = self.db.get_player_items(player_id, group_id)
        has_quantity = 0
        for item in player_items:
            if item['item_id'] == item_id:
                has_quantity = item['quantity']
                break

        if has_quantity < quantity:
            return (False, f"道具數量不足（擁有 {has_quantity}，需要 {quantity}）")

        # 檢查是否可販售
        if item_data.get('cannot_sell'):
            return (False, "此道具無法販售")

        price = item_data.get('price', {}).get('sell')
        if price is None:
            return (False, "此道具無法販售")

        # 移除道具並增加金幣
        total_price = price * quantity
        self.db.remove_item(player_id, group_id, item_id, quantity)
        character.add_gold(total_price)

        message = f"販售成功！\n"
        message += f"販售：{item_name} x{quantity}\n"
        message += f"獲得：{total_price} 金幣\n"
        message += f"剩餘金幣：{character.gold}"

        return (True, message)
