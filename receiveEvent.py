import time
import random
from command import Command

LAST_RESPONSE_TIME = {}


def process_events(client):
    events = client.fetchMyEvents()
    MOYASHI = True
    try:
        while MOYASHI:
            events = client.fetchMyEvents(syncToken=events.syncToken)
            for e in events.events:
                if e.type == 8:  # おぷの情報がかわったよー
                    print(events)
                    continue
                if e.type == 11 and is_allowed_to_respond(e.payload.notifiedUpdateSquareMember.squareChatMid):  # change member profile Event
                    square_event = e.payload.notifiedUpdateSquareMember
                    square_chat_mid = square_event.squareChatMid
                    square_member_mid = square_event.squareMemberMid
                    square_member = square_event.squareMember
                    display_name = square_member.displayName
                    profile_image_obs_hash = square_member.profileImageObsHash
                    able_to_receive_message = square_member.ableToReceiveMessage
                    membership_state = square_member.membershipState
                    role = square_member.role
                    revision = square_member.revision
                    preference = square_member.preference
                    favorite_timestamp = preference.favoriteTimestamp
                    noti_for_new_join_request = preference.notiForNewJoinRequest
                    join_message = square_member.joinMessage

                    message = (
                        f"メンバー情報が更新されました:\n"
                        f"表示名: {display_name}\n"
                        f"ユーザーID:{square_member_mid}\n",
                        f"プロフィール画像ハッシュ: {profile_image_obs_hash}\n"
                        f"メッセージ受信可能: {'はい' if able_to_receive_message else 'いいえ'}\n"
                        f"メンバーシップ状態: {membership_state}\n"
                        f"役割: {role}\n"
                        f"リビジョン: {revision}\n"
                        f"お気に入りタイムスタンプ: {favorite_timestamp}\n"
                        f"新しい参加リクエストの通知: {'はい' if noti_for_new_join_request else 'いいえ'}\n"
                        f"参加メッセージ: {join_message if join_message else 'なし'}\n"
                    )
                    client.sendSquareMessage(square_chat_mid, append_random_emoji(message))
                    continue
                if e.type == 12:  # rog message
                    print(events)
                    continue
                if e.type == 13:  # ??
                    continue
                if e.type == 22 and is_allowed_to_respond(e.payload.notifiedUpdateSquareChatStatus.squareChatMid):  # join And Leave Event
                    squareChatMid = e.payload.notifiedUpdateSquareChatStatus.squareChatMid
                    print(e)
                    client.sendSquareMessage(squareChatMid, append_random_emoji("ようこそ\n"))
                    continue
                if e.type == 14:  # change member profile Event
                    print(events)
                    continue
                if e.type == 29:  # chat Message Event
                    msg = e.payload.notificationMessage.squareMessage.message
                    to = msg.to
                    text = msg.text
                    if text and is_allowed_to_respond(to):
                        command_response = Command(client=client, text=text, messageObj=msg,sync_token=events.syncToken)
                        if command_response.response:
                            if isinstance(command_response.response, str):
                                client.sendSquareMessage(to, command_response.response)
                            elif isinstance(command_response.response, list):
                                for message in command_response.response:
                                    client.sendSquareMessage(to, message)
                                    time.sleep(random.uniform(1.2, 1.7))
                            else:
                                pass
                    continue
                if e.type == 36:  # Note Event add and delete
                    # TODO: optype36はSquareMidは返すのにSquareChatmidは返さないため、sendSquareMessageができない
                    payload = e.payload
                    if payload.notifiedUpdateSquareNoteStatus:
                        note_status = payload.notifiedUpdateSquareNoteStatus.noteStatus
                        #ノートを追加、削除の判別をどうするか、現在のノート数を取得してメモリに置いておく予定
                        pass
                    continue
                else:
                    print(f"\nOperationType:{e.type}")
                    print(f"OperationData:{e}")
    except KeyboardInterrupt:
        MOYASHI = False
        print("イベント取得を停止しました")
        client.is_login = False
        print("アカウントからログアウトしました")
        return


def append_random_emoji(message: str) -> str:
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


def is_allowed_to_respond(to) -> bool:
    current_time = time.time()
    if to in LAST_RESPONSE_TIME:
        if current_time - LAST_RESPONSE_TIME[to] < 3:
            return False
    LAST_RESPONSE_TIME[to] = current_time
    return True