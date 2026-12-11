"""Personal fiction market monitor. Unknown is not open. No paid services."""
import hashlib, email.utils, os, tempfile, xml.etree.ElementTree as ET
import datetime as dt, json, re, time, urllib.request, urllib.error, urllib.parse, urllib.robotparser
from html.parser import HTMLParser
from pathlib import Path
P=Path(__file__).with_name('submissions.json')
TODAY=dt.datetime.now(dt.timezone.utc).date().isoformat()
AGENT='WritersLedgerPersonalMonitor/3.8'
# Candidate official guideline URLs; availability is evaluated at runtime.
SOURCES=[
('Clarkesworld','https://clarkesworldmagazine.com/submissions/','Science fiction|Fantasy'),
('Asimov’s','https://www.asimovs.com/contact-us/writers-guidelines/','Science fiction|Fantasy'),
('Analog','https://www.analogsf.com/contact-us/writers-guidelines/','Science fiction'),
('Alfred Hitchcock’s Mystery Magazine','https://www.alfredhitchcockmysterymagazine.com/contact-us/writers-guidelines/','Mystery|Crime|Thriller'),
('Ellery Queen’s Mystery Magazine','https://www.elleryqueenmysterymagazine.com/contact-us/writers-guidelines/','Mystery|Crime|Suspense'),
('Beneath Ceaseless Skies','https://www.beneath-ceaseless-skies.com/submissions/','Fantasy|Adventure'),
('Nightmare','https://adamant.moksha.io/publication/nightmare/guidelines','Horror|Dark fantasy'),
('Apex','https://apex-magazine.com/submission-guidelines/','Horror|Science fiction|Fantasy'),
('Flash Fiction Online','https://www.flashfictiononline.com/submission-guidelines/','All genres'),
('Fractured Lit','https://fracturedlit.com/submit/','All genres'),
('CRAFT','https://www.craftliterary.com/submit/','Literary fiction'),
('Strange Horizons','https://strangehorizons.com/submit/fiction-submission-guidelines/','Speculative fiction|Science fiction|Fantasy'),
('CLOCKHOUSE','https://www.clockhouse.net/submit.html','Literary fiction'),
('Baffling','https://www.bafflingmag.com/submissions','Science fiction|Fantasy|Horror'),
('Abyss & Apex','https://www.abyssapexzine.com/submissions/','Science fiction|Fantasy'),
]
SOURCES += [('The Dark', 'https://www.thedarkmagazine.com/submission-guidelines/', 'Horror|Dark fantasy'), ('Lightspeed', 'https://adamant.moksha.io/publication/lightspeed/guidelines', 'Science fiction|Fantasy'), ('Uncanny', 'https://www.uncannymagazine.com/submissions/', 'Science fiction|Fantasy'), ('Escape Pod', 'https://escapepod.org/guidelines/', 'Science fiction'), ('PseudoPod', 'https://pseudopod.org/submissions/', 'Horror'), ('PodCastle', 'https://podcastle.org/guidelines/', 'Fantasy'), ('Cast of Wonders', 'https://www.castofwonders.org/submissions/', 'Speculative fiction|Young adult'), ('The Deadlands', 'https://thedeadlands.com/guidelines/', 'Horror|Speculative fiction'), ('Solarpunk Magazine', 'https://solarpunkmagazine.com/submissions/', 'Science fiction|Speculative fiction'), ('Interzone', 'https://interzone.press/submissions/', 'Science fiction|Fantasy'), ('Mystery Tribune', 'https://mysterytribune.com/submissions/', 'Mystery|Crime|Thriller'), ('Shotgun Honey', 'https://shotgunhoney.com/submissions/', 'Crime|Mystery|Thriller'), ('Tough', 'https://www.toughcrime.com/p/submissions.html', 'Crime|Mystery'), ('The Threepenny Review', 'https://www.threepennyreview.com/submissions/', 'Literary fiction'), ('One Story', 'https://one-story.com/write/submit-a-story/', 'Literary fiction'), ('The Cincinnati Review', 'https://www.cincinnatireview.com/submission-guidelines-2021/', 'Literary fiction'), ('The Kenyon Review', 'https://kenyonreview.org/submit/', 'Literary fiction'), ('The Paris Review', 'https://www.theparisreview.org/about/submissions', 'Literary fiction'), ('AGNI', 'https://agnionline.bu.edu/submit/', 'Literary fiction'), ('The Sun', 'https://www.thesunmagazine.org/submit', 'Literary fiction'), ('SmokeLong Quarterly', 'https://www.smokelong.com/guidelines/', 'Flash fiction|All genres'), ('Wigleaf', 'https://wigleaf.com/aboutnew.htm', 'Flash fiction|Literary fiction'), ('The Masters Review', 'https://mastersreview.com/submissions/', 'Literary fiction'), ('A Public Space', 'https://apublicspace.org/submissions', 'Literary fiction'), ('Electric Literature', 'https://electricliterature.com/submissions/', 'Literary fiction'), ('The Fiction Desk', 'https://www.thefictiondesk.com/submissions/', 'All genres'), ('The Common', 'https://www.thecommononline.org/submit/', 'Literary fiction'), ('Fiction International', 'https://fictioninternational.sdsu.edu/submit/', 'Literary fiction'), ('Black Warrior Review', 'https://bwr.ua.edu/submit/', 'Literary fiction'), ('New England Review', 'https://nereview.com/submission-guidelines/', 'Literary fiction'), ('Ploughshares', 'https://pshares.org/submit/', 'Literary fiction'), ('Granta', 'https://granta.com/submissions/', 'Literary fiction'), ('The Missouri Review', 'https://missourireview.com/submissions/', 'Literary fiction'), ('Narrative', 'https://www.narrativemagazine.com/submission-guidelines', 'All genres'), ('The Georgia Review', 'https://thegeorgiareview.com/submissions/', 'Literary fiction'), ('West Branch', 'https://westbranch.blogs.bucknell.edu/submit/', 'Literary fiction')]
SOURCES += [('OTHERSIDE','https://othersidespec.com/guidelines/','Horror|Science fiction|Fantasy|Speculative fiction'),('North American Review','https://northamericanreview.org/submit','Literary fiction|Flash fiction'),('Fantasy & Science Fiction','https://fandsf.moksha.io/publication/fsf/guidelines','Science fiction|Fantasy|Horror'),('Apex Magazine Flash Fiction','https://apexbookcompany.moksha.io/publication/apex-magazine-flash-fiction','Horror|Science fiction|Fantasy')]
# Additional independently researched official guidelines; no assumed availability.
SOURCES += [('Hell Itself','https://hellitself.com/submission-guidelines/','Science fiction|Fantasy|Horror'),('Tasavvur','https://tasavvurnama.com/fiction/','Speculative fiction|Science fiction|Fantasy'),('Three-Lobed Burning Eye','https://threelobedmag.moksha.io/publication/three-lobed-burning-eye-magazine/guidelines','Horror|Fantasy|Science fiction'),('Galaxy’s Edge Anthologies','https://www.galaxysedge.com/submissions/','Science fiction|Fantasy')]
SOURCES = [(n, 'https://strangehorizons.com/wordpress/submit/fiction-submission-guidelines/' if n=='Strange Horizons' else u,g) for n,u,g in SOURCES]
# Independent official sources, evaluated on each run.
SOURCES += [
 ('Flame Tree Press','https://www.flametreepress.com/submissions/','Horror|Science fiction|Fantasy|Thriller'),
 ('Apep Press','https://apeppress.com/submissions/','Horror'),
 ('Screaming Eye Press','https://www.screamingeyepress.com/about/submissions/','Horror|Crime|Science fiction|Fantasy'),
 ('Uncharted Magazine','https://uncharted.submittable.com/submit','Science fiction|Fantasy|Thriller|Mystery|Horror'),
 ('The Fabulist','https://fabulistmagazine.com/about/submissions/','Fantasy|Speculative fiction'),
 ('Whisper House Press','https://whisperhousepress.com/whisper-house-press-hq/whisper-house-press-submissions/','Horror'),
]

def independent_profile(name, page):
    t=' '.join(page.lower().split())
    if name=='Apep Press':
        if re.search(r'currently open to submissions for horror novelettes, novellas, and novels',t) and not re.search(r'book submissions.{0,60}closed',t):
            return 'open','Official book submissions explicitly open for horror novelettes, novellas and novels'
        return 'review','Book and anthology windows must be checked separately'
    if name=='Screaming Eye Press':
        if re.search(r'submission status:\s*open',t) and 'short fiction' in t and not re.search(r'submission status:\s*closed',t):
            return 'open','Official submission status open; short fiction explicitly welcomed'
        return 'review','Current story availability not established'
    if name=='Uncharted Magazine':
        if 'all fiction categories are open year round' in t and 'science fiction/fantasy short story' in t and not re.search(r'(?:fiction categories|fiction submissions) (?:are )?(?:currently )?closed',t):
            return 'open','Official Submittable page states fiction categories open year round'
        return 'review','Submittable fiction availability not established'
    if name in ('Whisper House Press','The Fabulist','Flame Tree Press'):
        return 'review','Multiple categories or reading windows; verify individual fiction call'
    return None

PORTALS={'Nightmare':'https://adamant.moksha.io/publication/nightmare','Lightspeed':'https://adamant.moksha.io/publication/lightspeed','Apex Magazine Flash Fiction':'https://apexbookcompany.moksha.io/publication/apex-magazine-flash-fiction'}

def portal_status(text):
    # Category status is authoritative only when its scope is clear.
    t=' '.join(text.lower().split())
    opened=bool(re.search(r'currently open to submissions',t))
    closed=bool(re.search(r'currently closed to submissions',t))
    if closed and not opened: return 'closed','Portal displays closed status and no open category'
    if opened: return 'review','Portal has an open category; confirm fiction type and eligibility directly'
    return None

class Page(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True); self.parts=[]; self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style','noscript','del','s','strike'): self.skip+=1
    def handle_endtag(self,tag):
        if tag in ('script','style','noscript','del','s','strike'): self.skip=max(0,self.skip-1)
    def handle_data(self,data):
        if not self.skip: self.parts.append(data)
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':AGENT})
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req,timeout=15) as r: return r.read(1500000).decode('utf-8','replace')
        except (urllib.error.URLError,TimeoutError,ConnectionResetError) as e:
            message=str(e).lower()
            transient=(isinstance(e,urllib.error.HTTPError) and e.code in (502,503,504) and not e.headers.get('Retry-After')) or (not isinstance(e,urllib.error.HTTPError) and any(x in message for x in ('unexpected_eof_while_reading','timed out','connection reset')))
            if not transient or attempt: raise
            time.sleep(2)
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
def base_classify(text, name=''):
    t=text.lower().replace('’', "'")
    # Conditional statements are not evidence of current availability.
    t=re.sub(r'\b(?:if|when)\b[^.!?]{0,100}\b(?:closed|open)\b[^.!?]*', '', t)
    closed=re.search(r"\b(?:fiction submissions (?:are )?(?:currently )?closed|not currently accepting (?:fiction|short fiction|submissions)|closed to (?:fiction )?submissions|(?:we are|we're|submissions are) currently closed(?: to submissions)?)\b",t)
    opened=re.search(r"\b(?:fiction submissions (?:are )?(?:currently )?open|currently accepting (?:short )?fiction submissions|(?:fiction )?submissions (?:are )?open (?:year.round|all year)|(?:we accept|we read) (?:fiction|short stories|submissions) (?:year.round|throughout the year)|we are currently accepting submissions)\b",t)
    if closed and opened: return 'review','Conflicting availability statements'
    if closed: return 'closed',closed.group(0)
    if opened: return 'open',opened.group(0)
    # Explicit submission instructions suggest availability, but do not confirm it.
    hints={'Clarkesworld':r'online submissions system|submit your stories','Asimov’s':r'online submissions form for fiction','Analog':r'online submissions (?:system|form)','Alfred Hitchcock’s Mystery Magazine':r'online submissions (?:system|form)','Ellery Queen’s Mystery Magazine':r'online submissions (?:system|form)'}
    m=re.search(hints.get(name,r'(?!)'),t)
    if m: return 'likely',m.group(0)+'; current window not confirmed'
    return 'review','No explicit current fiction availability found'

# Profiles are evaluated against freshly fetched official text, never hard-coded open.
def classify(text, name=''):
    t=' '.join(text.lower().replace('’', "'").split())
    status,evidence=base_classify(text,name)
    if status in ('closed','open') or evidence.startswith('Conflicting'): return status,evidence
    if re.search(r"\b(?:submissions? (?:are |is )?(?:temporarily |currently )?closed|not accepting submissions|on hiatus|submission period has ended)\b",t):
        return 'review','Possible closure; check scope on official page'
    d=dt.date.fromisoformat(TODAY)
    if name=='Wigleaf' and 'final seven days' in t and 'not open in december' in t:
        import calendar
        if d.month==12: return 'closed','Official schedule excludes December'
        active=(d.month in (11,4) and 8<=d.day<=14) or (d.month in (8,9,10,1,2,3) and d.day>calendar.monthrange(d.year,d.month)[1]-7)
        return ('likely','Official reading schedule; submission cap may close early') if active else ('closed','Outside published reading schedule')
    if name=='SmokeLong Quarterly' and 'november 16' in t and 'february 15' in t and 'may 15' in t and 'august 15' in t:
        active=(d.month,d.day)>=(11,16) or (d.month,d.day)<=(2,15) or (5,15)<=(d.month,d.day)<=(11,15)
        return ('likely','Within published general reading schedule; portal not checked') if active else ('closed','Outside general reading schedule')
    if name=='Beneath Ceaseless Skies' and 'send your email to' in t and 'submission' in t:
        return 'likely','Official guidelines provide fiction submission by email'
    if re.search(r"\b(?:we (?:accept|welcome|consider) (?:unsolicited |original |previously unpublished )?(?:short stories|short fiction|fiction submissions)|submit (?:your |a )?(?:story|fiction|manuscript) (?:via|through|using|to))\b",t):
        return 'likely','Official guidelines indicate fiction submission route; current window unconfirmed'
    return status,evidence

# Candidate public feeds. Announcements are leads, never certified open.
FEEDS=[('Horror Tree','https://horrortree.com/feed/'),('Authors Publish','https://authorspublish.com/feed/'),('Publishing ... and Other Forms of Insanity','https://publishedtodeath.blogspot.com/feeds/posts/default?alt=rss')]
FEEDS += [('Horror Tree submission calls','https://horrortree.com/category/submissions/feed/'),('Authors Publish submission calls','https://authorspublish.com/category/submissions/feed/')]

def canonical_link(url):
    u=urllib.parse.urlsplit(url)
    q=urllib.parse.parse_qsl(u.query,keep_blank_values=True)
    q=[(k,v) for k,v in q if not k.lower().startswith('utm_') and k.lower() not in ('fbclid','gclid')]
    return urllib.parse.urlunsplit((u.scheme.lower(),u.netloc.lower(),u.path.rstrip('/') or '/',urllib.parse.urlencode(sorted(q)),''))

def discover(existing):
    known={canonical_link(r['url']) for r in existing.values() if r.get('kind')=='lead' and r.get('url')}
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
                link=canonical_link(link)
                if link in known: continue
                known.add(link)
                ident='lead-'+hashlib.sha256(link.encode()).hexdigest()[:20]
                existing.setdefault(ident,dict(id=ident,name=title,url=link,genres=['Unclassified'],minWords=None,maxWords=None,paid=None,payment=None,fee=None,deadline=None,verified=None,status='review',added=TODAY,source=source,published=published.isoformat(),kind='lead'))
            print('Feed checked:',source)
        except Exception as e: print('Feed unavailable:',source,str(e))


def extract(text):
    """Conservative extraction; conflicting matches are omitted."""
    out={}
    def unique(pattern):
        matches=list(re.finditer(pattern,text,re.I))
        vals={m.group(0).lower() for m in matches}
        return matches[0] if len(vals)==1 else None
    m=unique(r'\b([\d,]+)\s*(?:–|—|-|to)\s*([\d,]+)\s+words\b')
    if m:
        a,b=[int(x.replace(',','')) for x in m.groups()]
        if 0<a<=b<=1000000: out.update(minWords=a,maxWords=b)
    # Extract explicit one-sided limits only when no complete range was found.
    if 'minWords' not in out and 'maxWords' not in out:
        for key,pattern in [('maxWords',r'\b(?:up to|no more than|maximum(?: of)?|at most)\s+([\d,]+)\s+words\b'),('minWords',r'\b(?:at least|minimum(?: of)?|no fewer than)\s+([\d,]+)\s+words\b')]:
            match=unique(pattern)
            if match:
                n=int(match.group(1).replace(',',''))
                if 0<n<=1000000: out[key]=n
        if out.get('minWords',0)>out.get('maxWords',1000000):
            out.pop('minWords',None); out.pop('maxWords',None)
    m=unique(r'\b(?:pay(?:s|ment)?\s*(?:is|of|:)?\s*)(?:\$\s*\d+(?:\.\d+)?|\d+(?:\.\d+)?\s*(?:cents|¢))\s*(?:per word|/word)')
    if m and not re.search(r'\b(?:unpaid|no payment|non-paying|prize|winner)\b',text,re.I): out.update(payment=m.group(0),paid=True)
    flat=unique(r'\b(?:pay(?:s|ment)?\s*(?:is|of|:)?\s*)?\$\s*\d+(?:\.\d+)?\s*(?:USD\s*)?per\s+(?:accepted\s+)?(?:story|piece|manuscript)\b')
    if flat and not m and not re.search(r'\b(?:prize|winner|unpaid|non-paying|reprints)\b',text,re.I): out.update(payment=flat.group(0),paid=True)
    if re.search(r'\b(?:no submission fees?|no reading fees?|no entry fees?)\b',text,re.I) and not re.search(r'\b(?:submission|reading|entry) fee\s*(?:of|is|:)?\s*\$',text,re.I): out['fee']=0
    fee=unique(r'\b(?:submission|reading|entry) fee\s*(?:of|is|:)?\s*\$\s*(\d+(?:\.\d{1,2})?)')
    if fee and 'fee' not in out and not re.search(r'\b(?:free|waived|waiver|no fee|optional)\b',text,re.I): out['fee']=float(fee.group(1))
    for key,term in [('reprints','reprints'),('simultaneous','simultaneous submissions')]:
        yes=re.search(r'\b'+term+r'\s+(?:are\s+)?(?:accepted|allowed|welcome)\b',text,re.I)
        no=re.search(r'\b(?:no '+term+r'|'+term+r'\s+(?:are\s+)?not\s+(?:accepted|allowed))\b',text,re.I)
        if bool(yes)!=bool(no): out[key]='Yes' if yes else 'No'
    for key,label in [('deadline',r'(?:submission deadline|submissions close|deadline)'),('opens',r'(?:submissions open|submission period opens)')]:
        m=unique(label+r'\s*(?:is|on|:)?\s*([A-Za-z]+\s+\d{1,2},?\s+20\d{2})')
        if m:
            for fmt in ('%B %d %Y','%b %d %Y'):
                try: out[key]=dt.datetime.strptime(m.group(1).replace(',',''),fmt).date().isoformat(); break
                except ValueError: pass
    # Only clear mandatory phrases; don't treat optional paid feedback as a fee.
    if out.get('fee',0)>0:
        out['feeRequired']=True
    elif out.get('fee')==0:
        out['feeRequired']=False
    elif re.search(r'\b(?:a |the )?(?:submission|reading|entry|publication|processing) fee is required\b|\b(?:must|required to) purchase (?:a |an |the )?(?:copy|book|subscription)\b',text,re.I) and not re.search(r'\b(?:optional|waiver|waived|free submissions?|no (?:submission|reading|entry) fees?)\b',text,re.I):
        out['feeRequired']=True
    return out


# Individual anthology announcements: retain source provenance and never infer open status.
def anthology_title(title):
    return bool(re.search(r'\banthology\b',title,re.I) and not re.search(r'\b(?:anthologies|roundup|round-up|weekly|monthly|list of|\d+\s+(?:calls|markets|antholog))\b',title,re.I))

def anthology_genres(title):
    patterns={'Horror':r'horror|ghost stories|folk horror|supernatural horror','Dark fantasy':r'dark fantasy','Supernatural':r'supernatural fiction|supernatural stories','Science fiction':r'science fiction|sci-fi|space opera','Fantasy':r'fantasy','Mystery':r'mystery|detective','Thriller':r'thriller','Crime':r'crime|noir','Romance':r'romance','Historical fiction':r'historical fiction','Western':r'western fiction|western stories','Literary fiction':r'literary fiction','Speculative fiction':r'speculative fiction','Adventure':r'adventure fiction|adventure stories','Flash fiction':r'flash fiction|microfiction|drabbles?','Young adult':r'young adult|YA fiction'}
    return [g for g,pat in patterns.items() if re.search(r'\b(?:'+pat+r')\b',title,re.I)] or ['Unclassified']

def enrich_anthologies(existing):
    # Limit additional requests per run. Older leads are retained for favorites/history.
    candidates=[r for r in existing.values() if r.get('kind')=='lead' and r.get('published') and 0 <= (dt.date.fromisoformat(TODAY)-dt.date.fromisoformat(r['published'])).days <=30 and (anthology_title(r['name']) or (re.search(r'\b(?:call for submissions|open call|submission call|novella|novel|drabble|flash fiction)\b',r['name'],re.I) and not re.search(r'\b(?:roundup|round-up|weekly|monthly|\d+\s+(?:calls|markets|publishers))\b',r['name'],re.I)))]
    seen={}
    for r in sorted(candidates,key=lambda x:x['published'],reverse=True):
        r['genres']=anthology_genres(r['name'])
        r['publicationType']='Anthology announcement' if anthology_title(r['name']) else 'Submission announcement'
        # Only merge identical normalized titles, not merely similar themes.
        key=re.sub(r'[^a-z0-9]+',' ',r['name'].lower()).strip()
        if key in seen and r['url']==seen[key]['url']:
            r['duplicateOf']=seen[key]['id']; continue
        seen[key]=r
    for r in sorted(candidates,key=lambda x:x.get('anthologyChecked',''))[:12]:
        if r.get('duplicateOf'): continue
        r['anthologyChecked']=TODAY
        try:
            page=fetch(r['url'])
            # Announcement pages may contain other calls, so extracted fields are hints only.
            fields=extract(page)
            r['announcementHints']=fields
            r['sourceHealth']='reachable'
            print('Anthology announcement checked:',r['name'],fields)
        except Exception as e:
            r['sourceHealth']='unavailable'; r['sourceError']=str(e); print('Anthology unavailable:',r['name'],str(e))


DIRECTORY='https://duotrope.com/duosuma/submit/opportunities/fiction'
class Links(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True); self.links=[]; self.href=None; self.words=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a': self.href=dict(attrs).get('href'); self.words=[]
    def handle_data(self,data):
        if self.href: self.words.append(data)
    def handle_endtag(self,tag):
        if tag=='a' and self.href:
            self.links.append((self.href,' '.join(' '.join(self.words).split()))); self.href=None

def discover_portals(existing):
    try:
        parser=Links(); parser.feed(permitted_get(DIRECTORY)); count=0; seen=set()
        for href,title in parser.links:
            url=urllib.parse.urljoin(DIRECTORY,href)
            u=urllib.parse.urlsplit(url)
            # Only individual Duosuma project submission links, not navigation or profiles.
            if u.scheme!='https' or u.netloc not in ('duotrope.com','www.duotrope.com'): continue
            if not re.search(r'/duosuma/(?:submit|project)/[^/]+',u.path,re.I): continue
            if re.search(r'/duosuma/submit/(?:opportunities|calendar|login|register|help|about)(?:/|$)',u.path,re.I): continue
            if not re.search(r'-[A-Za-z0-9]{4,}$',u.path) and not re.search(r'\d',u.path): continue
            if len(title)<3 or len(title)>180: continue
            if title.lower() in ('submit','submit now','learn more','read more','details'): continue
            url=urllib.parse.urlunsplit((u.scheme,u.netloc,u.path,u.query,''))
            if url in seen: continue
            seen.add(url); ident='portal-'+hashlib.sha256(url.encode()).hexdigest()[:20]
            row=existing.setdefault(ident,dict(id=ident,name=title,url=url,genres=anthology_genres(title),kind='portalLead',added=TODAY,creationDateV21=True,firstSeenUnknown=False))
            row.update(source='Duosuma public fiction directory',submissionUrl=url,lastListed=TODAY)
            if not row.get('individualChecked'):
                row.update(status='review',sourceHealth='unknown',verified=None,evidence='Directory listing only; individual page not checked')
            count+=1
            if count>=180: break
        print('Directory candidate links:',count)
    except Exception as e: print('Directory unavailable:',str(e))

    # Directory presence is not a successful individual source check.
    for row in existing.values():
        if row.get('kind')=='portalLead' and not row.get('individualChecked'):
            row.update(status='review',sourceHealth='unknown',verified=None)

PORTAL_BATCH=40
PORTAL_MAX_AGE=7

def individual_status(page):
    t=' '.join(page.lower().split())
    fiction=bool(re.search(r'\b(?:fiction|short stories|novellas?|novels?|drabbles?)\b',t))
    if not fiction: return 'review','Fiction eligibility not established on individual page'
    closed=re.search(r'\b(?:not (?:currently )?accepting submissions|submissions (?:are )?(?:currently )?closed|currently closed to submissions|submission period has ended)\b',t)
    opened=re.search(r'\b(?:currently accepting submissions|currently open (?:for|to) submissions|submissions are currently open|fiction submissions are (?:currently )?open)\b',t)
    if closed and opened: return 'review','Conflicting portal availability statements'
    if closed: return 'closed',closed.group(0)
    if opened: return 'likely',opened.group(0)+'; verify category and eligibility on portal'
    return 'review','No explicit current availability on individual page'

class CallSections(HTMLParser):
    """Collect heading-scoped calls and their submit links, not whole-page keywords."""
    def __init__(self):
        super().__init__(convert_charrefs=True); self.sections=[]; self.current=None; self.heading=None; self.anchor=None; self.skip=0
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag in ('script','style','noscript','del'): self.skip+=1
        if self.skip: return
        if tag in ('h1','h2','h3','h4'):
            self.heading=tag; self.current={'title':[], 'body':[], 'links':[]}; self.sections.append(self.current)
        if tag=='a' and self.current is not None: self.anchor=[d.get('href',''),[]]
        if self.heading and tag in ('span','i','img'):
            for k in ('title','aria-label','alt'):
                if d.get(k): self.current['title'].append(d[k])
    def handle_endtag(self,tag):
        if tag in ('script','style','noscript','del'): self.skip=max(0,self.skip-1); return
        if self.skip: return
        if tag==self.heading: self.heading=None
        if tag=='a' and self.anchor is not None:
            self.current['links'].append(self.anchor); self.anchor=None
    def handle_data(self,data):
        if self.skip or self.current is None: return
        self.current['title' if self.heading else 'body'].append(data)
        if self.anchor is not None: self.anchor[1].append(data)

def category_fee(title):
    """Parse a fee badge only from a single category heading, not its mixed body."""
    pattern=r"\bfee\s*:\s*(?:(USD|GBP|EUR|CAD|AUD|NZD|INR|ZAR|JPY|CHF|SEK|NOK|DKK|HKD|SGD)\s*)?(US\$|CA\$|A\$|NZ\$|[$£€¥])?\s*(\d+(?:[.,]\d{1,2})?)(?![\d.,])"
    found=set()
    for m in re.finditer(pattern,title,re.I):
        code,symbol,amount=m.groups()
        if not code and not symbol: continue
        if not code: code={'£':'GBP','€':'EUR','US$':'USD','CA$':'CAD','A$':'AUD','NZ$':'NZD'}.get(symbol)
        found.add((float(amount.replace(',','.')),code.upper() if code else None))
    if len(found)==1:
        amount,code=found.pop()
        return dict(fee=amount,feeCurrency=code,feeRequired=amount>0,feeEvidence='Explicit category fee badge')
    if not found and re.search(r'\bfee\s*:\s*(?:none|free|no fee)\b',title,re.I):
        return dict(fee=0,feeCurrency=None,feeRequired=False,feeEvidence='Explicit category fee badge')
    if not found and re.search(r'\b(?:charges fees|fee required|mandatory (?:submission |reading |entry )?fee|fee-based|purchase required)\b',title,re.I) and not re.search(r'\b(?:no fees?|free|optional)\b',title,re.I):
        return dict(feeRequired=True,feeEvidence='Explicit category fee or purchase requirement')
    return {}

def portal_identity(existing,parent,title,target):
    # Fees and Open badges change; the form URL identifies the underlying call.
    same=[x for x in existing.values() if x.get('parentPortal')==parent and x.get('submissionUrl')==target]
    if same:
        same.sort(key=lambda x:(x.get('added') or '9999',x['id']))
        for duplicate in same[1:]:
            duplicate.update(status='review',verified=None,duplicateOf=same[0]['id'],evidence='Duplicate form; see original listing')
        return same[0]['id']
    return 'call-'+hashlib.sha256((parent+'|'+title).encode()).hexdigest()[:20]

def migrate_portal_fees(existing):
    for r in existing.values():
        if r.get('kind') not in ('portalCall','portalLead'): continue
        if r.get('duplicateOf'): r.update(status='review',verified=None)
        # Backfill captured badges even when a portal was not in today's batch.
        fields=category_fee(r.get('name',''))
        if fields:
            r.update(fields)
            r['extractedKeys']=list(set(r.get('extractedKeys',[]))|set(fields))
        # Directory-backed payment status, distinct from the official fee badge.
        name=r.get('name','').split(' — ',1)[0]
        directory={'Bristol Noir':'https://duotrope.com/magazine/bristol-noir-34326','Bristol Futurist':'https://duotrope.com/magazine/bristol-futurist-36196'}
        if name in directory and 0 <= (dt.date.fromisoformat(TODAY)-dt.date(2026,12,6)).days <=90:
            if r.get('fee')!=0:
                r['feeRequired']=True
                r.setdefault('feeEvidence','Directory reports mandatory fees or purchases')
                r['extractedKeys']=list(set(r.get('extractedKeys',[]))|{'feeRequired','feeEvidence'})
            if r.get('paid') is None or r.get('paymentEvidence')=='Directory profile reports no monetary payment':
                r.update(paid=False,payment='Unpaid (directory reports)',paymentSource=directory[name],paymentEvidence='Directory profile reports no monetary payment')
                r['extractedKeys']=list(set(r.get('extractedKeys',[]))|{'paid','payment','paymentSource','paymentEvidence'})
        elif r.get('paymentEvidence')=='Directory profile reports no monetary payment':
            if r.get('feeEvidence')=='Directory reports mandatory fees or purchases':
                r.pop('feeRequired',None); r.pop('feeEvidence',None)
            for k in ('paid','payment','paymentSource','paymentEvidence'): r[k]=None

def source_failure_kind(message):
    t=str(message or '').lower()
    if 'robots' in t: return 'Robots exclusion'
    if re.search(r'\b(?:404|410)\b',t): return 'Page not found / gone'
    if re.search(r'\b(?:401|403)\b',t): return 'Access restricted'
    if re.search(r'\b429\b',t): return 'Rate limited'
    if re.search(r'\b5\d\d\b',t): return 'Temporary server error'
    if 'timed out' in t or 'timeout' in t: return 'Timeout'
    if 'unexpected_eof_while_reading' in t: return 'TLS connection interrupted'
    if 'certificate' in t or 'ssl' in t: return 'TLS / certificate error'
    if 'name or service not known' in t or 'name resolution' in t or 'getaddrinfo' in t: return 'DNS / domain lookup'
    if 'connection' in t or 'network' in t: return 'Connection failure'
    return 'Unclassified failure'

def tag_source_failures(existing):
    for r in existing.values():
        if r.get('sourceHealth')=='unavailable':
            r['sourceFailure']=source_failure_kind(r.get('sourceError') or r.get('evidence'))
        else:
            r.pop('sourceFailure',None); r.pop('sourceError',None)
        if r.get('portalHealth')!='unavailable': r.pop('portalFailure',None)


def clean_category_title(title):
    """Strip only recognizable trailing portal badges, never the actual call name."""
    t=re.sub(r'\s+Tips are always voluntary and never required\s+Tip Jar Option\b','',title,flags=re.I)
    t=re.sub(r'\s+Tip Jar Option\b','',t,flags=re.I)
    t=re.sub(r'\s+(?:Open|Closed|Upcoming)\s*$','',t,flags=re.I)
    t=re.sub(r'\s+Fee\s*:\s*(?:[A-Z]{3}\s*)?(?:US\$|CA\$|A\$|NZ\$|[$£€¥])?\s*\d+(?:[.,]\d+)?\s*$','',t,flags=re.I)
    return re.sub(r'\s+Free\s*$','',t,flags=re.I).strip()

def fiction_scope(title):
    """Return fiction, non-fiction-only, or unknown; mixed calls remain eligible."""
    text=clean_category_title(title).lower().replace('‑','-').replace('–','-').replace('—','-')
    stripped=re.sub(r'\b(?:creative\s+non[-\s]?fiction|non[-\s]?fiction|cnf|fan fiction not accepted)\b',' ',text)
    positive=bool(re.search(r'\b(?:fiction|short stor(?:y|ies)|(?:horror|ghost|fantasy|mystery|crime) stor(?:y|ies)|novellas?|novels?|drabbles?|microfiction)\b',stripped))
    negative=bool(re.search(r'\b(?:non[-\s]?fiction|cnf|poetry|poems?|essays?|visual art|photography|book reviews?|screenplays?|scripts?|interviews?|translations|artwork)\b',text))
    if positive: return 'fiction'
    return 'non-fiction-only' if negative else 'unknown'

def title_requirements(title):
    t=clean_category_title(title)
    fields={}
    # Category titles are more reliable than the surrounding project text.
    m=re.search(r'\b(?:exactly|precisely)\s+([\d,]+)\s+words\b|\b(?:stories|fiction|drabbles)\s+of\s+([\d,]+)\s+words\b',t,re.I)
    if m:
        n=int(next(x for x in m.groups() if x).replace(',',''))
        if 0<n<=1000000: fields.update(minWords=n,maxWords=n)
    m=re.search(r'\b([\d,]+)[- ]words?\s+(?:max(?:imum)?|or fewer|or less)\b',t,re.I)
    if m:
        n=int(m[1].replace(',',''))
        if 0<n<=1000000:
            fields['maxWords']=n
            if not re.search(r'\b(?:exactly|precisely)\b',t,re.I): fields.pop('minWords',None)
    # Do not confuse a format (flash, drabble) with a genre.
    genres=[g for g in anthology_genres(t) if g not in ('Flash fiction','Unclassified')]
    if re.search(r'\bdark fantasy\b',t,re.I):
        genres=[g for g in genres if g!='Fantasy']+['Dark fantasy']
    if re.search(r'\b(?:all genres|any genre)\b',t,re.I): genres=['All genres']
    if genres: fields['genres']=list(dict.fromkeys(genres))
    return fields

def quality_cleanup(existing):
    # Non-destructive: preserve all IDs, URLs, and history for auditability.
    for r in existing.values():
        r.pop('qualityExcluded',None)
        r.pop('qualityReason',None)
        if r.get('qualityDuplicate'):
            r.pop('duplicateOf',None)
            r.pop('qualityDuplicate',None)
        if r.get('kind')=='portalCall':
            raw=r.get('categoryTitle') or r.get('name','').split(' — ',1)[-1]
            r['categoryTitle']=raw
            parent=existing.get(r.get('parentPortal'),{})
            publisher=parent.get('name') or r.get('name','').split(' — ',1)[0]
            r['displayName']=publisher+' — '+clean_category_title(raw)
            if fiction_scope(raw)=='non-fiction-only':
                r.update(qualityExcluded=True,qualityReason='Non-fiction-only category')
                continue
            hints=title_requirements(raw)
            for k in ('minWords','maxWords'):
                if k in hints: r[k]=hints[k]
            if hints.get('genres'): r['genres']=hints['genres']
            elif not r.get('genres') or set(r['genres'])<= {'Flash fiction','Unclassified'}:
                r['genres']=['Unclassified']
            if r.get('minWords') is not None and r.get('maxWords') is not None and r['minWords']>r['maxWords']:
                r['minWords']=r['maxWords']=None
            if re.search(r'\b(?:flash fiction|microfiction|drabbles?)\b',raw,re.I): r['storyFormat']='Flash / micro fiction'
    # Identical individual submission form: do not merge different categories
    # on a publisher's shared guidelines/landing page.
    groups={}
    for r in existing.values():
        if r.get('kind')=='portalCall' and r.get('submissionUrl') and not r.get('qualityExcluded'):
            groups.setdefault(canonical_link(r['submissionUrl']),[]).append(r)
    for rows in groups.values():
        rows.sort(key=lambda r:(r.get('status')!='open',r.get('verified')!=TODAY,bool(r.get('duplicateOf')),r.get('added') or '9999',r['id']))
        primary=rows[0]
        if primary.get('duplicateOf') in {r['id'] for r in rows}: primary.pop('duplicateOf',None)
        for r in rows[1:]:
            r.update(duplicateOf=primary['id'],qualityDuplicate=True,qualityReason='Same individual submission form')
    parents={r.get('parentPortal') for r in existing.values() if r.get('kind')=='portalCall' and not r.get('qualityExcluded') and not r.get('duplicateOf')}
    for r in existing.values():
        if r.get('kind')=='portalLead' and r['id'] in parents:
            r.update(qualityExcluded=True,qualityReason='Publisher project; individual categories listed separately')
    for ident in ('market-fractured-lit','market-craft'):
        if ident in existing:
            existing[ident].update(qualityExcluded=True,qualityReason='Parent guidelines; researched fiction categories listed separately')
    # Known same-scope legacy aliases; preserve distinct contests, postal routes and formats.
    aliases={'Uncharted Magazine — General fiction':'market-uncharted-magazine'}
    for r in existing.values():
        target=aliases.get(r.get('name'))
        if target in existing and r['id']!=target:
            r.update(duplicateOf=target,qualityDuplicate=True,qualityReason='Same regular fiction call as researched record')


def structured_calls(html,url):
    parser=CallSections(); parser.feed(html); calls=[]
    for section in parser.sections:
        title=' '.join(' '.join(section['title']).split()); body=' '.join(' '.join(section['body']).split())
        if not re.search(r'\bopen\b',title,re.I) or re.search(r'\b(?:closed|not open|upcoming|quick links)\b',title,re.I): continue
        if fiction_scope(title)!='fiction': continue
        if re.search(r'\b(?:not currently open|no longer open|opens soon|by invitation|invited authors only)\b',title+' '+body,re.I): continue
        if re.search(r'\b(?:invite only|invitation only|not accepting|closed to submissions|submissions (?:are )?closed)\b',title+' '+body,re.I): continue
        for href,label in section['links']:
            if ' '.join(' '.join(label).split()).lower() not in ('submit','submit now'): continue
            if not href or href.startswith('#'): continue
            target=urllib.parse.urljoin(url,href); u=urllib.parse.urlsplit(target)
            if u.scheme!='https' or u.netloc not in ('duotrope.com','www.duotrope.com'): continue
            fields=extract(title+' '+body)
            fields.update(scoped_requirements(title+' '+body,fields))
            fields.update(policy_fields(title+' '+body))
            fields.update(title_requirements(title))
            if re.search(r'\b(?:themed\b|theme\s*:|prompt\s*:)',title,re.I): fields['themeRequired']=True
            # Bare numbers are ambiguous; preserve explicit ranges and bounds.
            m=re.search(r'\b(?:exactly|precisely)\s+([\d,]+)\s+words\b',title,re.I)
            if m and 'minWords' not in fields and 'maxWords' not in fields:
                n=int(m[1].replace(',',''))
                if 0<n<=1000000: fields.update(minWords=n,maxWords=n)
            if re.search(r'\bFree(?:\s+Tips are always voluntary and never required\s+Tip Jar Option)?\s+Open\s*$',title,re.I) and not re.search(r'\b(?:fee required|charges fees)\b',title,re.I): fields.update(fee=0,feeRequired=False)
            fields.update(category_fee(title))
            if fields.get('deadline','9999')<TODAY or fields.get('opens','0000')>TODAY: continue
            calls.append((title,target,fields,body)); break
    return calls

def verify_individuals(existing):
    rows=[r for r in existing.values() if r.get('kind')=='portalLead']
    for r in existing.values():
        if r.get('kind')=='portalCall' and (not r.get('checked') or r['checked'] < (dt.date.fromisoformat(TODAY)-dt.timedelta(days=2)).isoformat()):
            r.update(status='review',verified=None,sourceHealth='unknown',evidence='Awaiting fresh category verification')
    queue=sorted((r for r in rows if r.get('structuredChecked')!=TODAY),key=lambda r:(r.get('structuredChecked') or '',r['id']))[:PORTAL_BATCH]
    for r in queue:
        r.update(individualChecked=TODAY,structuredChecked=TODAY,checked=TODAY)
        for old in existing.values():
            if old.get('parentPortal')==r['id']: old.update(status='review',verified=None,sourceHealth='unknown',evidence='Category not confirmed on latest check')
        try:
            html=permitted_get(r['url']); page=Page(); page.feed(html); plain=' '.join(page.parts)
            calls=structured_calls(html,r['url']); status,evidence=individual_status(plain)
            r.update(sourceHealth='reachable',status='review' if calls else status,verified=None,evidence=('Individual categories listed separately' if calls else evidence))
            for title,target,fields,body in calls:
                ident=portal_identity(existing,r['id'],title,target)
                child=existing.setdefault(ident,dict(id=ident,added=TODAY,creationDateV21=True,kind='portalCall',parentPortal=r['id']))
                for k in child.get('extractedKeys',[]): child[k]=None
                old_name=child.get('name'); new_name=r['name']+' — '+title
                if old_name and old_name!=new_name: child['previousNames']=list(dict.fromkeys(child.get('previousNames',[])+[old_name]))[-10:]
                child.update(fields); child.pop('duplicateOf',None); child.update(name=new_name,categoryTitle=title,url=r['url'],submissionUrl=target,genres=fields.get('genres',['Unclassified']),status='open',verified=TODAY,checked=TODAY,sourceHealth='reachable',source='Duosuma individual category',evidence='Fiction category explicitly marked Open with a submission link',extractedKeys=list(fields),detailsSource=r['url'],requirementsEvidence=(title+' '+body)[:1800])
            print('Structured portal:',r['name'],'confirmed categories:',len(calls))
        except Exception as e:
            r.update(status='review',sourceHealth='unavailable',verified=None,evidence=str(e),sourceError=str(e)); print('Structured portal unavailable:',r['name'],e)
    print('Structured portal checks:',len(queue),'of',len(rows))



def policy_fields(text):
    t=' '.join(text.lower().replace('’',"'").split())
    # Only explicit negative rules in confirmed category text; silence is unknown.
    if re.search(r"(?:no|do not accept|will not accept|will not consider|prohibit(?:s|ed)?)\s+(?:any\s+)?(?:works? |stories? |fiction |submissions? )?(?:written|created|generated|developed|assisted|co-written) (?:by|using|with) (?:generative )?ai",t) or re.search(r"\bno ai[- ](?:generated|assisted)\b",t):
        return {'aiPolicy':'Restricted — read exact publisher policy before submitting'}
    return {}

def scoped_requirements(text, fields):
    out={}
    # Only affirmative acceptance language; do not infer genres from incidental mentions.
    for sentence in re.split(r'[.!?;\n]',text):
        if not re.search(r'\b(?:accept|accepts|welcome|welcomes|seek|seeks|looking for|publish|publishes|consider|considers)\b',sentence,re.I): continue
        if re.search(r'\b(?:not|no|except|excluding|only if|previously|poetry|nonfiction|non-fiction)\b',sentence,re.I): continue
        if re.search(r'\b(?:all genres|any genre|fiction of any genre)\b',sentence,re.I): out['genres']=['All genres']; break
        genres=[g for g in anthology_genres(sentence) if g not in ('Unclassified','Flash fiction','Young adult')]
        if genres: out['genres']=sorted(set(out.get('genres',[])+genres))
    if not any(k in fields for k in ('minWords','maxWords')):
        matches=re.findall(r'\b([\d,]+)\s*(?:to|[-–—])\s*([\d,]+)[- ]word\b',text,re.I)
        bounds={(int(a.replace(',','')),int(b.replace(',',''))) for a,b in matches}
        if len(bounds)==1:
            a,b=bounds.pop()
            if 0<a<=b<=1000000: out.update(minWords=a,maxWords=b)
        if not bounds and not matches:
            limits={int(n.replace(',','')) for n in re.findall(r'\b(?:under|fewer than|less than)\s+([\d,]+)\s+words\b',text,re.I)}
            if len(limits)==1:
                n=limits.pop()
                if 1<n<=1000000: out['maxWords']=n-1
    return out

def enrich_open_categories(existing):
    # Revisit incomplete open categories, not unrelated publisher-wide guidelines.
    queue=sorted((r for r in existing.values() if r.get('kind')=='portalCall' and r.get('status')=='open' and (not r.get('genres') or r.get('genres')==['Unclassified'] or (r.get('minWords') is None and r.get('maxWords') is None)) and r.get('detailChecked')!=TODAY),key=lambda r:(r.get('detailChecked') or '',r['id']))[:25]
    for r in queue:
        r['detailChecked']=TODAY
        url=r.get('submissionUrl')
        if not url or url==r.get('url'): continue
        try:
            page=fetch(url)
            # A category-specific page must identify the same category; avoid login pages and mixed calls.
            title=clean_category_title(r.get('categoryTitle') or r['name'].split(' — ',1)[-1])
            if len(title)<8 or title.lower() not in page.lower() or re.search(r'\b(?:closed to submissions|not accepting submissions|submissions are closed)\b',page,re.I): continue
            if re.search(r'\b(?:poetry submissions|nonfiction submissions|contest submissions)\b',page,re.I): continue
            fields=extract(page); fields.update(scoped_requirements(page,fields))
            added={k:v for k,v in fields.items() if r.get(k) is None or (k=='genres' and r.get(k)==['Unclassified'])}
            if added:
                r.update(added); r['extractedKeys']=list(set(r.get('extractedKeys',[]))|set(added)); r['detailsSource']=url; r['requirementsEvidence']=page[:1800]; r['detailEnriched']=TODAY
        except Exception as e: print('Category detail unavailable:',r['name'],str(e))
    print('Category detail attempts:',len(queue))

# Researched category-specific requirements; availability remains independently monitored.
PROFILES = [
 dict(id='market-flash-fiction-online', name='Flash Fiction Online', url='https://ffo.submittable.com/submit', genres=['Fantasy','Horror','Science fiction','Literary fiction','Speculative fiction'], minWords=500,maxWords=1000,paid=True,payment='$100 per original story (2026)',fee=0,simultaneous='Yes', profileSource='https://www.patreon.com/flashfictiononline/posts/submission-open-149513801',profileDate='2026-12-06',profileNote='2026 terms from publisher announcement. General submissions closed December 3; planned reopening January 1, 2027; confirm new terms.',statusRule='ffo',submissionUrl='https://ffo.submittable.com/submit'),
 dict(id='profile-fractured-flash',name='Fractured Lit — Flash Fiction',url='https://fracturedlit.submittable.com/submit',genres=['Literary fiction'],minWords=401,maxWords=1000,paid=True,payment='$75 per original story',fee=0,simultaneous='Yes',reprints='Yes',profileSource='https://fracturedlit.submittable.com/submit',profileDate='2026-12-03',profileNote='Literary emphasis; speculative eligibility not established. Reprints unpaid.'),
 dict(id='profile-fractured-micro',name='Fractured Lit — Micro Fiction',url='https://fracturedlit.submittable.com/submit',genres=['Literary fiction'],maxWords=400,paid=True,payment='$50 per original story',fee=0,simultaneous='Yes',reprints='Yes',profileSource='https://fracturedlit.submittable.com/submit',profileDate='2026-12-03',profileNote='Literary emphasis; speculative eligibility not established. Reprints unpaid.')]

# Each record covers a single fiction category; unknown fees are deliberately null.
def research(ident,name,url,genres,notes,**fields):
    return dict(id=ident,name=name,url=url,genres=genres.split('|'),profileSource=fields.pop('profileSource',url),
                profileDate=fields.pop('profileDate','2026-12-06'),profileNote=notes,**fields)

PROFILES += [
 research('market-flash-fiction-magazine','Flash Fiction Magazine','https://flashfictionmagazine.com/submissions/','Unclassified','General flash; regular submissions are free; optional feedback fees separate. Directory reports unpaid; genre specifics not stated.',minWords=300,maxWords=1000,paid=False,payment='Unpaid (directory reports)',paymentSource='https://www.chillsubs.com/magazine/flash-fiction-magazine',fee=0,simultaneous='Yes',reprints='No',submissionUrl='https://flashfictionmagazine.com/general-submission-form/',statusRule='flashmag'),
 research('market-the-future-fire','The Future Fire','https://futurefire.net/guidelines/fiction.html','Speculative fiction','Progressive and socially aware speculative fiction; check editorial focus. No minimum; original or reprinted work.',maxWords=17500,paid=True,payment='$10 flash / $20 longer story',reprints='Yes',simultaneous='No',statusRule='futurefire'),
 research('market-the-dark','The Dark','https://www.thedarkmagazine.com/submission-guidelines/','Horror|Dark fantasy','Original fiction; reprints from qualifying print markets only.',minWords=2000,maxWords=6000,paid=True,payment='5 cents per word',reprints='Yes',simultaneous='No'),
 research('market-baffling','Baffling','https://www.bafflingmag.com/submissions','Science fiction|Fantasy|Horror','Queer speculative fiction; December 2026 theme: swamp. Check theme and future windows.',maxWords=1199,paid=True,payment='8 cents per word',reprints='No',simultaneous='Yes',eligibilityNote='Queer speculative fiction; current theme must fit',themeRequired=True,theme='Swamp (December 2026)',themeTags=['swamp','marsh','wetland','bog'],statusRule='baffling'),
 research('market-factor-four-magazine','Factor Four Magazine','https://factor4magazine.com/','Science fiction|Fantasy|Supernatural','Speculative flash; manager reports closure when offline. Original fiction only; AI-assisted work ineligible.',profileSource='https://factorfourmag.com/submissionsinfo/',maxWords=1000,paid=True,payment='11 US cents per word (published guidelines)',reprints='No',simultaneous='No',statusRule='factor',aiPolicy='AI writing or assistance restricted — check publisher rules'),
 research('market-small-wonders','Small Wonders','https://smallwondersmag.com/submissions/','Fantasy|Science fiction|Horror','Original flash; reprints have different length and pay. Poetry/art openings do not establish fiction availability.',maxWords=1000,paid=True,payment='10 cents per word',reprints='Yes',statusRule='small'),
 research('market-every-day-fiction','Every Day Fiction','https://everydayfiction.submittable.com/submit','All genres','General fiction queue; adult readership, no fan fiction; payment in Canadian dollars.',maxWords=1000,paid=True,payment='CAD $3 per story',submissionUrl='https://everydayfiction.submittable.com/submit/72094/regular-submissions',feeEvidence='Regular queue lists no amount; other submission types may charge; fee unconfirmed',reprints='No',simultaneous='No',statusRule='edf'),
 research('market-the-colored-lens','The Colored Lens','https://thecoloredlens.com/?page_id=137752','Speculative fiction|Dark fantasy|Fantasy|Science fiction|Historical fiction','Speculative element required; 500–5,000 preferred, not a minimum; payment varies by length.',maxWords=10000,paid=True,payment='$10 flash / $20 short story',statusRule='colored'),
 research('market-365tomorrows','365tomorrows','https://365tomorrows.com/submission/','Science fiction|Speculative fiction','Science-fiction focus; pure fantasy may be a poor fit. Original fiction only.',maxWords=600,paid=False,payment='Unpaid',fee=0,feeSource='https://www.chillsubs.com/magazine/365-tomorrows',feeEvidence='Directory lists no fee; official submission form has no fee displayed',conditionalGenres=['Dark fantasy','Fantasy','Horror','Supernatural'],reprints='No',statusRule='365'),
 research('market-hawthorn-ash','Hawthorn & Ash','https://ironfaeriepublishing.com/hawthorn-ash/','Fantasy|Speculative fiction|Horror','Annual anthology; no science fiction; up to one 500-word story and five drabbles. Deadline is AWST; general publisher guide asks authors to have a social media presence.',minWords=100,maxWords=500,paid=True,payment='AUD $1–$5 per piece (publisher stated range)',fee=0,feeSource='https://www.chillsubs.com/magazine/hawthorn-ash',feeEvidence='Directory lists no fee; publisher states no charge to publish and gives email route; confirm before sending',reprints='No',simultaneous='No',publicationType='Anthology',excludedGenres=['Science fiction'],eligibilityNote='Publisher asks for author social media presence; only 100-word drabbles or 500-word stories expressly described in submission cap; confirm intermediate lengths',statusRule='hawthorn'),
 research('market-the-dread-machine','The Dread Machine','https://www.thedreadmachine.com/submit/','Science fiction|Speculative fiction','Dark futuristic fiction; sword-and-sorcery is a hard sell. Original fiction length; reprints have separate terms.',maxWords=4000,reprints='Yes',simultaneous='Yes',eligibilityNote='Dark futuristic or slipstream focus',statusRule='dread'),
 research('market-apep-press','Apep Press','https://apeppress.com/submissions/','Horror','Long fiction only; whimsical dark fantasy excluded. Query with synopsis and first three chapters.',minWords=7500,maxWords=120000,paid=True,payment='$100 advance against royalties',simultaneous='Yes',publicationType='Book publisher'),
 research('market-flame-tree-press','Flame Tree Press','https://www.flametreepress.com/submissions/','Science fiction|Fantasy|Horror|Supernatural','Novel guidelines only; anthology calls are separate.',minWords=70000,maxWords=120000,publicationType='Book publisher'),
 research('market-smokelong-quarterly','SmokeLong Quarterly','https://www.smokelong.com/guidelines/','Literary fiction','General flash; free periods alternate with paid periods. Current fee not assumed.',maxWords=1000,paid=True,payment='$100 / $150 with audio',simultaneous='Yes',reprints='No'),
 research('market-uncharted-magazine','Uncharted Magazine','https://www.unchartedmag.com/submit/','Science fiction|Fantasy|Thriller|Mystery|Horror','Regular short fiction, not competitions; reprints unpaid.',minWords=1000,maxWords=5000,paid=True,payment='$200 original fiction',fee=0,reprints='Yes',simultaneous='Yes',statusRule='uncharted'),
 research('profile-craft-flash','CRAFT — Flash Fiction','https://www.craftliterary.com/submit/','Literary fiction','Literary craft emphasis; speculative genre acceptance not established. Regular submissions, not feedback or contests.',maxWords=1000,paid=True,payment='$100 original flash',fee=0,simultaneous='Yes',reprints='No',statusRule='craft'),
 research('profile-craft-short','CRAFT — Short Fiction','https://www.craftliterary.com/submit/','Literary fiction','Regular short fiction, not feedback or contests; literary emphasis.',minWords=1001,maxWords=6000,paid=True,payment='$200 original short fiction',fee=0,simultaneous='Yes',reprints='No',statusRule='craft'),
 research('market-mystery-tribune','Mystery Tribune','https://mysterytribune.submittable.com/submit','Crime|Mystery|Thriller|Suspense','Regular print/online fiction; no stated hard minimum or maximum; typical length 3,000–6,000 words. Payment not established.',reprints='No',simultaneous='Yes',statusRule='mysteryregular',submissionUrl='https://mysterytribune.submittable.com/submit/79921/fiction'),
 research('profile-mystery-tribune-flash','Mystery Tribune — Flash Fiction','https://mysterytribune.submittable.com/submit','Crime|Mystery|Thriller|Suspense','Website flash; dark crime, noir and suspense; unsolicited flash unpaid.',maxWords=999,paid=False,payment='Unpaid',simultaneous='Yes',reprints='No',statusRule='mysteryflash',submissionUrl='https://mysterytribune.submittable.com/submit/131578/flash-fiction'),
 research('market-dark-flash-fiction','Dark Flash Fiction','https://medium.com/dark-flash-fiction/submission-guidelines-for-dark-flash-fiction-46de3c7a4f50','Horror|Thriller|Dark fantasy','Medium publication; 500 words preferred. Payment and fee not stated.',maxWords=500,monitorMode='manual',monitorNote='Medium denied automated access; no independent official submission page verified. Check manually; current status unknown.'),
 research('market-tough','Tough','https://redneckpress.submittable.com/submit','Crime|Mystery','Regular crime short stories; speculative elements only when central to crime. Longer categories separate.',minWords=1500,maxWords=7500,statusRule='no_calls'),
 research('market-a-public-space','A Public Space','https://apublicspace.org/about/resources','Literary fiction','Official resources page lists periodic reading windows; current fiction window not established.',statusRule='aps'),
 research('market-the-fiction-desk','The Fiction Desk','https://www.thefictiondesk.com/submissions/short-story-submission-guidelines.php','All genres','Regular and themed short-story calls; submission fee per story. AI writing or AI grammar correction prohibited.',minWords=1000,maxWords=15000,paid=True,payment='GBP £25 per 1,000 words',fee=5,feeCurrency='GBP',feeRequired=True,monitorMode='fee-excluded',monitorNote='Publisher requires GBP £5 per story. Hidden from listings and matching until fee policy is reviewed.',aiPolicy='AI writing or assistance restricted — check publisher rules'),
 research('market-granta','Granta','https://granta.submittable.com/submit','Literary fiction','Regular full-length prose; limited waivers for low-income authors, not a generally free route.',profileSource='https://granta.com/submissions/',fee=3.50,feeCurrency='GBP',feeRequired=True,monitorMode='fee-excluded',monitorNote='Regular prose fee GBP £3.50; limited low-income waiver program. Hidden from listings and matching.'),
 research('market-the-georgia-review','The Georgia Review','https://thegeorgiareview.submittable.com/submit','Literary fiction','Regular online route charges $3 unless already a subscriber. Free postal route listed separately.',fee=3,feeCurrency='USD',feeRequired=True,monitorMode='fee-excluded',monitorNote='Online processing fee USD $3, except existing subscribers. Separate free postal record remains monitored.'),
 research('profile-georgia-review-postal','The Georgia Review — Postal Fiction','https://thegeorgiareview.submittable.com/submit','Literary fiction','Paper fiction submissions have no publisher fee; postage is the author’s responsibility. No current UGA students or AI-assisted writing. See paper instructions and address.',paid=True,payment='Pays contributors; verify fiction rate',fee=0,feeRequired=False,reprints='No',simultaneous='Yes',statusRule='georgia_postal',aiPolicy='AI writing or assistance restricted — check publisher rules'),
 research('market-west-branch','West Branch','https://westbranchsubmissions.bucknell.edu/','Literary fiction','Usual Aug 1–Apr 1 reading period; up to 30 prose pages or three flash pieces totaling under 15 pages. No AI-created or AI-developed work.',paid=True,payment='10 US cents per word, max $200',fee=0,feeSource='https://www.pw.org/literary_magazines/west_branch',feeEvidence='Publisher-supplied directory states no fee',reprints='No',simultaneous='Yes',statusRule='west_branch',aiPolicy='AI writing or assistance restricted — check publisher rules'),
 research('market-the-fabulist','The Fabulist','https://thefabulistwordsart.submittable.com/submit','Fantasy|Speculative fiction','Periodic calls for speculative work; no realist fiction. Check individual call and AI policy.',profileSource='https://fabulistmagazine.com/about/submissions/',paid=True,payment='$100 fiction honorarium (published guidelines)',statusRule='no_calls',aiPolicy='AI writing or assistance restricted — check publisher rules'),
 research('market-101-words','101 Words','https://101words.org/submit-your-stories/','All genres','Exactly 101 words excluding title. One submission per calendar month; no children’s fiction or erotica. Current general payment not established.',profileDate='2026-12-10',minWords=101,maxWords=101,fee=0,feeRequired=False,reprints='No',simultaneous='Yes',statusRule='words101'),
 research('market-midsummer-nights','Midsummer Nights','https://ironfaeriepublishing.com/midsummer-nights/','Fantasy|Speculative fiction|Horror','Online Shakespeare-inspired fiction; annual window closes in AWST. Publisher requests author social media presence; verify before submitting.',profileDate='2026-12-10',minWords=750,maxWords=1500,paid=True,payment='AUD $7.50–$15 per story (publisher stated range)',reprints='Yes',simultaneous='No',themeRequired=True,theme='Shakespeare-inspired speculative fiction',themeTags=['shakespeare','shakespearean'],eligibilityNote='Publisher requests author social media presence',statusRule='midsummer'),
 research('market-flash-point-science-fiction','Flash Point Science Fiction','https://flashpointsf.com/submissions/','Science fiction|Fantasy|Speculative fiction','Published guidelines state extended hiatus beginning November 7, 2026. Check for new reading period.',profileDate='2026-12-10',minWords=100,maxWords=1000,paid=True,payment='2 US cents per word',aiPolicy='AI-generated work prohibited; check exact policy',statusRule='flashpoint'),
 research('profile-phantom-pulse-contest-2026','The Phantom Pulse — December 2026 Flash Contest','https://www.thephantompulse.com/submissions/','Horror|Science fiction','Contest only, not the general magazine queue. One winner; listed payment applies to winner, not all entrants. Fee not stated. Deadline Pacific Time.',profileDate='2026-12-10',maxWords=1000,paid=None,payment='Winner: 5 US cents per word',reprints='No',simultaneous='No',publicationType='Contest',themeRequired=True,theme='Crowded spacecraft or inhabited alien world; space horror',themeTags=['crowded spaceship','crowded spacecraft','inhabited alien planet','crowded space station','space horror'],aiPolicy='AI-created or AI-developed work prohibited',statusRule='phantom2026'),
 research('market-100-word-story','100 Word Story','https://100wordstory.org/submit/','All genres','Exact 100 words; regular reading fee $2, limited free submissions for eligible underrepresented writers.',profileDate='2026-12-10',minWords=100,maxWords=100,fee=2,feeCurrency='USD',feeRequired=True,monitorMode='fee-excluded',monitorNote='USD $2 standard fee; eligibility-based waivers are not general fee-free access.'),
]

# v3.7: publisher-verified requirements, no automatic upgrade of open status.
PROFILES += [
 research('market-asimov-s','Asimov’s','https://asimovs.com/contact-us/writers-guidelines/','Science fiction','Character-focused science fiction. 1,000–20,000 words is the usual range, not a strict exclusion. No reprints or simultaneous submissions. Current fee not stated.',profileDate='2026-12-10',preferredMinWords=1000,preferredMaxWords=20000,paid=True,payment='8–10 US cents per word up to 7,500; 8 cents thereafter',reprints='No',simultaneous='No'),
 research('market-analog','Analog','https://analogsf.com/contact-us/writers-guidelines/','Science fiction','Regular science fiction; science or technology must be essential to the plot. Approximately 20,000 words for short fiction; serials are a separate category. Fee not stated.',profileDate='2026-12-10',preferredMaxWords=20000,paid=True,payment='8–10 US cents per word (short fiction)',simultaneous='No'),
 research('profile-analog-serial','Analog — Serials','https://analogsf.com/contact-us/writers-guidelines/','Science fiction','Serial fiction is separately described. Include synopsis and disclosure of publishing commitments. Current intake not independently confirmed.',profileDate='2026-12-10',minWords=40000,maxWords=80000,paid=True,payment='6 US cents per word',simultaneous='No',statusRule='analogserial'),
 research('market-ellery-queen-s-mystery-magazine','Ellery Queen’s Mystery Magazine','https://elleryqueenmysterymagazine.com/contact-us/writers-guidelines/','Mystery|Crime|Suspense','Preferred 2,500–8,000 words, but work outside that range is considered. Original fiction must not have been published in the US; check reprint eligibility and fee.',profileDate='2026-12-10',preferredMinWords=2500,preferredMaxWords=8000,paid=True,payment='6–8 US cents per word (original fiction)'),
 research('market-alfred-hitchcock-s-mystery-magazine','Alfred Hitchcock’s Mystery Magazine','https://alfredhitchcockmysterymagazine.com/contact-us/writers-guidelines/','Mystery|Crime|Thriller|Suspense','Crime or threat of crime must be central. Supernatural work only when crime is central; payment and length not explicitly stated on reviewed guidelines.',profileDate='2026-12-10',conditionalGenres=['Horror','Supernatural','Dark fantasy'],eligibilityNote='Crime or threat of crime must be central'),
 research('market-beneath-ceaseless-skies','Beneath Ceaseless Skies','https://www.beneath-ceaseless-skies.com/submissions/','Fantasy|Adventure','Literary adventure fantasy in a secondary or non-contemporary setting; contemporary urban fantasy excluded. Publisher announced a 15,000-word limit; no current fee explicitly verified.',profileDate='2026-12-10',maxWords=15000,paid=True,payment='8 US cents per word',eligibilityNote='Secondary-world or non-contemporary fantastical setting required'),
]

# Replace the parent market URL only where the reviewed page is explicitly the same scope.
# New market records retain stable IDs and are checked by the normal engine.
profile_markets={p['id']:p for p in PROFILES if p['id'].startswith('market-')}
SOURCES=[(n,profile_markets.get('market-'+re.sub(r'[^a-z0-9]+','-',n.lower()).strip('-'),{}).get('url',u),g) for n,u,g in SOURCES]
registered={'market-'+re.sub(r'[^a-z0-9]+','-',n.lower()).strip('-') for n,_,_ in SOURCES}
SOURCES += [(p['name'],p['url'],'|'.join(p['genres'])) for p in profile_markets.values() if p['id'] not in registered]

def researched_status(rule,page):
    if rule=='analogserial': return 'review','Separate serial guidelines; current serial intake not independently verified'
    t=' '.join(page.lower().replace('’',"'").split())
    closed=bool(re.search(r'(?:fiction|stories|submissions) (?:are )?(?:currently |temporarily )?closed|not (?:currently )?accepting (?:fiction|stories|submissions)|closed to (?:fiction|submissions)',t))
    if rule=='words101':
        if closed: return 'review','Possible closure; verify active form'
        if 'exactly 101 words' in t and 'submit my story' in t: return 'likely','Official regular submission form and exact length published; verify active intake'
        return 'review','Submission form not confirmed'
    if rule=='flashpoint':
        if 'extended hiatus starting november 7, 2026' in t and TODAY>='2026-11-07' and not re.search(r'(?:reopen|re-open|now open)',t): return 'closed','Publisher states extended hiatus'
        return 'review','Check current flash fiction reading window'
    if rule=='midsummer':
        if closed: return 'review','Possible closure; verify current window'
        if 'centered around the work of shakespeare' in t and 'january 15' in t and 'december 18' in t:
            md=TODAY[5:]
            if '01-15'<=md<'12-18': return 'likely','Within announced annual reading window; check AWST and active route'
            if md=='12-18': return 'likely','Closing day AWST; verify exact cutoff'
        return 'review','Current annual window not confirmed'
    if rule=='phantom2026':
        if 'flash fiction contest 2026' in t and 'december 15th, 2026' in t and 'december 1st, 2026' in t and 'too many people on this ship' in t:
            if TODAY<'2026-12-01': return 'upcoming','Published contest opening date'
            if TODAY<'2026-12-15': return 'likely','Published contest window; verify active form and theme'
            if TODAY=='2026-12-15': return 'likely','Closing day Pacific Time; confirm exact cutoff'
            return 'closed','Published 2026 contest deadline passed'
        return 'review','Current contest text not established'
    if rule=='ffo':
        if 'closed for general submissions' in t or 'no open calls for submissions' in t:
            return 'closed','Official submission portal reports no general calls'
        return 'review','Check live general submission category and new reading-period requirements'
    if rule=='small':
        # This page uses an explicit category list, so poetry/art alone is not open fiction.
        m=re.search(r'currently open for:(.*?)small wonders publishes',t)
        if m:
            return ('review','Fiction availability listed; verify actual category') if 'fiction' in m[1] else ('closed','Current category list excludes fiction')
    if rule=='factor' and (re.search(r'stories:\s*closed',t) or 'no new submissions are being accepted' in t or 'temporarily closed submissions' in t): return 'closed','Publisher manager explicitly reports no new submissions'
    if rule=='no_calls' and ('no open calls for submissions' in t or 'all submissions closed' in t): return 'closed','Official submission portal explicitly reports no open calls'
    if rule=='aps': return 'review','Reading periods are periodic; current fiction call not established'
    if rule=='georgia_postal':
        if closed: return 'review','Possible closure; confirm postal reading window'
        if 'august 15 to may 15' in t and 'paper submissions do not require a submission fee' in t:
            md=TODAY[5:]
            return ('likely','Within published postal reading period; confirm current postal instructions') if md>='08-15' or md<='05-15' else ('closed','Outside published postal reading period')
        return 'review','Postal schedule or fee policy not established'
    if rule=='west_branch':
        if closed: return 'review','Possible closure; confirm current reading period'
        if 'normally read unsolicited manuscripts between august 1st and april 1st' in t:
            md=TODAY[5:]
            return ('likely','Within normal reading period; confirm active fiction intake') if md>='08-01' or md<='04-01' else ('review','Outside normal reading period; verify current status')
        return 'review','Current reading period not established'
    if rule=='dread' and closed: return 'closed','Publisher marks submissions closed'
    if rule=='baffling' and 'december 2026' in t and 'swamp' in t and '15th' in t:
        if TODAY<'2026-12-08': return 'upcoming','Official December 8–15 window; verify theme'
        if TODAY>'2026-12-15': return 'review','Previously researched window ended; verify next call'
        return 'likely','Within announced December window; confirm active form and theme'
    if closed: return 'review','Possible closure or mixed categories on profile page'
    if rule=='edf' and 'ongoing submissions queue for regular submissions' in t and 'submit to regular submissions' in t: return 'open','Regular fiction submission queue listed'
    if rule=='365' and "we're open to submissions of original science or speculative fiction" in t: return 'open','Publisher explicitly accepts original speculative submissions'
    if rule=='craft' and 'creative categories are open year-round' in t and 'flash fiction, for work up to' in t: return 'open','Publisher lists year-round regular fiction'
    if rule=='uncharted' and 'all fiction categories are open year round' in t.replace('year-round','year round'): return 'open','Regular fiction categories listed as year-round'
    if rule=='mysteryregular' and 'submit to fiction' in t and 'no set maximum length or minimum length' in t: return 'likely','Regular fiction category listed; current window not explicit'
    if rule=='mysteryflash' and 'daily / flash fiction: all year round' in t and 'submit to flash fiction' in t: return 'open','Regular flash category listed year-round with submission action'
    if rule=='flashmag' and 'click here to start your submission' in t and 'we will never charge submission fees' in t: return 'likely','Official general submission route exists; current form availability not verified'
    if rule=='futurefire' and 'welcomes submissions of speculative fiction' in t and 'please send your story as an email attachment' in t: return 'likely','Official fiction guidelines provide email route; current window not explicit'
    if rule=='darkflash' and 'submissions are always open' in t: return 'open','Publisher explicitly lists always-open flash'
    if rule=='colored' and 'please submit to us using our google form' in t: return 'likely','Publisher provides fiction form; live availability not explicit'
    if rule=='hawthorn' and 'submissions are accepted every year from january 15' in t and 'december 18' in t and 'briar & bracken' in t:
        if TODAY<'2026-01-15': return 'upcoming','Published annual window not yet begun'
        if TODAY<'2026-12-18': return 'open','Published 2026 anthology window is active'
        if TODAY=='2026-12-18': return 'likely','Closing day in AWST; verify exact local time'
        return 'review','2026 anthology window ended; verify next volume'
    return 'review','Current category availability not established'

def apply_profiles(existing, page_cache=None):
    page_cache={} if page_cache is None else page_cache
    for p in PROFILES:
        r=existing.setdefault(p['id'],dict(id=p['id'],status='review',added=TODAY,creationDateV21=True))
        # Explicit null values prevent a different category's automatic extraction
        # from supplying a fee, limit, or payment to the researched category.
        for k in ('minWords','maxWords','preferredMinWords','preferredMaxWords','paid','payment','fee','simultaneous','reprints','eligibilityNote','excludedGenres','feeSource','feeEvidence','paymentSource','paymentEvidence','conditionalGenres','feeRequired','feeCurrency','monitorMode','monitorNote','themeRequired','theme','themeTags','aiPolicy'):
            r[k]=p.get(k)
        r.update(p)
        r.setdefault('publicationType','Magazine / journal')
        age=(dt.date.fromisoformat(TODAY)-dt.date.fromisoformat(p['profileDate'])).days
        r['profileStale']=age>90
        if age>90 and p.get('monitorMode')!='fee-excluded':
            for k in ('minWords','maxWords','preferredMinWords','preferredMaxWords','paid','payment','fee','simultaneous','reprints','feeSource','feeEvidence','paymentSource','paymentEvidence','feeRequired'): r[k]=None
            r['genres']=['Unclassified']
        if p.get('monitorMode'):
            r.update(status='review',verified=None,sourceHealth='unknown',evidence=p['monitorNote'],deadline=None,opens=None,monitorReviewed=p['profileDate'])
            r.pop('portalHealth',None); r.pop('portalFailure',None)
            continue
        r.pop('monitorReviewed',None)
        rule=p.get('statusRule')
        fractured=p['id'].startswith('profile-fractured-')
        if rule or fractured:
            r.update(status='review',verified=None,checked=TODAY,deadline=None,opens=None)
            try:
                if p['url'] not in page_cache: page_cache[p['url']]=fetch(p['url'])
                t=page_cache[p['url']]
                if isinstance(t,Exception): raise t
                r['sourceHealth']='reachable'
                if fractured:
                    n=' '.join(t.lower().split())
                    status,evidence='review','Regular category availability not established'
                    if 'both micro and flash categories are open year round' in n and 'do not charge any submission fees' in n and not re.search(r'(?:micro|flash) (?:fiction |categories )?(?:submissions )?(?:are |is )?(?:currently )?closed',n):
                        status,evidence='open','Official portal lists regular micro and flash categories year-round'
                else: status,evidence=researched_status(rule,t)
                r.update(status=status,evidence=evidence,verified=TODAY if status in ('open','closed') else None)
                if rule=='georgia_postal' and 'paper submissions do not require a submission fee' not in t.lower():
                    r['fee']=None; r['feeRequired']=None
                if rule=='ffo' and status=='closed' and 'january 1, 2027' in t.lower() and TODAY<'2027-01-01': r['opens']='2027-01-01'
                if rule=='midsummer' and status=='likely': r['deadline']=TODAY[:4]+'-12-18'
                if rule=='phantom2026' and status in ('likely','upcoming'): r.update(opens='2026-12-01',deadline='2026-12-15')
                if rule=='hawthorn' and status in ('open','likely'): r['deadline']='2026-12-18'
                if rule=='baffling' and status in ('upcoming','likely'):
                    r.update(opens='2026-12-08',deadline='2026-12-15')
            except Exception as e:
                page_cache[p['url']]=e
                r.update(sourceHealth='unavailable',evidence=str(e),sourceError=str(e))
    # Parent pages contain multiple categories, so never count them as separate open calls.
    for ident in ('market-fractured-lit','market-craft'):
        if ident in existing:
            existing[ident].update(status='review',verified=None,evidence='See category-specific profiles; parent is a reference only')


def validate_database(rows):
    if not isinstance(rows,list) or not rows:
        raise ValueError("Database is empty or not a list")
    ids=set()
    for r in rows:
        if not isinstance(r,dict) or any(not isinstance(r.get(k),str) or not r[k].strip() for k in ('id','name','url')):
            raise ValueError("Malformed database record")
        if r['id'] in ids:
            raise ValueError("Duplicate record ID: "+r['id'])
        ids.add(r['id'])
        if r.get('genres') is not None and (not isinstance(r['genres'],list) or not all(isinstance(g,str) for g in r['genres'])):
            raise ValueError("Invalid genres: "+r['id'])

def write_database(rows):
    validate_database(rows)
    fd,path=tempfile.mkstemp(prefix='.ledger-',suffix='.json',dir=P.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:
            json.dump(rows,f,ensure_ascii=False,indent=2,allow_nan=False)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
        os.replace(path,P)
    finally:
        if os.path.exists(path): os.unlink(path)

def main():
    rows=json.loads(P.read_text(encoding='utf-8'))
    validate_database(rows)
    # One-time migration: legacy market creation dates were unreliable.
    for r in rows:
        if r.get('kind')!='lead' and not r.get('creationDateV21'):
            r['firstSeenUnknown']=True
            r['added']=None
            r['creationDateV21']=True

    existing={r['id']:r for r in rows}
    prior_status={r['id']:r.get('status') for r in rows}
    for name,url,genres in SOURCES:
        ident='market-'+re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-')
        existing.setdefault(ident,dict(id=ident,name=name,url=url,genres=genres.split('|'),minWords=None,maxWords=None,paid=None,payment=None,fee=None,deadline=None,verified=None,status='review',added=TODAY))
        existing[ident]['url']=url
        existing[ident]['creationDateV21']=True
    discover(existing)
    enrich_anthologies(existing)
    discover_portals(existing)
    verify_individuals(existing)
    enrich_open_categories(existing)
    migrate_portal_fees(existing)
    page_cache={}
    for r in existing.values():
        if r.get('kind') in ('portalLead','portalCall') or r['id'].startswith('profile-'): continue
        if r.get('kind')=='lead':
            r['status']='closed' if r.get('duplicateOf') or (dt.date.fromisoformat(TODAY)-dt.date.fromisoformat(r['published'])).days>30 else 'review'
            continue
        if not r['id'].startswith('market-') and r.get('deadline') and r['deadline']<TODAY: r['status']='closed'; continue
        # Legacy markets without creation dates must not be counted as new.
        r.setdefault('firstSeenUnknown',not bool(r.get('added')))
        previous=r.get('status')
        if profile_markets.get(r['id'],{}).get('monitorMode'):
            # Preserve last actual check date; apply_profiles sets current manual disposition.
            continue
        r['checked']=TODAY
        try:
            page=fetch(r['url']); page_cache[r['url']]=page; r['sourceHealth']='reachable'
            status,evidence=classify(page, r['name'])
            profile=independent_profile(r['name'],page)
            if profile: status,evidence=profile
            if r['name'] in PORTALS:
                r['submissionUrl']=PORTALS[r['name']]
                try:
                    portal=portal_status(fetch(r['submissionUrl']))
                    if portal: status,evidence=portal
                    r['portalHealth']='reachable'
                except Exception as e:
                    r['portalHealth']='unavailable'; r['portalFailure']=str(e); print('Portal unavailable:',r['name'],str(e))
            if r['name']=='OTHERSIDE' and re.search(r'currently open to[^.]{0,100}original fiction',page,re.I) and not re.search(r'currently closed',page,re.I):
                status,evidence='open','Official guidelines explicitly list original fiction as currently open'

            if r['id'].startswith('market-'):
                for k in r.get('extractedKeys',[]): r[k]=None
                fields=extract(page); fields.update({k:v for k,v in scoped_requirements(page,fields).items() if k!='genres'}); r.update(fields); r['extractedKeys']=list(fields)
                if (r.get('deadline') and r['deadline']<TODAY) or (r.get('opens') and r['opens']>TODAY):
                    status='review'; evidence='Page contains a past deadline or future opening; scope uncertain'
                    r['deadline']=None; r['opens']=None
                if r['name'] in ('Apep Press','Whisper House Press','The Fabulist','Flame Tree Press','Uncharted Magazine'):
                    # Mixed categories: do not attach page-wide terms to one call.
                    for k in r.get('extractedKeys',[]): r[k]=None
                    r['extractedKeys']=[]
                r['detailsSource']='Automated extraction from guidelines; confirm before submitting'
            r['status']=status; r['evidence']=evidence; r['verified']=TODAY if evidence and status in ('open','closed') else None
        except Exception as e:
            page_cache[r['url']]=e
            for k in r.get('extractedKeys',[]): r[k]=None
            r['status']='review'; r['evidence']=str(e); r['verified']=None; r['sourceHealth']='unavailable'; r['sourceError']=str(e); print(r['name'],str(e))
        print(r['name'],r['status'],r.get('evidence'))
    apply_profiles(existing,page_cache)
    quality_cleanup(existing)
    for ident,r in existing.items():
        if r.get('status')!=prior_status.get(ident): r['statusChanged']=TODAY
        if r.get('status')=='open' and prior_status.get(ident)!='open': r['openedRecorded']=TODAY
    tag_source_failures(existing)
    from collections import Counter
    print('Open evidence by source:',dict(Counter(r.get('source','Official guidelines') for r in existing.values() if r.get('status')=='open')))
    print('Status totals:',dict(Counter(r.get('status') for r in existing.values())))
    write_database(list(existing.values()))
if __name__=='__main__': main()
