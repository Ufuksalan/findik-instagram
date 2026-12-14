"""Her gün images/ klasöründen sıradaki reklam görselini Instagram'a paylaşır."""
import datetime
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

HOST = "https://graph.facebook.com"


def call(url, data=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    with urllib.request.urlopen(urllib.request.Request(url, data=body)) as r:
        return json.load(r)


def safe(label, url, data=None):
    try:
        res = call(url, data)
        print("TAMAM:", label, json.dumps(res, ensure_ascii=False)[:400])
        return res
    except urllib.error.HTTPError as e:
        print("HATA:", label, e.code, e.read().decode("utf-8", "replace")[:400])
    except Exception as e:
        print("HATA:", label, e)
    return None


def main():
    posts = json.load(open("posts.json", encoding="utf-8"))
    day = (datetime.date.today() - datetime.date(2026, 1, 1)).days
    post = posts[day % len(posts)]

    repo = os.environ["GITHUB_REPOSITORY"]
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    base = f"https://raw.githubusercontent.com/{repo}/{branch}/"
    uid = os.environ["IG_USER_ID"]
    token = os.environ["IG_ACCESS_TOKEN"]
    t = urllib.parse.quote(token)

    # Tanı bilgisi
    safe("hesap", f"{HOST}/v21.0/{uid}?fields=username,media_count&access_token={t}")
    safe("kota", f"{HOST}/v21.0/{uid}/content_publishing_limit?fields=config,quota_usage&access_token={t}")
    safe("izinler", f"{HOST}/v21.0/me/permissions?access_token={t}")

    # Farklı API sürümleri ve görsellerle dene
    tries = [
        ("v21 bu görsel", "v21.0", post["image"], post["caption"]),
        ("v23 bu görsel", "v23.0", post["image"], post["caption"]),
        ("v21 01.jpg yazısız", "v21.0", "images/01.jpg", None),
        ("v23 01.jpg yazısız", "v23.0", "images/01.jpg", None),
    ]
    container = None
    for label, ver, img, cap in tries:
        params = {"image_url": base + img, "access_token": token}
        if cap:
            params["caption"] = cap
        container = safe(label, f"{HOST}/{ver}/{uid}/media", params)
        if container:
            api, used = ver, img
            break
    if not container:
        raise SystemExit("Gönderi oluşturulamadı")

    for _ in range(10):
        st = call(f"{HOST}/{api}/{container['id']}?fields=status_code&access_token={t}")
        print("Durum:", st)
        if st.get("status_code") in ("FINISHED", None):
            break
        time.sleep(3)
    result = call(f"{HOST}/{api}/{uid}/media_publish", {
        "creation_id": container["id"],
        "access_token": token,
    })
    print("Paylaşıldı:", used, result)


if __name__ == "__main__":
    main()
