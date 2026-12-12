import json, pathlib, html, re
ROOT=pathlib.Path(__file__).resolve().parents[1]
LABELS={'spotify':'Spotify','youtubeMusic':'YouTube Music','deezer':'Deezer','amazonMusic':'Amazon Music','tidal':'Tidal','officialMV':'Official Music Video'}
HOSTS={'spotify':['open.spotify.com'],'youtubeMusic':['music.youtube.com'],'deezer':['www.deezer.com','deezer.com'],'amazonMusic':['music.amazon.com','music.amazon.sg'],'tidal':['tidal.com','listen.tidal.com'],'officialMV':['youtu.be','www.youtube.com']}
from urllib.parse import urlparse
def render(release, template):
    links=[]
    for key,url in release['approved'].items():
        if key not in LABELS or urlparse(url).scheme!='https' or urlparse(url).hostname not in HOSTS[key]:
            raise ValueError('Unapproved platform or URL: '+key)
        links.append('<a class="link" href="'+html.escape(url,quote=True)+'">'+LABELS[key]+' <span>'+('Watch' if key=='officialMV' else 'Listen')+' →</span></a>')
    result,n=re.subn(r'(?:<a class="link" href="https://[^"]+">.*?</a>)+',lambda _:''.join(links),template,count=1)
    if n!=1: raise ValueError('Missing link region')
    return result
if __name__=='__main__':
    catalog=json.loads((ROOT/'catalog/releases.json').read_text())
    out=ROOT/'page-preview'
    for release in catalog['releases']:
        if release['id']!='yiva/debut': raise ValueError('Pilot supports YIVA only; add dedicated template first')
        page=ROOT/release['id']/'index.html'
        dest=out/release['id']/'index.html'
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(render(release,page.read_text()),encoding='utf-8')
        print(dest)
