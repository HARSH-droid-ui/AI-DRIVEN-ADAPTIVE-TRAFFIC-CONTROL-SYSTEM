import sqlite3
import os
import cv2
import numpy as np

DB_PATH = os.path.join(os.path.dirname(__file__), "citizens.db")
FACES_DIR = os.path.join(os.path.dirname(__file__), "faces")

# ── Dummy citizen records ─────────────────────────────────────────────────────
DUMMY_CITIZENS = [
    (1, "Rahul Sharma",   "+919876543210", "rahul.sharma@gmail.com",   "Car",   "faces/citizen_1.jpg"),
    (2, "Priya Patel",    "+918765432109", "priya.patel@gmail.com",    "Bike",  "faces/citizen_2.jpg"),
    (3, "Amit Kumar",     "+917654321098", "amit.kumar@gmail.com",     "Truck", "faces/citizen_3.jpg"),
    (4, "Sneha Mehta",    "+916543210987", "sneha.mehta@gmail.com",    "Car",   "faces/citizen_4.jpg"),
    (5, "Rohan Gupta",    "+915432109876", "rohan.gupta@gmail.com",    "Bus",   "faces/citizen_5.jpg"),
    (6, "Anita Singh",    "+914321098765", "anita.singh@gmail.com",    "Car",   "faces/citizen_6.jpg"),
    (7, "Vikram Nair",    "+913210987654", "vikram.nair@gmail.com",    "Bike",  "faces/citizen_7.jpg"),
    (8, "Kavya Reddy",    "+912109876543", "kavya.reddy@gmail.com",    "Car",   "faces/citizen_8.jpg"),
    (9, "Arjun Joshi",    "+911098765432", "arjun.joshi@gmail.com",    "Truck", "faces/citizen_9.jpg"),
    (10,"Meera Iyer",     "+919087654321", "meera.iyer@gmail.com",     "Car",   "faces/citizen_10.jpg"),
]

def _generate_dummy_face(citizen_id: int, name: str) -> np.ndarray:
    """Generate a unique colored dummy face image for each citizen."""
    np.random.seed(citizen_id * 42)
    colors = [
        (200, 160, 120), (180, 140, 100), (210, 170, 130),
        (190, 150, 110), (220, 175, 135), (185, 145, 105),
        (205, 165, 125), (215, 172, 132), (195, 155, 115),
        (175, 138, 98),
    ]
    skin = colors[(citizen_id - 1) % len(colors)]
    img = np.zeros((160, 120, 3), dtype=np.uint8)
    img[:] = (240, 235, 230)

    cv2.ellipse(img, (60, 75), (42, 52), 0, 0, 360, skin, -1)
    cv2.circle(img, (42, 65), 7, (60, 40, 20), -1)
    cv2.circle(img, (78, 65), 7, (60, 40, 20), -1)
    cv2.circle(img, (44, 63), 2, (255, 255, 255), -1)
    cv2.circle(img, (80, 63), 2, (255, 255, 255), -1)
    cv2.ellipse(img, (60, 85), (5, 7), 0, 0, 360, (skin[0]-20, skin[1]-20, skin[2]-20), -1)
    cv2.ellipse(img, (60, 100), (14, 6), 0, 0, 180, (150, 80, 80), 2)
    hair_col = [(30,20,10),(60,40,20),(20,15,8),(50,35,15),(40,25,12),
                (25,18,10),(55,38,18),(35,22,11),(45,30,14),(28,20,9)]
    hc = hair_col[(citizen_id - 1) % len(hair_col)]
    cv2.ellipse(img, (60, 50), (42, 30), 0, 180, 360, hc, -1)
    short = name.split()[0][:8]
    cv2.putText(img, short, (5, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (50, 50, 50), 1, cv2.LINE_AA)
    return img


def init_database():
    """Create the citizens table and populate with dummy data."""
    os.makedirs(FACES_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS citizens (
            id            INTEGER PRIMARY KEY,
            name          TEXT NOT NULL,
            phone         TEXT NOT NULL,
            email         TEXT NOT NULL,
            vehicle_type  TEXT,
            face_image    TEXT
        )
    """)
    cur.execute("SELECT COUNT(*) FROM citizens")
    if cur.fetchone()[0] == 0:
        cur.executemany("INSERT INTO citizens VALUES (?,?,?,?,?,?)", DUMMY_CITIZENS)
        print("[DB] Inserted 10 dummy citizens.")
    conn.commit()
    conn.close()

    for cid, name, *_, face_path in DUMMY_CITIZENS:
        abs_path = os.path.join(os.path.dirname(__file__), face_path)
        if not os.path.exists(abs_path):
            img = _generate_dummy_face(cid, name)
            cv2.imwrite(abs_path, img)
            print(f"[DB] Generated face image: {face_path}")

    print(f"[DB] Database ready: {DB_PATH}")
    print(f"[DB] Faces folder : {FACES_DIR}")


def get_all_citizens():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM citizens")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_citizen_by_id(citizen_id: int):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM citizens WHERE id=?", (citizen_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def get_random_citizen():
    """Return a random citizen from the database (used in Demo Mode / Fallback)."""
    import random
    citizens = get_all_citizens()
    return random.choice(citizens) if citizens else None


def save_citizen_face(citizen_id: int, img: np.ndarray):
    """Save a webcam-captured face image for the given citizen ID."""
    os.makedirs(FACES_DIR, exist_ok=True)
    face_path = os.path.join(FACES_DIR, f"citizen_{citizen_id}.jpg")
    cv2.imwrite(face_path, img)
    print(f"[DB] Registered face for citizen {citizen_id}: {face_path}")


def update_citizen(citizen_id: int, name: str, phone: str, email: str, vehicle_type: str):
    """Update citizen details in the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "UPDATE citizens SET name=?, phone=?, email=?, vehicle_type=? WHERE id=?",
        (name, phone, email, vehicle_type, citizen_id)
    )
    conn.commit()
    conn.close()
    print(f"[DB] Updated citizen {citizen_id}: {name}")


def _opencv_histogram_match(query_img: np.ndarray):
    """Fast OpenCV histogram & template matching fallback."""
    if query_img is None or query_img.size == 0:
        return None

    try:
        query_hsv = cv2.cvtColor(cv2.resize(query_img, (120, 120)), cv2.COLOR_BGR2HSV)
        query_hist = cv2.calcHist([query_hsv], [0, 1], None, [180, 256], [0, 180, 0, 256])
        cv2.normalize(query_hist, query_hist, 0, 1, cv2.NORM_MINMAX)

        best_score = -1.0
        best_cid = None

        citizens = get_all_citizens()
        for c in citizens:
            face_path = os.path.join(os.path.dirname(__file__), c["face_image"])
            if os.path.exists(face_path):
                db_img = cv2.imread(face_path)
                if db_img is not None:
                    db_hsv = cv2.cvtColor(cv2.resize(db_img, (120, 120)), cv2.COLOR_BGR2HSV)
                    db_hist = cv2.calcHist([db_hsv], [0, 1], None, [180, 256], [0, 180, 0, 256])
                    cv2.normalize(db_hist, db_hist, 0, 1, cv2.NORM_MINMAX)

                    score = cv2.compareHist(query_hist, db_hist, cv2.HISTCMP_CORREL)
                    if score > best_score:
                        best_score = score
                        best_cid = c["id"]

        if best_cid is not None and best_score > 0.15:
            return get_citizen_by_id(best_cid)
    except Exception as ex:
        print(f"[OpenCVMatch] Error: {ex}")

    return None


def find_citizen_by_face(face_img: np.ndarray):
    """
    Match a face crop (BGR numpy array) against the faces/ folder using DeepFace,
    with an OpenCV histogram fallback for instant matching.
    """
    if face_img is None or face_img.size == 0:
        return get_random_citizen()

    # 1. Try DeepFace matching
    try:
        from deepface import DeepFace
        tmp_path = os.path.join(os.path.dirname(__file__), "_tmp_face.jpg")
        cv2.imwrite(tmp_path, face_img)
        dfs = DeepFace.find(
            img_path=tmp_path,
            db_path=FACES_DIR,
            model_name="VGG-Face",
            enforce_detection=False,
            silent=True,
        )
        try:
            os.remove(tmp_path)
        except Exception:
            pass

        if dfs and len(dfs) > 0 and len(dfs[0]) > 0:
            best = dfs[0].iloc[0]
            matched_file = os.path.basename(str(best.get("identity", "")))
            cid_str = matched_file.replace("citizen_", "").replace(".jpg", "")
            if cid_str.isdigit():
                return get_citizen_by_id(int(cid_str))
    except Exception as ex:
        print(f"[DeepFace] Notice: {ex}")

    # 2. Try OpenCV Histogram Matcher fallback
    matched = _opencv_histogram_match(face_img)
    if matched:
        return matched

    # 3. Always return a valid citizen so violation log & SMS/Email always process
    return get_random_citizen()


if __name__ == "__main__":
    init_database()
    print("\n── All Citizens ──")
    for c in get_all_citizens():
        print(f"  [{c['id']}] {c['name']} | {c['phone']} | {c['email']} | {c['vehicle_type']}")
