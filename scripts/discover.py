import json, urllib.request, urllib.parse, unicodedata, pathlib
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum())
def lookup(release):
    report={'release':release['id'],'approved':release['approved'],'candidates':[],'errors':[]}
    seen=set()
    for country in ('SG','TW','US'):
        for title in release['titles']:
            params=urllib.parse.urlencode({'term':release['artist']+' '+title,'country':country,'entity':'song','limit':25})
            try:
                req=urllib.request.Request('https://itunes.apple.com/search?'+params,headers={'User-Agent':'NovaneonMusicHub/2.0'})
                with urllib.request.urlopen(req,timeout=20) as response:
                    data=json.load(response)
                for item in data.get('results',[]):
                    if norm(item.get('artistName',''))!=norm(release['artist']) or norm(item.get('trackName','')) not in {norm(t) for t in release['titles']}: continue
                    url=item.get('trackViewUrl','')
                    if urllib.parse.urlparse(url).hostname not in ('music.apple.com','itunes.apple.com'): continue
                    if url in seen: continue
                    seen.add(url)
                    report['candidates'].append({'platform':'Apple Music/iTunes','url':url,'artist':item['artistName'],'title':item['trackName'],'country':country,'status':'review_required','source':'iTunes Search API'})
            except Exception as e:
                report['errors'].append({'country':country,'title':title,'error':str(e)})
    return report
if __name__=='__main__':
    catalog=json.loads(pathlib.Path('catalog/releases.json').read_text())
    reports=[lookup(r) for r in catalog['releases']]
    pathlib.Path('discovery-report.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2))
    print(json.dumps(reports,ensure_ascii=False,indent=2))
