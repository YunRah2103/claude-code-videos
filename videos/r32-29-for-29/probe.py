"""Read account-scoped GB commercial music and validate a two-media fixture."""
from publishing.zernio.publish import ZERNIO, account_id, api, query
from publishing.zernio.manifest import require

sound = "7496462636009506833"
tt = account_id("tiktok", "yub_cars")
yt = account_id("youtube", "Yub_cars")
result = query(ZERNIO, f"/accounts/{tt}/tiktok/commercial-music", countryCode="GB")
def tracks(value):
    if isinstance(value, dict):
        if "id" in value and ("title" in value or "name" in value or "songName" in value):
            yield value
        else:
            for item in value.values():
                yield from tracks(item)
    elif isinstance(value, list):
        for item in value:
            yield from tracks(item)
eligible = [t for t in tracks(result) if str((t.get("clip") or {}).get("id") or t.get("id")) == sound]
print("GB clip matched:", bool(eligible), flush=True)
require(eligible, "Candidate clip absent from GB response.")
print("Title:", eligible[0].get("title") or eligible[0].get("name"))
# Both fixtures are publicly hosted sample media. No media upload or social post.
def fixture(url):
    return [{"type":"video","url":url}]
payload = {"content":"R32 format validation", "platforms":[
    {"platform":"tiktok","accountId":tt,"customMedia":fixture("https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4"),
     "platformSpecificData":{"musicSoundInfo":{"musicSoundId":sound,"musicSoundVolume":15},
                             "videoOriginalSoundVolume":100,"videoMadeWithAi":True}},
    {"platform":"youtube","accountId":yt,"customMedia":fixture("https://www.w3schools.com/html/mov_bbb.mp4"),
     "platformSpecificData":{"title":"R32 format validation","containsSyntheticMedia":True}}],
    "tiktokSettings":{"privacy_level":"PUBLIC_TO_EVERYONE","allow_comment":True,"allow_duet":False,"allow_stitch":False}}
response = api(ZERNIO, "/tools/validate/post", method="POST", payload=payload)
print({k:response.get(k) for k in ("valid","success","errors","warnings")})
require(response.get("valid") is True and not response.get("errors"), "Provider did not verify fixture.")
