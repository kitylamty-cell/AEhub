import os
import sqlite3
from flask import Flask, jsonify, render_template, request, send_from_directory

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "ae_catalog.db")
PLUGINS_DIR = os.path.join(BASE_DIR, "plugins")

os.makedirs(PLUGINS_DIR, exist_ok=True)

SEED_PLUGINS = [
    (
        "StarrShake Pro v2.4",
        "Камера и движение",
        ".jsx",
        "AE CC 2020 – 2026",
        "12 КБ",
        "4.9",
        1420,
        "starr_shake_pro.jsx",
        "Процедурный шейк камеры с удобными регуляторами частоты и амплитуды на базе wiggle().",
        "1. Скачайте файл starr_shake_pro.jsx.\n2. В After Effects откройте File → Scripts → Run Script File...\n3. Выделите слой и запустите скрипт."
    ),
    (
        "GlowHorizon FX v1.8",
        "Свет и глоу",
        ".jsx",
        "AE CC 2019 – 2026",
        "14 КБ",
        "5.0",
        2180,
        "glow_horizon_fx.jsx",
        "Мягкое многопроходное оптическое свечение в три каскада радиуса для титров и графики.",
        "1. Скачайте файл glow_horizon_fx.jsx.\n2. Выделите нужный слой в композиции.\n3. Запустите скрипт через File → Scripts → Run Script File..."
    ),
    (
        "VelocityFlow Curves v3.0",
        "Анимация и графики",
        ".jsx",
        "AE CC 2018 – 2026",
        "10 КБ",
        "4.9",
        3050,
        "velocity_flow_curves.jsx",
        "Мгновенное сглаживание ключевых кадров (Influence 82%) для плавных переходов и эдитов.",
        "1. Выделите ключевые кадры на таймлайне.\n2. Запустите velocity_flow_curves.jsx.\n3. Кривые скорости выровняются автоматически."
    ),
    (
        "AutoNull Rig v1.5",
        "Утилиты и риггинг",
        ".jsx",
        "AE CC 2018 – 2026",
        "9 КБ",
        "4.9",
        2640,
        "null_rig_auto.jsx",
        "Создание общего мастер-контроллера CTRL_Master_Null и привязка всех выделенных слоёв.",
        "1. Выделите группу слоёв в композиции.\n2. Запустите null_rig_auto.jsx.\n3. Управляйте слоями через CTRL_Master_Null."
    )
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS plugins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            format_ext TEXT NOT NULL,
            ae_version TEXT NOT NULL,
            file_size TEXT NOT NULL,
            rating TEXT NOT NULL,
            downloads INTEGER NOT NULL DEFAULT 0,
            filename TEXT NOT NULL,
            description TEXT NOT NULL,
            install_guide TEXT NOT NULL
        )
        """
    )
    if conn.execute("SELECT COUNT(*) AS cnt FROM plugins").fetchone()["cnt"] == 0:
        conn.executemany(
            """
            INSERT INTO plugins (
                title, category, format_ext, ae_version, file_size,
                rating, downloads, filename, description, install_guide
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            SEED_PLUGINS,
        )
    conn.commit()
    conn.close()


init_db()


@app.route("/")
def index():
    conn = get_db()
    rows = conn.execute("SELECT * FROM plugins ORDER BY id ASC").fetchall()
    conn.close()
    return render_template("index.html", plugins=[dict(r) for r in rows])


@app.route("/api/plugins", methods=["GET", "POST"])
def api_plugins():
    if request.method == "GET":
        conn = get_db()
        rows = conn.execute("SELECT * FROM plugins ORDER BY id DESC").fetchall()
        conn.close()
        return jsonify([dict(r) for r in rows])

    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    category = str(data.get("category", "Утилиты и риггинг")).strip()
    ae_version = str(data.get("ae_version", "AE CC 2020 – 2026")).strip()
    description = str(data.get("description", "")).strip()
    script_code = str(data.get("script_code", "")).strip()

    if not title or not description:
        return jsonify({"error": "Укажите название и описание"}), 400

    slug = "".join(c.lower() if c.isalnum() else "_" for c in title).strip("_") or "script_item"
    filename = f"{slug}.jsx"
    fpath = os.path.join(PLUGINS_DIR, filename)
    code = script_code or f'// {title}\nalert("Запущен скрипт: {title}");\n'
    with open(fpath, "w", encoding="utf-8") as f:
        f.write(code)

    size_kb = max(1, round(os.path.getsize(fpath) / 1024))
    guide = "1. Скачайте .jsx файл.\n2. Откройте File → Scripts → Run Script File... в After Effects."

    conn = get_db()
    cur = conn.execute(
        """
        INSERT INTO plugins (
            title, category, format_ext, ae_version, file_size,
            rating, downloads, filename, description, install_guide
        ) VALUES (?, ?, '.jsx', ?, ?, '5.0', 0, ?, ?, ?)
        """,
        (title, category, ae_version, f"{size_kb} КБ", filename, description, guide),
    )
    new_id = cur.lastrowid
    conn.commit()
    row = conn.execute("SELECT * FROM plugins WHERE id = ?", (new_id,)).fetchone()
    conn.close()
    return jsonify(dict(row)), 201


@app.route("/download/<int:plugin_id>")
def download_plugin(plugin_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM plugins WHERE id = ?", (plugin_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Файл не найден"}), 404
    conn.execute("UPDATE plugins SET downloads = downloads + 1 WHERE id = ?", (plugin_id,))
    conn.commit()
    filename = os.path.basename(row["filename"])
    conn.close()
    return send_from_directory(PLUGINS_DIR, filename, as_attachment=True)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
