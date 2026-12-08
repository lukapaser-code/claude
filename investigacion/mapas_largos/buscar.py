"""Map/geography videos of 4-20 min from the last 120 days; outlier multiple vs each channel's median."""
import json, re, statistics as st, sys, datetime as dt, requests
API = "https://www.googleapis.com/youtube/v3/"
def get(ep, **p):
    r = requests.get(API + ep, params=p, timeout=30); r.raise_for_status(); return r.json()
def dur(s):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    if not m: return 0
    d, h, mi, se = (int(x or 0) for x in m.groups()); return d*86400+h*3600+mi*60+se
Q = ["why is this country shaped", "geography explained map", "history of borders map", "why does this country exist",
     "map explained history animation", "strange borders explained", "how this country got its shape", "geopolitics map explained"]
desde = (dt.datetime.now(dt.UTC) - dt.timedelta(days=120)).strftime("%Y-%m-%dT%H:%M:%SZ")
import os
ids = set(json.load(open("ids.json"))) if os.path.exists("ids.json") else set()
for q in ([] if ids else Q):
    for orden in ("viewCount", "relevance"):
        d = get("search", part="id", q=q, type="video", videoDuration="medium", publishedAfter=desde, maxResults=50,
                order=orden, relevanceLanguage="en")
        ids |= {i["id"]["videoId"] for i in d.get("items", [])}
ids = list(ids); json.dump(ids, open("ids.json", "w")); vids = []
for k in range(0, len(ids), 50):
    vids += get("videos", part="snippet,statistics,contentDetails", id=",".join(ids[k:k+50]))["items"]
canales = {}
for v in vids:
    canales.setdefault(v["snippet"]["channelId"], None)
out = []
for cid in canales:
    ch = get("channels", part="contentDetails,statistics,snippet", id=cid)["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    pl = get("playlistItems", part="contentDetails", playlistId=up, maxResults=50)
    vv = get("videos", part="statistics,contentDetails,snippet", id=",".join(i["contentDetails"]["videoId"] for i in pl["items"]))["items"]
    largos = [int(x["statistics"].get("viewCount", 0)) for x in vv if dur(x["contentDetails"].get("duration", "PT0S")) > 180]
    cortos = [int(x["statistics"].get("viewCount", 0)) for x in vv if dur(x["contentDetails"].get("duration", "PT0S")) <= 180]
    canales[cid] = dict(nombre=ch["snippet"]["title"], subs=int(ch["statistics"].get("subscriberCount", 0)),
                        med_largos=st.median(largos) if largos else 0, med_cortos=st.median(cortos) if cortos else 0,
                        n_largos=len(largos), n_cortos=len(cortos))
for v in vids:
    c = canales[v["snippet"]["channelId"]]; d = dur(v["contentDetails"].get("duration", "PT0S")); vis = int(v["statistics"].get("viewCount", 0))
    out.append(dict(canal=c["nombre"], subs=c["subs"], titulo=v["snippet"]["title"], dur=d, vistas=vis,
                    likes=int(v["statistics"].get("likeCount", 0)), coment=int(v["statistics"].get("commentCount", 0)),
                    mult=round(vis / c["med_largos"], 2) if c["med_largos"] else None, med_largos=c["med_largos"],
                    med_cortos=c["med_cortos"], n_cortos=c["n_cortos"], fecha=v["snippet"]["publishedAt"][:10],
                    url="https://youtu.be/" + v["id"], desc=v["snippet"]["description"][:600]))
json.dump(out, open("videos.json", "w"), ensure_ascii=False, indent=1)
print(len(out), "videos,", len(canales), "canales")
