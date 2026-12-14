"""Her gün images/ klasöründen sıradaki reklam görselini Instagram'a paylaşır."""
import datetime
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://graph.facebook.com/v21.0"


def call(url, data=None, tries=3):
    body = urllib.parse.urlencode(data).encode() if data else None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=body)) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            print("HATA", e.code, e.read().decode("utf-8", "replace"))
            if e.code < 500 or i == tries - 1:
                raise
            time.sleep(10)


def main():
    posts = json.load(open("posts.json", encoding="utf-8"))
    day = (datetime.date.today() - datetime.date(2026, 1, 1)).days
    post = posts[day % len(posts)]

    repo = os.environ["GITHUB_REPOSITORY"]
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    image_url = f"https://raw.githubusercontent.com/{repo}/{branch}/{post['image']}"
    print("Görsel:", image_url)

    uid = os.environ["IG_USER_ID"]
    token = os.environ["IG_ACCESS_TOKEN"]

    container = call(f"{API}/{uid}/media", {
        "image_url": image_url,
        "caption": post["caption"],
        "access_token": token,
    })
    for _ in range(10):
        st = call(f"{API}/{container['id']}?fields=status_code&access_token={token}")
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
