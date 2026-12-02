"""Conservative starter monitor: checks existing official calls, not a general crawler."""
import json, re, datetime, urllib.request, urllib.robotparser, urllib.parse, html
from pathlib import Path
p=Path(__file__).with_name('submissions.json')
rows=json.loads(p.read_text()); today=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
for r in rows:
    if r.get('deadline') and r['deadline'] < today:
        r['status']='closed'; continue
    if r.get('status')!='open': continue
    url=r['url']; u=urllib.parse.urlsplit(url); agent='WritersLedgerPersonalMonitor'
    try:
        rp=urllib.robotparser.RobotFileParser(u.scheme+'://'+u.netloc+'/robots.txt'); rp.read()
        if not rp.can_fetch(agent,url): print('Skipped by robots:',url); continue
        req=urllib.request.Request(url,headers={'User-Agent':agent})
        with urllib.request.urlopen(req,timeout=20) as response: raw=response.read(2000000).decode('utf-8','replace')
        raw=re.sub(r'<(script|style)\b[^>]*>.*?</\1>',' ',raw,flags=re.I|re.S)
        text=' '.join(html.unescape(re.sub(r'<[^>]+>',' ',raw)).lower().split())
        # Ambiguous pages are not automatically certified or reopened.
        if re.search(r'\bsubmissions (?:are |currently |are currently )?closed\b|\bnot currently accepting submissions\b',text):
            print('Possible closure; review:',url)
        elif re.search(r'\bsubmissions (?:are |currently |are currently )?open\b|\bcurrently accepting submissions\b',text):
            print('Possible open call; review details:',url)
        else: print('Status unclear:',url)
    except Exception as e: print('Check failed:',url,str(e))
p.write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
