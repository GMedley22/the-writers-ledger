"""Personal fiction market monitor. Unknown is not open. No paid services."""
import hashlib, email.utils, xml.etree.ElementTree as ET
import datetime as dt, json, re, time, urllib.request, urllib.error, urllib.parse, urllib.robotparser
from html.parser import HTMLParser
from pathlib import Path
P=Path(__file__).with_name('submissions.json')
TODAY=dt.datetime.now(dt.timezone.utc).date().isoformat()
AGENT='WritersLedgerPersonalMonitor/1.3'
# Candidate official guideline URLs; availability is evaluated at runtime.
SOURCES=[
('Clarkesworld','https://clarkesworldmagazine.com/submissions/','Science fiction|Fantasy'),
('Asimov’s','https://www.asimovs.com/contact-us/writers-guidelines/','Science fiction|Fantasy'),
('Analog','https://www.analogsf.com/contact-us/writers-guidelines/','Science fiction'),
('Alfred Hitchcock’s Mystery Magazine','https://www.alfredhitchcockmysterymagazine.com/contact-us/writers-guidelines/','Mystery|Crime|Thriller'),
('Ellery Queen’s Mystery Magazine','https://www.elleryqueenmysterymagazine.com/contact-us/writers-guidelines/','Mystery|Crime|Suspense'),
('Beneath Ceaseless Skies','https://www.beneath-ceaseless-skies.com/submissions/','Fantasy|Adventure'),
('Nightmare','https://www.nightmare-magazine.com/submissions/','Horror|Dark fantasy'),
('Apex','https://apex-magazine.com/submission-guidelines/','Horror|Science fiction|Fantasy'),
('Flash Fiction Online','https://www.flashfictiononline.com/submission-guidelines/','All genres'),
('Fractured Lit','https://fracturedlit.com/submit/','All genres'),
('CRAFT','https://www.craftliterary.com/submit/','Literary fiction'),
('Strange Horizons','https://strangehorizons.com/submit/fiction-submission-guidelines/','Speculative fiction|Science fiction|Fantasy'),
('CLOCKHOUSE','https://www.clockhouse.net/submit.html','Literary fiction'),
('Baffling','https://www.bafflingmag.com/submissions','Science fiction|Fantasy|Horror'),
('Abyss & Apex','https://www.abyssapexzine.com/submissions/','Science fiction|Fantasy'),
]
class Page(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True); self.parts=[]; self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style','noscript'): self.skip+=1
    def handle_endtag(self,tag):
        if tag in ('script','style','noscript'): self.skip=max(0,self.skip-1)
    def handle_data(self,data):
        if not self.skip: self.parts.append(data)
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':AGENT})
    with urllib.request.urlopen(req,timeout=15) as r: return r.read(1500000).decode('utf-8','replace')
def permitted_get(url):
    u=urllib.parse.urlsplit(url); robots=u.scheme+'://'+u.netloc+'/robots.txt'; rp=urllib.robotparser.RobotFileParser()
    try: rp.parse(get(robots).splitlines())
    except urllib.error.HTTPError as e:
        if e.code not in (404,410): raise
        rp.parse([])
    if not rp.can_fetch(AGENT,url): raise ValueError('robots exclusion')
    time.sleep(max(1,rp.crawl_delay(AGENT) or 0))
    return get(url)
def fetch(url):
    page=Page(); page.feed(permitted_get(url)); return ' '.join(' '.join(page.parts).split())
# Only unqualified present-tense fiction-specific statements count. Mixed signals remain unknown.
def classify(text):
    t=text.lower()
    closed=re.search(r'\b(?:fiction submissions (?:are )?(?:currently )?closed|not currently accepting (?:fiction|short fiction)|closed to fiction submissions)\b',t)
    opened=re.search(r'\b(?:fiction submissions (?:are )?currently open|currently accepting (?:short )?fiction submissions|open to fiction submissions year.round|fiction submissions are open year.round)\b',t)
    if closed and opened: return 'review',None
    if closed: return 'closed',closed.group(0)
    if opened: return 'open',opened.group(0)
    return 'review',None

# Candidate public feeds. Announcements are leads, never certified open.
FEEDS=[('Horror Tree','https://horrortree.com/feed/'),('Authors Publish','https://authorspublish.com/feed/'),('Publishing ... and Other Forms of Insanity','https://publishedtodeath.blogspot.com/feeds/posts/default?alt=rss')]
def discover(existing):
    for source,url in FEEDS:
        try:
            root=ET.fromstring(permitted_get(url))
            for item in root.findall('./channel/item')[:50]:
                title=(item.findtext('title') or '').strip(); link=(item.findtext('link') or '').strip()
                if not title or urllib.parse.urlsplit(link).scheme!='https': continue
                if not re.search(r'\b(submissions?|antholog(?:y|ies)|markets?|contests?|calls? for|paying|publishers?)\b',title,re.I): continue
                try: published=email.utils.parsedate_to_datetime(item.findtext('pubDate')).date()
                except (ValueError,TypeError,AttributeError): continue
                if not 0 <= (dt.date.fromisoformat(TODAY)-published).days <= 30: continue
                ident='lead-'+hashlib.sha256(link.encode()).hexdigest()[:20]
                existing.setdefault(ident,dict(id=ident,name=title,url=link,genres=['Unclassified'],minWords=None,maxWords=None,paid=None,payment=None,fee=None,deadline=None,verified=None,status='review',added=TODAY,source=source,published=published.isoformat(),kind='lead'))
            print('Feed checked:',source)
        except Exception as e: print('Feed unavailable:',source,str(e))

def main():
    rows=json.loads(P.read_text())
    existing={r['id']:r for r in rows}
    for name,url,genres in SOURCES:
        ident='market-'+re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-')
        existing.setdefault(ident,dict(id=ident,name=name,url=url,genres=genres.split('|'),minWords=None,maxWords=None,paid=None,payment=None,fee=None,deadline=None,verified=None,status='review'))
    discover(existing)
    for r in existing.values():
        if r.get('kind')=='lead':
            r['status']='closed' if (dt.date.fromisoformat(TODAY)-dt.date.fromisoformat(r['published'])).days>30 else 'review'
            continue
        if r.get('deadline') and r['deadline']<TODAY: r['status']='closed'; continue
        r['checked']=TODAY
        try:
            status,evidence=classify(fetch(r['url']))
            r['status']=status; r['evidence']=evidence; r['verified']=TODAY if evidence else None
        except Exception as e:
            r['status']='review'; r['evidence']=None; r['verified']=None; print(r['name'],str(e))
        print(r['name'],r['status'])
    P.write_text(json.dumps(list(existing.values()),ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__': main()

  
