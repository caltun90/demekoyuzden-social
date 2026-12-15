"""Konu talebi kontrolü: bir konunun YouTube'da (TR ve EN) uzun videoda izlenip izlenmediğine bakar.

  YT_CLIENT_ID=... YT_CLIENT_SECRET=... YT_REFRESH_TOKEN=... python3 uzun/talep.py "atatürk barajı nasıl" ["how dams hold water" ...]

Her sorgu için son 3 yılın 4-20 dk videolarını izlenmeye göre sıralar; izlenme, kanal abonesi ve
izlenme/abone oranını (patlama göstergesi) yazar. Kanalın kendi kuralı: uzun/README.md "POPÜLERLİK MANTIĞI".
Her sorgu yaklaşık 100 + 2 kota birimi harcar (günlük 10.000).
"""
import os, sys, json, urllib.request, urllib.parse, datetime


def token():
    q = urllib.parse.urlencode({'client_id': os.environ['YT_CLIENT_ID'], 'client_secret': os.environ['YT_CLIENT_SECRET'],
                                'refresh_token': os.environ['YT_REFRESH_TOKEN'], 'grant_type': 'refresh_token'}).encode()
    return json.load(urllib.request.urlopen('https://oauth2.googleapis.com/token', q))['access_token']


def get(t, path, **q):
    r = urllib.request.Request('https://www.googleapis.com/youtube/v3/' + path + '?' + urllib.parse.urlencode(q),
                               headers={'Authorization': 'Bearer ' + t})
    return json.load(urllib.request.urlopen(r))


def main():
    t = token()
    once = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=3 * 365)).strftime('%Y-%m-%dT00:00:00Z')
    for sorgu in sys.argv[1:]:
        tr = any(c in sorgu for c in 'çğıöşüÇĞİÖŞÜ') or not sorgu.isascii()
        r = get(t, 'search', part='snippet', q=sorgu, type='video', videoDuration='medium', order='viewCount',
                publishedAfter=once, maxResults=15, **({'relevanceLanguage': 'tr', 'regionCode': 'TR'} if tr else {}))
        ids = [i['id']['videoId'] for i in r.get('items', [])]
        if not ids:
            print(f'\n# {sorgu}: sonuç yok'); continue
        V = get(t, 'videos', part='snippet,statistics', id=','.join(ids))['items']
        C = {c['id']: int(c['statistics'].get('subscriberCount', 0) or 0) for c in
             get(t, 'channels', part='statistics', id=','.join({v['snippet']['channelId'] for v in V}))['items']}
        print(f'\n# {sorgu}')
        for v in sorted(V, key=lambda v: -int(v['statistics'].get('viewCount', 0)))[:10]:
            iz = int(v['statistics'].get('viewCount', 0)); ab = C.get(v['snippet']['channelId'], 0)
            print(f"{iz:>10,} izlenme | abone {ab:>9,} | oran {iz / max(ab, 1):6.1f} | {v['snippet']['channelTitle'][:20]} | {v['snippet']['title'][:80]}")


if __name__ == '__main__':
    main()
