import random
from permission import get_permission_string
import requests
import json
import time

HELP = """使い方

help
>> これ
test
>> 動作確認
権限
>> 権限確認
pid
>> squareChatMid
sid
>> squareMid
me
>> squareMemberMid
invite
>> 招待URLをだします
un:num
>> num回分メッセージを削除
join:ticket
>> おぷに参加"""

class Command:
    def __init__(self, client: object, text: str, messageObj: object = None, sync_token=None) -> str:
        self.msg = messageObj
        self.text = text
        self.response = None
        if self.msg.contentType == 0 and not self.msg.hasContent:
            if self.text_format(text, "test") or text in ["テスト", "てすと", "動作確認"]:
                self.response = self.format_response("動いてるよ")
            elif self.text_format(text, "help") or text in ["へるぷ", "ヘルプ"]:
                self.response = self.format_response(HELP)
            elif text in ["権限", "けんげん"]:
                self.response = self.format_response(get_permission_string(self.msg._from + "\n"))
            elif self.text_format(text, "pid"):
                self.response = self.format_response("squareChatMid:" + self.msg.to + "\n")
            elif self.text_format(text, "sid"):
                self.response = self.format_response("squareMid:" + client.getSquareChat(self.msg.to).val_1.val_2 + "\n")
            elif self.text_format(text, "me"):
                self.response = self.format_response("squareMemberMid:" + self.msg._from + "\n")
            elif self.text_format(text, "invite"):
                sid = client.getSquareChat(self.msg.to).val_1.val_2
                url = client.getSquare(sid).square.invitationURL
                result = shorten_url(url)
                self.response = self.append_random_emoji(result)
            elif self.text == "debug":
                continuationToken = client.fetchSquareChatEvents(self.msg.to, limit=1).syncToken
                print(client.getJoinedSquareChats(continuationToken=continuationToken, limit=10))
            elif self.text.startswith("join:"):
                t = True
                if t:
                    sqmid = client.findSquareByInvitationTicket(self.text.split(":")[1]).square.mid
                    client.joinSquare(sqmid, "もやしbot")
                    client.sendSquareMessage(self.msg.to, self.format_response("もやしbotとして参加しました"))
                    self.response = False
                    print("ok")
                else:
                    self.response = self.format_response("許可されていない操作")
                    print("ok")
            elif text.startswith("get"):
                print(messageObj)
                self.response = False
            elif text.startswith("note-delete"):
                self.response = False
                ct = 0
                result = 0
                num = 0
                sync_token = None
                while True:
                    try:
                        events_response = client.fetchSquareChatEvents(self.msg.to, syncToken=sync_token, limit=100)
                        if events_response and events_response.events:
                            for event in events_response.events:
                                num += 1
                                message = event.payload.receiveMessage.squareMessage.message if event.payload.receiveMessage and event.payload.receiveMessage.squareMessage else None
                                if message and message.hasContent:
                                    client.destroySquareMessage(self.msg.to, message.id, None)
                                    ct += 1
                                    result += 1
                            if ct > 0:
                                print(f"削除済み:{ct}")
                                if ct >= 100:
                                    ct = 0
                                    client.sendSquareMessage(self.msg.to, self.format_response(f"{result}件のメッセージを削除しました"))
                        else:
                            if sync_token is None:
                                print("イベントが見つかりませんでした。")
                                break
                    except Exception as e:
                        print(f"エラーが発生しました: {e}")
                        break
            elif text.startswith("un:"):
                try:
                    count_to_delete = int(text.split(":")[1])
                    if count_to_delete > 50:
                        self.response = self.format_response("50件以上の削除は実行できません。")
                        return
                except (IndexError, ValueError):
                    self.response = self.format_response("無効なコマンド形式です。例: un:30")
                    return
                num = 0
                sync_token = None
                destroy_count = 0
                ct = 0
                while destroy_count < count_to_delete:
                    try:
                        events_response = client.fetchSquareChatEvents(self.msg.to, syncToken=sync_token, limit=7)
                        if events_response and events_response.events:
                            for event in events_response.events:
                                num += 1
                                message = event.payload.receiveMessage.squareMessage.message if event.payload.receiveMessage and event.payload.receiveMessage.squareMessage else None
                                if message and message.text:
                                    client.destroySquareMessage(self.msg.to, message.id, None)
                                    ct += 1
                                    destroy_count += 1
                                    if destroy_count >= count_to_delete:
                                        self.response = self.format_response(f"{count_to_delete}件のメッセージを削除しました。終了します。")
                                        break
                        else:
                            if sync_token is None:
                                print("イベントが見つかりませんでした。")
                                break
                    except Exception as e:
                        self.response = self.format_response(f"エラーが発生しました: {e}")
                        break
            else:
                self.response = False
        if self.msg.contentType == 0 and self.msg.hasContent:  # メッセージ内容あり
            self.response = False
        elif self.msg.contentType == 16:  # note share
            pass
        elif self.msg.contentType == 7:  # stamp
            self.response = self.format_response(f"<スタンプ情報>\nSTKVER:{self.msg.contentMetadata['STKVER']}\nSTKOPT:{self.msg.contentMetadata['STKOPT']}\nSTKID:{self.msg.contentMetadata['STKID']}\nSTKPKGID:{self.msg.contentMetadata['STKPKGID']}")
        else:
            self.response = False

    def format_response(self, message: str) -> str:
        return self.insert_empty(self.append_random_emoji(message))

    def text_format(self, input_text: str, target_text: str) -> bool:
        return input_text.lower() == target_text.lower()

    def insert_empty(self, text: str) -> str:
        return '‎'.join(text)

    def append_random_emoji(self, message: str) -> str:
        emojis = [
            "😊", "😂", "😍", "😎", "😢", "😡", "😱", "😴", "😇", "🤔", "🥳", "🤩", "😜", "😋", "😏", "😬", "🤯", "😵", "🤗", "😷",
            "😃", "😄", "😁", "😆", "😅", "🤣", "😌", "😉", "🙃", "😋", "😛", "😝", "😜", "🤪", "🤨", "🧐", "🤓", "😎", "🥸", "🤩",
            "🥳", "😏", "😒", "😞", "😔", "😟", "😕", "🙁", "☹️", "😣", "😖", "😫", "😩", "🥺", "😢", "😭", "😤", "😠", "😡", "🤬",
            "🤯", "😳", "🥵", "🥶", "😱", "😨", "😰", "😥", "😓", "🤗", "🤔", "🤭", "🤫", "🤥", "😶", "😐", "😑", "😬", "🙄", "😯",
            "😦", "😧", "😮", "😲", "🥱", "😴", "🤤", "😪", "😵", "🤐", "🥴", "🤢", "🤮", "🤧", "😷", "🤒", "🤕", "🤑", "🤠", "😈",
            "👿", "👹", "👺", "🤡", "💩", "👻", "💀", "☠️", "👽", "👾", "🤖", "🎃", "😺", "😸", "😹", "😻", "😼", "😽", "🙀", "😿",
            "😾", "🙈", "🙉", "🙊", "💋", "💌", "💘", "💝", "💖", "💗", "💓", "💞", "💕", "💟", "❣️", "💔", "❤️", "🧡", "💛", "💚",
            "💙", "💜", "🤎", "🖤", "🤍", "💯", "💢", "💥", "💫", "💦", "💨", "🕳️", "💣", "💬", "👁️‍🗨️", "🗨️", "🗯️", "💭", "💤"
        ]
        random_emoji = random.choice(emojis)
        return f"{message} [{random_emoji}]"

def shorten_url(url):
    api_url = "https://s.moyashi.xyz/shorten"
    headers = {'Content-Type': 'application/json'}
    data = {'url': url}

    response = requests.post(api_url,
                             headers=headers,
                             data=json.dumps(data)
                             )
    return response.json()['shortened_url']
