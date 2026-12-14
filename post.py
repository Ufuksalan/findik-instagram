"""Her gün images/ klasöründen sıradaki reklam görselini Instagram'a paylaşır."""
import datetime
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://graph.facebook.com/v21.0"


def call(url, data=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    with urllib.request.urlopen(urllib.request.Request(url, data=body)) as r:
        return json.load(r)


def try_call(label, url, data):
    for i in range(2):
        try:
            res = call(url, data)
            print("TAMAM:", label)
            return res
        except urllib.error.HTTPError as e:
            print("HATA", label, e.code, e.read().decode("utf-8", "replace"))
            time.sleep(5)
    return None


def main():
    posts = json.load(open("posts.json", encoding="utf-8"))
    day = (datetime.date.today() - datetime.date(2026, 1, 1)).days
    post = posts[day % len(posts)]

    repo = os.environ["GITHUB_REPOSITORY"]
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    image_url = f"https://raw.githubusercontent.com/{repo}/{branch}/{post['image']}"
    print("Görsel:", image_url)
    try:
        with urllib.request.urlopen(image_url) as r:
            data = r.read()
            print("Görsel kontrol:", r.status, r.headers.get("Content-Type"), len(data), "bayt")
    except Exception as e:
        print("Görsel açılamadı:", e)

    uid = os.environ["IG_USER_ID"]
    token = os.environ["IG_ACCESS_TOKEN"]
    caption = post["caption"]

    container = None
    for label, cap in (("tam yazı", caption),
                       ("kısa yazı", caption.split("\n\n")[0]),
                       ("yazısız", None)):
        params = {"image_url": image_url, "access_token": token}
        if cap:
            params["caption"] = cap
        container = try_call(label, f"{API}/{uid}/media", params)
        if container:
            break
    if not container:
        raise SystemExit("Gönderi oluşturulamadı")

    for _ in range(10):
        st = call(f"{API}/{container['id']}?fields=status_code&access_token={token}")
        print("Durum:", st)
        if st.get("status_code") in ("FINISHED", None):
            break
        time.sleep(3)
    result = call(f"{API}/{uid}/media_publish", {
        "creation_id": container["id"],
        "access_token": token,
    })
    print("Paylaşıldı:", post["image"], result)


if __name__ == "__main__":
    main()
