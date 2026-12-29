import json
import os
import urllib.request
import urllib.error

POSTS_FILE = "daily_schedule_no_prayers.json"
WEBHOOK_URL = os.getenv("WA_CHANNEL_WEBHOOK_URL", "").strip()
CHANNEL_ID = os.getenv("WA_CHANNEL_ID", "YOUR_CHANNEL_ID_HERE").strip()


def load_posts(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_posts(path: str, posts: list[dict]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)


def send_to_channel(payload: dict) -> bool:
    if not WEBHOOK_URL:
        print("[DRY-RUN] لم يتم ضبط WA_CHANNEL_WEBHOOK_URL. سيتم عرض الرسالة فقط:")
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return True

    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        WEBHOOK_URL,
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return 200 <= resp.status < 300
    except urllib.error.URLError as e:
        print(f"[ERROR] فشل الإرسال: {e}")
        return False


def publish_next_post() -> None:
    posts = load_posts(POSTS_FILE)
    target = next((p for p in posts if not p.get("posted")), None)

    if not target:
        print("لا توجد منشورات جديدة بحالة posted=false.")
        return

    payload = {
        "channel_id": CHANNEL_ID,
        "id": target["id"],
        "type": target["type"],
        "message": target["text"],
        "options": target.get("options", []),
        "correct_answer": target.get("correct_answer", ""),
        "source": target.get("source", ""),
    }

    if send_to_channel(payload):
        target["posted"] = True
        save_posts(POSTS_FILE, posts)
        print(f"[OK] تم تعليم المنشور رقم {target['id']} كمنشور.")


if __name__ == "__main__":
    publish_next_post()
