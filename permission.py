import sqlite3

def init_db():
    conn = sqlite3.connect('permissions.db')
    c = conn.cursor()
    c.execute(
        '''
        CREATE TABLE IF NOT EXISTS user_permissions (
            square_chat_mid TEXT,
            user_id TEXT,
            permission_level INTEGER,
            PRIMARY KEY (square_chat_mid, user_id)
        )
        '''
    )
    conn.commit()
    conn.close()

def get_user_permission_level(square_chat_mid, user_id):
    conn = sqlite3.connect('permissions.db')
    c = conn.cursor()
    c.execute(
        'SELECT permission_level FROM user_permissions WHERE square_chat_mid = ? AND user_id = ?',
        (square_chat_mid, user_id)
    )
    result = c.fetchone()
    conn.close()
    if result:
        return result[0]
    else:
        return None

def get_permission_string(permission_level):
    permission_strings = {
        5: "開発者",
        4: "最高権限者",
        3: "通常権限者",
        2: "個別権限",
        1: "非権限",
        0: "ホワイトリスト",
        -1: "ブラックリスト"
    }
    return permission_strings.get(permission_level, "不明な権限")

init_db()