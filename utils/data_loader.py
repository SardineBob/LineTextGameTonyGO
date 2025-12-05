"""
資料載入器 - 載入 JSON 遊戲資料
"""
import json
import os
from pathlib import Path
from typing import Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = os.path.join(BASE_DIR, 'data')


class DataLoader:
    """遊戲資料載入器"""

    def __init__(self):
        self._cache = {}

    def load_json(self, filename: str) -> Dict:
        """載入 JSON 檔案"""
        if filename in self._cache:
            return self._cache[filename]

        file_path = os.path.join(DATA_DIR, filename)

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self._cache[filename] = data
                return data
        except FileNotFoundError:
            print(f"警告：找不到檔案 {file_path}")
            return {}
        except json.JSONDecodeError as e:
            print(f"錯誤：無法解析 JSON 檔案 {file_path}: {e}")
            return {}

    def get_formula(self) -> Dict:
        """取得公式資料"""
        return self.load_json('formula.json')

    def get_jobs(self) -> List[Dict]:
        """取得職業資料"""
        data = self.load_json('job.json')
        return data.get('jobs', [])

    def get_job_by_id(self, job_id: str) -> Optional[Dict]:
        """根據ID取得職業資料"""
        jobs = self.get_jobs()
        for job in jobs:
            if job['id'] == job_id:
                return job
        return None

    def get_job_missions(self) -> List[Dict]:
        """取得轉職任務資料"""
        data = self.load_json('job-mission.json')
        return data.get('job_missions', [])

    def get_skills(self) -> List[Dict]:
        """取得技能資料"""
        data = self.load_json('skill.json')
        return data.get('skills', [])

    def get_skill_by_id(self, skill_id: str) -> Optional[Dict]:
        """根據ID取得技能資料"""
        skills = self.get_skills()
        for skill in skills:
            if skill['id'] == skill_id:
                return skill
        return None

    def get_items(self) -> List[Dict]:
        """取得道具資料"""
        data = self.load_json('item.json')
        return data.get('items', [])

    def get_item_by_id(self, item_id: str) -> Optional[Dict]:
        """根據ID取得道具資料"""
        items = self.get_items()
        for item in items:
            if item['id'] == item_id:
                return item
        return None

    def get_monsters(self) -> List[Dict]:
        """取得怪物資料"""
        data = self.load_json('monster.json')
        return data.get('monsters', [])

    def get_monster_by_id(self, monster_id: str) -> Optional[Dict]:
        """根據ID取得怪物資料"""
        monsters = self.get_monsters()
        for monster in monsters:
            if monster['id'] == monster_id:
                return monster
        return None

    def get_villages(self) -> List[Dict]:
        """取得村莊資料"""
        data = self.load_json('village.json')
        return data.get('villages', [])

    def get_village_by_id(self, village_id: str) -> Optional[Dict]:
        """根據ID取得村莊資料"""
        villages = self.get_villages()
        for village in villages:
            if village['id'] == village_id:
                return village
        return None

    def get_works(self) -> List[Dict]:
        """取得工作資料"""
        data = self.load_json('work.json')
        return data.get('works', [])

    def get_explores(self) -> List[Dict]:
        """取得探索資料"""
        data = self.load_json('explore.json')
        return data.get('explores', [])

    def get_trains(self) -> List[Dict]:
        """取得訓練資料"""
        data = self.load_json('train.json')
        return data.get('trains', [])

    def get_stores(self) -> List[Dict]:
        """取得商店資料"""
        data = self.load_json('store.json')
        return data.get('stores', [])

    def get_main_missions(self) -> List[Dict]:
        """取得主線任務資料"""
        data = self.load_json('main-mission.json')
        return data.get('main_missions', [])


# 建立全域實例
data_loader = DataLoader()
