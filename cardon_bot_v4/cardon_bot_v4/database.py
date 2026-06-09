import sqlite3
from datetime import datetime

DB = "orders.db"

# ──────────────────────────────────────────────
# Инициализация
# ──────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect(DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER,
            username    TEXT,
            lang        TEXT,
            route_from  TEXT,
            route_to    TEXT,
            date        TEXT,
            time        TEXT,
            passengers  TEXT,
            animals     TEXT,
            pickup      TEXT,
            phone       TEXT,
            status      TEXT DEFAULT 'новый',
            worker_id   INTEGER,
            created_at  TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id    INTEGER PRIMARY KEY,
            username   TEXT,
            first_name TEXT,
            lang       TEXT,
            created_at TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS roles (
            user_id    INTEGER PRIMARY KEY,
            role       TEXT,
            given_by   INTEGER,
            given_at   TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS broadcasts (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            text       TEXT,
            sent_by    INTEGER,
            sent_at    TEXT,
            recipients INTEGER
        )
    """)
    conn.commit()
    conn.close()

# ──────────────────────────────────────────────
# Пользователи
# ──────────────────────────────────────────────
def upsert_user(user_id, username, first_name, lang):
    conn = sqlite3.connect(DB)
    conn.execute("""
        INSERT INTO users (user_id, username, first_name, lang, created_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET username=excluded.username,
            first_name=excluded.first_name, lang=excluded.lang
    """, (user_id, username, first_name, lang, datetime.now().strftime("%d.%m.%Y %H:%M")))
    conn.commit()
    conn.close()

def get_all_user_ids():
    conn = sqlite3.connect(DB)
    rows = conn.execute("SELECT user_id FROM users").fetchall()
    conn.close()
    return [r[0] for r in rows]

def get_user_count():
    conn = sqlite3.connect(DB)
    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    conn.close()
    return count

# ──────────────────────────────────────────────
# Роли
# ──────────────────────────────────────────────
def get_role(user_id):
    conn = sqlite3.connect(DB)
    row = conn.execute("SELECT role FROM roles WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    return row[0] if row else None

def set_role(user_id, role, given_by):
    conn = sqlite3.connect(DB)
    conn.execute("""
        INSERT INTO roles (user_id, role, given_by, given_at)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET role=excluded.role,
            given_by=excluded.given_by, given_at=excluded.given_at
    """, (user_id, role, given_by, datetime.now().strftime("%d.%m.%Y %H:%M")))
    conn.commit()
    conn.close()

def remove_role(user_id):
    conn = sqlite3.connect(DB)
    conn.execute("DELETE FROM roles WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()

def get_all_roles():
    conn = sqlite3.connect(DB)
    rows = conn.execute("""
        SELECT r.user_id, r.role, u.username, u.first_name, r.given_at
        FROM roles r LEFT JOIN users u ON r.user_id = u.user_id
    """).fetchall()
    conn.close()
    return rows

# ──────────────────────────────────────────────
# Заказы
# ──────────────────────────────────────────────
def save_order(data):
    conn = sqlite3.connect(DB)
    cur = conn.execute("""
        INSERT INTO orders
            (user_id, username, lang, route_from, route_to, date, time,
             passengers, animals, pickup, phone, created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        data["user_id"], data["username"], data.get("lang", "en"),
        data["route_from"], data["route_to"],
        data["date"], data["time"],
        data["passengers"], data["animals"],
        data["pickup"], data["phone"],
        datetime.now().strftime("%d.%m.%Y %H:%M")
    ))
    oid = cur.lastrowid
    conn.commit()
    conn.close()
    return oid

def get_order(order_id):
    conn = sqlite3.connect(DB)
    row = conn.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
    conn.close()
    return row

def get_all_orders(limit=50):
    conn = sqlite3.connect(DB)
    rows = conn.execute(
        "SELECT * FROM orders ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return rows

def get_orders_by_worker(worker_id):
    conn = sqlite3.connect(DB)
    rows = conn.execute(
        "SELECT * FROM orders WHERE worker_id=? AND status='принят' ORDER BY id DESC",
        (worker_id,)
    ).fetchall()
    conn.close()
    return rows

def get_new_orders():
    conn = sqlite3.connect(DB)
    rows = conn.execute(
        "SELECT * FROM orders WHERE status='новый' ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows

def update_order_status(order_id, status, worker_id=None):
    conn = sqlite3.connect(DB)
    if worker_id is not None:
        conn.execute(
            "UPDATE orders SET status=?, worker_id=? WHERE id=?",
            (status, worker_id, order_id)
        )
    else:
        conn.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
    conn.commit()
    conn.close()

def clear_orders():
    conn = sqlite3.connect(DB)
    conn.execute("DELETE FROM orders")
    conn.execute("DELETE FROM sqlite_sequence WHERE name='orders'")
    conn.commit()
    conn.close()

def get_stats():
    conn = sqlite3.connect(DB)
    total   = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    new_    = conn.execute("SELECT COUNT(*) FROM orders WHERE status='новый'").fetchone()[0]
    taken   = conn.execute("SELECT COUNT(*) FROM orders WHERE status='принят'").fetchone()[0]
    done    = conn.execute("SELECT COUNT(*) FROM orders WHERE status='выполнен'").fetchone()[0]
    cancelled = conn.execute("SELECT COUNT(*) FROM orders WHERE status='отменён'").fetchone()[0]
    users   = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    conn.close()
    return dict(total=total, new=new_, taken=taken, done=done, cancelled=cancelled, users=users)

# ──────────────────────────────────────────────
# Рассылки
# ──────────────────────────────────────────────
def save_broadcast(text, sent_by, recipients):
    conn = sqlite3.connect(DB)
    conn.execute(
        "INSERT INTO broadcasts (text, sent_by, sent_at, recipients) VALUES (?,?,?,?)",
        (text, sent_by, datetime.now().strftime("%d.%m.%Y %H:%M"), recipients)
    )
    conn.commit()
    conn.close()

def get_broadcasts(limit=10):
    conn = sqlite3.connect(DB)
    rows = conn.execute(
        "SELECT * FROM broadcasts ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return rows
