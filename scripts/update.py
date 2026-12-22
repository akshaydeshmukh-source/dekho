#!/usr/bin/env python3
"""Daily refresh: TMDB (poster, platforms in India, TMDB score) + OMDb (IMDb, Rotten Tomatoes).
Reads titles from index.html's embedded lists, writes data/ratings.json. Keeps old values if a call fails.
Env: TMDB_KEY (v3 api key), OMDB_KEY."""
import os,re,json,time,urllib.parse,urllib.request,datetime,sys
T=os.environ.get('TMDB_KEY');O=os.environ.get('OMDB_KEY')
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def norm(s):return re.sub(r'[^a-z0-9]','',re.sub(r'\(.*?\)','',s.lower()))
def get(u):
    for i in range(3):
        try:
            with urllib.request.urlopen(u,timeout=20) as r:return json.load(r)
        except Exception as e:time.sleep(1.5*(i+1))
    return None
html=open(os.path.join(ROOT,'index.html'),encoding='utf8').read()
def block(i):
    m=re.search(r'<script id="%s" type="text/plain">(.*?)</script>'%i,html,re.S);return m.group(1).strip().split('\n') if m else []
items={}
for l in block('T'):
    p=l.split('|')
    if len(p)>3:items[norm(p[1])]=(p[1],p[2],p[4])
for l in block('R'):
    p=l.split('|')
    if len(p)>5:items.setdefault(norm(p[2]),(p[2],'',p[5]))
path=os.path.join(ROOT,'data','ratings.json')
old=json.load(open(path)) if os.path.exists(path) else {}
out=dict(old);n_ok=0
for k,(name,year,typ) in items.items():
    name=re.sub(r'\(.*?\)','',name).strip();rec=dict(old.get(k,{}))
    if T:
        q=urllib.parse.urlencode({'api_key':T,'query':name,'region':'IN'})
        s=get('https://api.themoviedb.org/3/search/multi?'+q)
        hit=None
        for r in (s or {}).get('results',[]):
            if r.get('media_type') in('movie','tv') and norm(r.get('title') or r.get('name') or '')==k:
                y=(r.get('release_date') or r.get('first_air_date') or '')[:4]
                if not year or not y or abs(int(y)-int(year))<=1:hit=r;break
        if hit:
            mt=hit['media_type'];rec.update(id=hit['id'],type=mt,tm=round(hit.get('vote_average',0),1) or None,poster=hit.get('poster_path'))
            w=get('https://api.themoviedb.org/3/%s/%d/watch/providers?api_key=%s'%(mt,hit['id'],T))
            inn=((w or {}).get('results') or {}).get('IN') or {}
            rec['providers']=[x['provider_name'] for x in inn.get('flatrate',[])]
            rec['link']=inn.get('link')
            e=get('https://api.themoviedb.org/3/%s/%d/external_ids?api_key=%s'%(mt,hit['id'],T))
            rec['imdb_id']=(e or {}).get('imdb_id') or rec.get('imdb_id')
            cr=get('https://api.themoviedb.org/3/%s/%d/credits?api_key=%s'%(mt,hit['id'],T)) if mt=='movie' else get('https://api.themoviedb.org/3/tv/%d/aggregate_credits?api_key=%s'%(hit['id'],T))
            if cr:
                rec['cast']=[c['name'] for c in (cr.get('cast') or [])[:12]]
                rec['dir']=next((c['name'] for c in (cr.get('crew') or []) if c.get('job')=='Director'),rec.get('dir',''))
    if O:
        q=urllib.parse.urlencode({'apikey':O,**({'i':rec['imdb_id']} if rec.get('imdb_id') else {'t':name})})
        j=get('https://www.omdbapi.com/?'+q)
        if j and j.get('Response')=='True' and (rec.get('imdb_id') or norm(j.get('Title',''))==k):
            rt=next((x['Value'] for x in j.get('Ratings',[]) if x['Source']=='Rotten Tomatoes'),None)
            rec['i']=j.get('imdbRating') if j.get('imdbRating')not in(None,'N/A') else rec.get('i')
            rec['r']=rt or rec.get('r')
            ms=j.get('Metascore');rec['m']=ms if ms not in(None,'N/A') else rec.get('m');n_ok+=1
    if rec:rec['t']=datetime.date.today().isoformat();out[k]=rec
os.makedirs(os.path.dirname(path),exist_ok=True)
json.dump(out,open(path,'w'),ensure_ascii=False,indent=0)
print('titles',len(items),'with imdb/rt',n_ok,'records',len(out))
if not (T or O):sys.exit('no API keys set')
