"""
TonyGO! LINE Bot 主程式 (使用 LINE Bot SDK v3)
"""
from flask import Flask, request, abort
from linebot.v3.webhook import WebhookHandler
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.messaging import (
    Configuration,
    ApiClient,
    MessagingApi,
    ReplyMessageRequest,
    TextMessage
)
from linebot.v3.webhooks import MessageEvent, TextMessageContent
from config import Config
from line_game_bot.game_controller import GameController
from line_game_bot.state_manager import state_manager
from game.character import Character
from game.battle import Battle, Monster

app = Flask(__name__)
app.config.from_object(Config)

# 資料庫初始化請手動執行：python database/init_db.py
# 避免啟動時覆蓋玩家資料

# LINE Bot API v3 初始化
configuration = Configuration(access_token=Config.LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(Config.LINE_CHANNEL_SECRET)

# 遊戲控制器
game = GameController()


def reply_message(reply_token: str, text: str):
    """統一的訊息回覆函數"""
    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)
        line_bot_api.reply_message_with_http_info(
            ReplyMessageRequest(
                reply_token=reply_token,
                messages=[TextMessage(text=text)]
            )
        )


@app.route("/callback", methods=['POST'])
def callback():
    """LINE Bot Webhook 接收端點"""
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    app.logger.info("Request body: " + body)

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)

    return 'OK'


@handler.add(MessageEvent, message=TextMessageContent)
def handle_message(event):
    """處理文字訊息"""
    user_id = event.source.user_id
    text = event.message.text.strip()

    # 判斷訊息來源
    if hasattr(event.source, 'group_id'):
        group_id = event.source.group_id
    elif hasattr(event.source, 'room_id'):
        group_id = event.source.room_id
    else:
        # 私訊不處理
        reply_message(event.reply_token, "此遊戲僅支援群組遊玩")
        return

    # 處理創角流程
    if state_manager.is_in_character_creation(user_id, group_id):
        handle_character_creation(event, user_id, group_id, text)
        return

    # 處理戰鬥流程
    if state_manager.is_in_battle(user_id, group_id):
        handle_battle_action(event, user_id, group_id, text)
        return

    # 解析指令
    if not text.startswith('/'):
        return

    parts = text.split(maxsplit=1)
    command = parts[0].lower()
    args = parts[1] if len(parts) > 1 else ""

    # 執行指令
    try:
        response = None

        if command == '/開始':
            response = handle_start(user_id, group_id)
        elif command == '/狀態':
            response = game.handle_status(user_id, group_id)
        elif command == '/背包':
            response = game.handle_backpack(user_id, group_id)
        elif command == '/工作':
            response = game.handle_work(user_id, group_id)
        elif command == '/探索':
            response = handle_explore(user_id, group_id)
        elif command == '/檢視工作':
            response = game.handle_view_works(user_id, group_id)
        elif command == '/檢視探索':
            response = game.handle_view_explores(user_id, group_id)
        elif command == '/訓練':
            response = game.handle_train(user_id, group_id, args)
        elif command == '/戰鬥':
            response = handle_battle_start(user_id, group_id)
        elif command == '/商店':
            response = game.handle_store(user_id, group_id)
        elif command == '/購買':
            response = game.handle_buy(user_id, group_id, args)
        elif command == '/使用':
            response = game.handle_use_item(user_id, group_id, args)
        elif command == '/村莊':
            response = game.handle_villages(user_id, group_id)
        elif command == '/轉職':
            response = game.handle_transfer_job(user_id, group_id, args)
        elif command == '/技能':
            response = game.handle_skills(user_id, group_id)
        elif command == '/簽到':
            response = game.handle_checkin(user_id, group_id)
        elif command == '/幫助':
            response = game.handle_help()
        else:
            return  # 未知指令不回應

        if response:
            reply_message(event.reply_token, response)

    except Exception as e:
        app.logger.error(f"處理指令時發生錯誤：{e}")
        import traceback
        traceback.print_exc()
        reply_message(event.reply_token, f"發生錯誤：{str(e)}")


def handle_start(user_id: str, group_id: str) -> str:
    """處理開始指令"""
    # 檢查是否已有角色
    player_data = game.get_or_create_player(user_id, group_id)

    if player_data:
        return "你已經有角色了！使用 /狀態 查看角色資訊"

    # 開始創角流程
    state_manager.start_character_creation(user_id, group_id)
    return "歡迎來到 TonyGO!\n\n請輸入你的角色名字："


def handle_character_creation(event, user_id: str, group_id: str, text: str):
    """處理創角流程"""
    state = state_manager.get_character_creation_state(user_id, group_id)

    if state['step'] == 'name':
        # 設定名字
        state_manager.set_character_name(user_id, group_id, text)

        trait_message = "請選擇你的特質：\n\n"
        traits = ['勇氣', '友情', '愛心', '知識', '純真', '誠實', '希望', '光明', '溫柔']
        for i, trait in enumerate(traits, 1):
            trait_message += f"{i}. {trait}\n"
        trait_message += "\n請輸入編號 (1-9)："

        reply_message(event.reply_token, trait_message)

    elif state['step'] == 'trait':
        # 選擇特質
        traits = ['勇氣', '友情', '愛心', '知識', '純真', '誠實', '希望', '光明', '溫柔']

        try:
            choice = int(text)
            if 1 <= choice <= 9:
                trait = traits[choice - 1]
                state_manager.set_character_trait(user_id, group_id, trait)

                # 創建角色
                name = state['name']
                _, message = game.create_character(user_id, group_id, name, trait)

                # 清除創角狀態
                state_manager.clear_character_creation(user_id, group_id)

                reply_message(event.reply_token, message + "\n\n使用 /幫助 查看可用指令")
            else:
                reply_message(event.reply_token, "請輸入 1-9 的數字")
        except ValueError:
            reply_message(event.reply_token, "請輸入有效的數字 (1-9)")


def handle_explore(user_id: str, group_id: str) -> str:
    """處理探索"""
    message, has_monster, monster_id = game.handle_explore(user_id, group_id)

    if has_monster:
        # 開始戰鬥
        state_manager.start_battle(user_id, group_id, monster_id)
        battle_state = state_manager.get_battle_state(user_id, group_id)

        message += f"\n\n⚔️ 遭遇 {battle_state['monster_name']} (Lv.{battle_state['monster_level']})！"
        message += f"\nHP: {battle_state['monster_hp']}/{battle_state['monster_max_hp']}"
        message += "\n\n戰鬥開始！"
        message += "\n使用 /攻擊 進行普通攻擊"
        message += "\n使用 /技能 查看可用技能"
        message += "\n使用 /逃跑 嘗試逃離"

    return message


def handle_battle_start(user_id: str, group_id: str) -> str:
    """開始戰鬥"""
    message, monster_id = game.handle_battle(user_id, group_id)

    if monster_id:
        state_manager.start_battle(user_id, group_id, monster_id)

    return message


def handle_battle_action(event, user_id: str, group_id: str, text: str):
    """處理戰鬥中的行動"""
    parts = text.split(maxsplit=1)
    command = parts[0].lower()
    args = parts[1] if len(parts) > 1 else ""

    battle_state = state_manager.get_battle_state(user_id, group_id)
    if not battle_state:
        return

    # 取得玩家和怪物資料
    player_data = game.db.get_player(user_id, group_id)
    character = Character(player_data)

    monster_data = battle_state['monster_data']
    monster = Monster(monster_data)
    monster.HP = battle_state['monster_hp']

    # 建立戰鬥實例
    battle = Battle(character, monster=monster)

    action = None
    if command == '/攻擊':
        action = {'type': 'attack'}
    elif command == '/逃跑':
        action = {'type': 'escape'}
    elif command == '/技能':
        if not args:
            # 顯示技能列表
            response = game.handle_skills(user_id, group_id)
            reply_message(event.reply_token, response + "\n\n使用 /技能 <技能名稱> 來使用技能")
            return
        else:
            # 找到技能
            skills = game.skill_system.get_available_skills(user_id, group_id)
            skill_data = None
            for s in skills:
                if s['name'] == args:
                    skill_data = s
                    break

            if skill_data:
                action = {'type': 'skill', 'skill_id': skill_data['id']}
            else:
                reply_message(event.reply_token, f"你沒有此技能：{args}")
                return
    else:
        return  # 戰鬥中的其他指令不處理

    # 執行戰鬥回合
    is_end, battle_message = battle.execute_turn(action)

    # 更新怪物 HP
    state_manager.update_monster_hp(user_id, group_id, monster.HP)

    if is_end:
        # 戰鬥結束
        if character.HP <= 0:
            # 玩家死亡
            battle_message += "\n\n💀 你被擊敗了..."
            character.death_count += 1
            character.gold = int(character.gold * 0.7)
            character.HP = int(character.max_HP * 0.1)
        else:
            # 玩家勝利
            battle_message += "\n\n🎉 戰鬥勝利！"

            # 取得獎勵
            rewards = battle.get_battle_rewards()
            if rewards:
                battle_message += "\n\n【獲得獎勵】"
                battle_message += f"\n經驗值：{rewards['exp']}"
                battle_message += f"\n金幣：{rewards['gold']}"

                character.add_exp(rewards['exp'])
                character.add_gold(rewards['gold'])

                # 道具
                for item in rewards.get('items', []):
                    game.db.add_item(user_id, group_id, item['item_id'], item['quantity'])
                    battle_message += f"\n獲得道具：{item['item_name']} x{item['quantity']}"

                # 屬性獎勵
                for stat, value in rewards.get('stat_bonus', {}).items():
                    if stat in ['HP', 'MP', 'AP']:
                        setattr(character, f'max_{stat}', getattr(character, f'max_{stat}') + value)
                    else:
                        setattr(character, stat, getattr(character, stat) + value)
                    battle_message += f"\n{stat} +{value}"

                character.update_derived_stats()

        # 儲存角色
        game._save_character(user_id, group_id, character)

        # 結束戰鬥狀態
        state_manager.end_battle(user_id, group_id)

    reply_message(event.reply_token, battle_message)


@app.route("/")
def index():
    """首頁"""
    return "TonyGO! LINE Bot is running!"


if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=Config.DEBUG)
