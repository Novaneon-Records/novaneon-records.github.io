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
    return report
if __name__=='__main__':
    catalog=json.loads(pathlib.Path('catalog/releases.json').read_text())
    reports=[lookup(r) for r in catalog['releases']]
    pathlib.Path('discovery-report.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2))
    print(json.dumps(reports,ensure_ascii=False,indent=2))
