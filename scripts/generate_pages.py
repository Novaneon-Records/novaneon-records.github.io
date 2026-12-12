import json, pathlib, html, re
ROOT=pathlib.Path(__file__).resolve().parents[1]
LABELS={'spotify':'Spotify','appleMusic':'Apple Music','youtubeMusic':'YouTube Music','deezer':'Deezer','amazonMusic':'Amazon Music','tidal':'Tidal','officialMV':'Official Music Video'}
HOSTS={'spotify':['open.spotify.com'],'youtubeMusic':['music.youtube.com'],'appleMusic':['music.apple.com'],'deezer':['www.deezer.com','deezer.com'],'amazonMusic':['music.amazon.com','music.amazon.sg'],'tidal':['tidal.com','listen.tidal.com'],'officialMV':['youtu.be','www.youtube.com']}
from urllib.parse import urlparse
BASE='https://jameskhoosw.github.io/novaneon-music/'
def render(release, template):
    links=[]
    if not release['approved']: raise ValueError('No approved links')
    for key in LABELS:
        if key not in release['approved']: continue
        url=release['approved'][key]
        if urlparse(url).scheme!='https' or urlparse(url).hostname not in HOSTS[key]: raise ValueError('Invalid URL: '+key)
        links.append('<a class="link" href="'+html.escape(url,quote=True)+'">'+LABELS[key]+' <span>'+('Watch' if key=='officialMV' else 'Listen')+' →</span></a>')
    if set(release['approved'])-set(LABELS): raise ValueError('Unknown platform')
    art=release['artwork']
    if not re.fullmatch(r'[A-Za-z0-9_/-]+\.(png|jpg|jpeg|webp)',art) or not (ROOT/art).is_file(): raise ValueError('Missing or invalid artwork')
    values={'TITLE':release['artist']+' — '+release['displayTitle']+' | Novaneon Records','DESC':'Listen to '+release['artist']+' — '+release['displayTitle']+' on Novaneon Records.','ART':BASE+art,'ARTIST':release['artist'],'PRIMARY':release['displayTitle'],'SECONDARY':release.get('subtitle','')}
    values={k:html.escape(v,quote=True) for k,v in values.items()}
    values['LINKS']=''.join(links)
    values['LANG']='th' if release['artist']=='NARA' else 'zh-Hant'
    values['THEME']='nara' if release['artist']=='NARA' else 'yiva'
    import base64, mimetypes
    values['ART']=BASE+art
    values['DISPLAYART']='data:'+mimetypes.guess_type(art)[0]+';base64,'+base64.b64encode((ROOT/art).read_bytes()).decode('ascii')
    return re.sub(r'@@([A-Z]+)@@',lambda m:values[m.group(1)],template)
if __name__=='__main__':
    catalog=json.loads((ROOT/'catalog/releases.json').read_text())
    template=(ROOT/'templates/release.html').read_text(encoding='utf-8')
    pending=ROOT/'catalog/nara-onboarding.json'
    if pending.exists():
        item=json.loads(pending.read_text())
        if (ROOT/item['artwork']).is_file() and not any(r['id']==item['id'] for r in catalog['releases']): catalog['releases'].append(item)
    seen=set()
    for release in catalog['releases']:
        slug=release['id']
        if not re.fullmatch(r'[a-z0-9-]+/[a-z0-9-]+',slug) or slug in seen: raise ValueError('Invalid or duplicate release ID')
        seen.add(slug)
        dest=ROOT/'page-preview'/slug/'index.html'
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(render(release,template),encoding='utf-8')
        import shutil
        asset=ROOT/'page-preview'/release['artwork']
        asset.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/release['artwork'],asset)
        print(dest)

    cards=[]
    for release in catalog['releases']:
        esc=lambda s:html.escape(s,quote=True)
        art=release['artwork']
        import base64,mimetypes
        src='data:'+mimetypes.guess_type(art)[0]+';base64,'+base64.b64encode((ROOT/art).read_bytes()).decode('ascii')
        theme='nara' if release['artist']=='NARA' else 'yiva'
        cards.append(f'<a class="release {theme}" href="{esc(release["id"])}/"><img src="{src}" alt="{esc(release["artist"])} official cover"><div class="details"><strong>{esc(release["artist"])}</strong><h2>{esc(release["displayTitle"])}</h2><p>{esc(release.get("subtitle",""))}</p><span>Explore release →</span></div></a>')
    home=(ROOT/'templates/home.html').read_text(encoding='utf-8')
    (ROOT/'page-preview/index.html').write_text(home.replace('@@CARDS@@',''.join(cards)),encoding='utf-8')
