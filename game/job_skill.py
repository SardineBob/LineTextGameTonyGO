"""
職業與技能系統
"""
from typing import Dict, List, Tuple, Optional
from utils.data_loader import data_loader
from game.character import Character
from database.db_manager import DatabaseManager


class JobSystem:
    """職業系統"""

    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def can_transfer(self, character: Character) -> Tuple[bool, List[Dict], str]:
        """
        檢查是否可以轉職
        :return: (是否可轉職, 可轉職列表, 訊息)
        """
        current_job = data_loader.get_job_by_id(character.job_id)
        if not current_job:
            return (False, [], "職業資料錯誤")

        next_jobs = current_job.get('next_jobs', [])
        if not next_jobs:
            return (False, [], "已經是最終職業，無法繼續轉職")

        # 檢查每個可轉職的職業
        available_jobs = []
        for job_id in next_jobs:
            job_data = data_loader.get_job_by_id(job_id)
            if not job_data:
                continue

            # 檢查轉職條件
            condition = job_data.get('transfer_condition', {})
            can_transfer = True
            missing_requirements = []

            # 檢查等級
            if 'level' in condition and character.level < condition['level']:
                can_transfer = False
                missing_requirements.append(f"等級需達到 {condition['level']}")

            # 檢查屬性
            for stat in ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK']:
                if stat in condition and getattr(character, stat) < condition[stat]:
                    can_transfer = False
                    missing_requirements.append(f"{stat} 需達到 {condition[stat]}")

            available_jobs.append({
                'job': job_data,
                'can_transfer': can_transfer,
                'missing_requirements': missing_requirements
            })

        if not available_jobs:
            return (False, [], "沒有可轉職的職業")

        # 產生訊息
        message = f"【當前職業】{current_job['name']}\n\n"
        message += "【可轉職業】\n"

        for job_info in available_jobs:
            job = job_info['job']
            message += f"\n{job['name']} ({job['description']})\n"

            if job_info['can_transfer']:
                message += "✅ 可以轉職\n"
            else:
                message += "❌ 條件不足：\n"
                for req in job_info['missing_requirements']:
                    message += f"  - {req}\n"

        return (len([j for j in available_jobs if j['can_transfer']]) > 0, available_jobs, message)

    def transfer_job(self, character: Character, job_name: str) -> Tuple[bool, str, Optional[Dict]]:
        """
        轉職
        :return: (是否成功, 訊息, 轉職任務資料)
        """
        # 找到職業
        jobs = data_loader.get_jobs()
        target_job = None
        for job in jobs:
            if job['name'] == job_name:
                target_job = job
                break

        if not target_job:
            return (False, "找不到此職業", None)

        # 檢查是否在可轉職列表中
        current_job = data_loader.get_job_by_id(character.job_id)
        if target_job['id'] not in current_job.get('next_jobs', []):
            return (False, "無法轉職到此職業", None)

        # 檢查條件
        condition = target_job.get('transfer_condition', {})

        if 'level' in condition and character.level < condition['level']:
            return (False, f"等級不足（需要 Lv.{condition['level']}）", None)

        for stat in ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK']:
            if stat in condition and getattr(character, stat) < condition[stat]:
                return (False, f"{stat} 不足（需要 {condition[stat]}）", None)

        # 檢查是否有轉職任務
        mission_id = target_job.get('transfer_mission_id')
        if mission_id:
            # 需要完成轉職任務
            job_missions = data_loader.get_job_missions()
            mission_data = None
            for mission in job_missions:
                if mission['id'] == mission_id:
                    mission_data = mission
                    break

            if mission_data:
                message = f"轉職到【{job_name}】需要完成轉職任務：\n"
                message += f"{mission_data['name']}\n"
                message += f"{mission_data['description']}"
                return (True, message, mission_data)

        # 直接轉職（無任務）
        character.job_id = target_job['id']
        character.update_derived_stats()

        message = f"成功轉職為【{job_name}】！\n"
        message += f"{target_job['description']}"

        return (True, message, None)


class SkillSystem:
    """技能系統"""

    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def check_unlock_skills(self, character: Character, player_id: str, group_id: str) -> List[str]:
        """
        檢查並解鎖符合條件的技能
        :return: 新解鎖的技能ID列表
        """
        all_skills = data_loader.get_skills()
        unlocked_skills = self.db.get_player_skills(player_id, group_id)
        new_unlocked = []

        for skill in all_skills:
            skill_id = skill['id']

            # 已解鎖則跳過
            if skill_id in unlocked_skills:
                continue

            # 檢查解鎖條件
            conditions = skill.get('unlock_conditions', {})

            # 檢查職業
            job_ids = conditions.get('job_ids', [])
            if job_ids and character.job_id not in job_ids:
                continue

            # 檢查等級
            required_level = conditions.get('level', 0)
            if character.level < required_level:
                continue

            # 檢查屬性
            requirements_met = True
            for stat in ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK']:
                if stat in conditions and getattr(character, stat) < conditions[stat]:
                    requirements_met = False
                    break

            if requirements_met:
                # 解鎖技能
                self.db.unlock_skill(player_id, group_id, skill_id)
                new_unlocked.append(skill_id)

        return new_unlocked

    def get_available_skills(self, player_id: str, group_id: str) -> List[Dict]:
        """取得已解鎖的技能列表"""
        skill_ids = self.db.get_player_skills(player_id, group_id)
        skills = []

        for skill_id in skill_ids:
            skill_data = data_loader.get_skill_by_id(skill_id)
            if skill_data:
                skills.append(skill_data)

        return skills

    def show_skills(self, player_id: str, group_id: str) -> str:
        """顯示技能列表"""
        skills = self.get_available_skills(player_id, group_id)

        if not skills:
            return "尚未解鎖任何技能"

        message = "【已解鎖技能】\n\n"

        for skill in skills:
            message += f"【{skill['name']}】\n"
            message += f"類型：{skill['type']}\n"
            message += f"消耗：{skill['mp_cost']} MP\n"
            message += f"冷卻：{skill['cooldown']} 回合\n"
            message += f"說明：{skill['description']}\n\n"

        return message
