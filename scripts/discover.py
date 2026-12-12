import json, urllib.request, urllib.parse, pathlib, re
def lookup(release):
    report={'release':release['id'],'approved':release['approved'],'candidates':[],'errors':[],'excluded':release.get('distribution',{}).get('excluded',[])}
    isrc=release.get('isrc','')
    if not re.fullmatch(r'[A-Z]{2}[A-Z0-9]{3}[0-9]{7}',isrc):
        report['errors'].append('Missing or invalid ISRC')
        return report
    try:
        req=urllib.request.Request('https://api.deezer.com/track/isrc:'+urllib.parse.quote(isrc),headers={'User-Agent':'NovaneonMusicHub/2.1'})
        with urllib.request.urlopen(req,timeout=25) as response:
            item=json.load(response)
        if item.get('error'):
            report['errors'].append({'provider':'Deezer','response':item['error']})
        elif item.get('isrc','').upper()==isrc and urllib.parse.urlparse(item.get('link','')).hostname in ('www.deezer.com','deezer.com'):
            report['candidates'].append({'platform':'Deezer','url':item['link'],'isrc':isrc,'artist':item.get('artist',{}).get('name'),'title':item.get('title'),'status':'review_required'})
        else:
            report['errors'].append('Deezer response did not establish exact ISRC and valid link')
    except Exception as e:
        report['errors'].append({'provider':'Deezer','error':str(e)})
    if 'appleMusic' not in report['excluded']:
        seen=set()
        for country in ('TH','SG','US'):
            for title in release['titles']:
                try:
                    query=urllib.parse.urlencode({'term':release['artist']+' '+title,'country':country,'entity':'song','limit':25})
                    with urllib.request.urlopen('https://itunes.apple.com/search?'+query,timeout=15) as response:
                        items=json.load(response).get('results',[])
                    for item in items:
                        url=item.get('trackViewUrl','')
                        if item.get('artistName','').casefold()!=release['artist'].casefold() or item.get('trackName','').casefold() not in {t.casefold() for t in release['titles']}: continue
                        if urllib.parse.urlparse(url).hostname not in ('music.apple.com','itunes.apple.com') or url in seen: continue
                        seen.add(url)
                        report['candidates'].append({'platform':'Apple Music','url':url,'artist':item['artistName'],'title':item['trackName'],'country':country,'match':'artist_title_only','status':'review_required'})
                except Exception as e:
                    report['errors'].append({'provider':'Apple Music','country':country,'error':str(e)})
    return report
if __name__=='__main__':
    catalog=json.loads(pathlib.Path('catalog/releases.json').read_text())
    pending=pathlib.Path('catalog/nara-onboarding.json')
    releases=catalog['releases']
    if pending.exists():
        item=json.loads(pending.read_text())
        if not any(r['id']==item['id'] for r in releases): releases.append(item)
    reports=[lookup(r) for r in releases]
    pathlib.Path('discovery-report.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2))
    print(json.dumps(reports,ensure_ascii=False,indent=2))
