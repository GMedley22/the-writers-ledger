"""Personal fiction market monitor. Unknown is not open. No paid services."""
import hashlib, email.utils, xml.etree.ElementTree as ET
import datetime as dt, json, re, time, urllib.request, urllib.error, urllib.parse, urllib.robotparser
from html.parser import HTMLParser
from pathlib import Path
P=Path(__file__).with_name('submissions.json')
TODAY=dt.datetime.now(dt.timezone.utc).date().isoformat()
AGENT='WritersLedgerPersonalMonitor/3.2'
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
    if fee and 'fee' not in out and not re.search(r'\b(?:free|waived|waiver|no fee)\b',text,re.I): out['fee']=float(fee.group(1))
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
    return out


# Individual anthology announcements: retain source provenance and never infer open status.
def anthology_title(title):
    return bool(re.search(r'\banthology\b',title,re.I) and not re.search(r'\b(?:anthologies|roundup|round-up|weekly|monthly|list of|\d+\s+(?:calls|markets|antholog))\b',title,re.I))

def anthology_genres(title):
    patterns={'Horror':r'horror|ghost stories|folk horror|supernatural horror','Science fiction':r'science fiction|sci-fi|space opera','Fantasy':r'fantasy','Mystery':r'mystery|detective','Thriller':r'thriller','Crime':r'crime|noir','Romance':r'romance','Historical fiction':r'historical fiction','Western':r'western fiction|western stories','Literary fiction':r'literary fiction','Speculative fiction':r'speculative fiction','Adventure':r'adventure fiction|adventure stories','Flash fiction':r'flash fiction|microfiction|drabbles?','Young adult':r'young adult|YA fiction'}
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
            r['sourceHealth']='unavailable'; print('Anthology unavailable:',r['name'],str(e))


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

def structured_calls(html,url):
    parser=CallSections(); parser.feed(html); calls=[]
    for section in parser.sections:
        title=' '.join(' '.join(section['title']).split()); body=' '.join(' '.join(section['body']).split())
        if not re.search(r'\bopen\b',title,re.I) or re.search(r'\b(?:closed|not open|upcoming|quick links)\b',title,re.I): continue
        if not re.search(r'\b(?:fiction|short stor(?:y|ies)|horror stor(?:y|ies)|novellas?|novels?|drabbles?)\b',title,re.I): continue
        if re.search(r'\bnon[- ]?fiction\b',title,re.I) and not re.search(r'\b(?:short stories|novels?|novellas?|drabbles?)\b',title,re.I): continue
        if re.search(r'\b(?:not currently open|no longer open|opens soon|by invitation|invited authors only)\b',title+' '+body,re.I): continue
        if re.search(r'\b(?:invite only|invitation only|not accepting|closed to submissions|submissions (?:are )?closed)\b',title+' '+body,re.I): continue
        for href,label in section['links']:
            if ' '.join(' '.join(label).split()).lower() not in ('submit','submit now'): continue
            if not href or href.startswith('#'): continue
            target=urllib.parse.urljoin(url,href); u=urllib.parse.urlsplit(target)
            if u.scheme!='https' or u.netloc not in ('duotrope.com','www.duotrope.com'): continue
            fields=extract(title+' '+body)
            fields.update(scoped_requirements(title+' '+body,fields))
            # Bare numbers are ambiguous; preserve explicit ranges and bounds.
            m=re.search(r'\b(?:exactly|precisely)\s+([\d,]+)\s+words\b',title,re.I)
            if m and 'minWords' not in fields and 'maxWords' not in fields:
                n=int(m[1].replace(',',''))
                if 0<n<=1000000: fields.update(minWords=n,maxWords=n)
            if re.search(r'\bfree\b',title,re.I) and not re.search(r'\b(?:fee required|charges fees)\b',title,re.I): fields['fee']=0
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
            if old.get('parentPortal')==r['id']: old.update(status='review',verified=None,evidence='Category not confirmed on latest check')
        try:
            html=permitted_get(r['url']); page=Page(); page.feed(html); plain=' '.join(page.parts)
            calls=structured_calls(html,r['url']); status,evidence=individual_status(plain)
            r.update(sourceHealth='reachable',status='review' if calls else status,verified=None,evidence=('Individual categories listed separately' if calls else evidence))
            for title,target,fields,body in calls:
                ident='call-'+hashlib.sha256((r['id']+'|'+title).encode()).hexdigest()[:20]
                child=existing.setdefault(ident,dict(id=ident,added=TODAY,creationDateV21=True,kind='portalCall',parentPortal=r['id']))
                for k in child.get('extractedKeys',[]): child[k]=None
                child.update(fields); child.update(name=r['name']+' — '+title,url=r['url'],submissionUrl=target,genres=fields.get('genres',anthology_genres(r['name']+' '+title)),status='open',verified=TODAY,checked=TODAY,sourceHealth='reachable',source='Duosuma individual category',evidence='Fiction category explicitly marked Open with a submission link',extractedKeys=list(fields),detailsSource=r['url'],requirementsEvidence=(title+' '+body)[:1800])
            print('Structured portal:',r['name'],'confirmed categories:',len(calls))
        except Exception as e:
            r.update(status='review',sourceHealth='unavailable',verified=None,evidence=str(e)); print('Structured portal unavailable:',r['name'],e)
    print('Structured portal checks:',len(queue),'of',len(rows))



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
            title=re.sub(r'\bopen\b','',r['name'].split(' — ',1)[-1],flags=re.I).strip(' -–—:()')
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
 dict(id='market-flash-fiction-online', name='Flash Fiction Online', url='https://www.flashfictiononline.com/submission-guidelines/', genres=['Fantasy','Horror','Science fiction','Literary fiction','Speculative fiction'], minWords=500,maxWords=1000,paid=True,payment='$100 per original story (2026)',fee=0,simultaneous='Yes', profileSource='https://www.patreon.com/flashfictiononline/posts/submission-open-149513801',profileDate='2026-12-03',profileNote='2026 general fiction call; check current call for changes.'),
 dict(id='profile-fractured-flash',name='Fractured Lit — Flash Fiction',url='https://fracturedlit.submittable.com/submit',genres=['Literary fiction'],minWords=401,maxWords=1000,paid=True,payment='$75 per original story',fee=0,simultaneous='Yes',reprints='Yes',profileSource='https://fracturedlit.submittable.com/submit',profileDate='2026-12-03',profileNote='Literary emphasis; speculative eligibility not established. Reprints unpaid.'),
 dict(id='profile-fractured-micro',name='Fractured Lit — Micro Fiction',url='https://fracturedlit.submittable.com/submit',genres=['Literary fiction'],maxWords=400,paid=True,payment='$50 per original story',fee=0,simultaneous='Yes',reprints='Yes',profileSource='https://fracturedlit.submittable.com/submit',profileDate='2026-12-03',profileNote='Literary emphasis; speculative eligibility not established. Reprints unpaid.')]

def apply_profiles(existing):
    for p in PROFILES:
        r=existing.setdefault(p['id'],dict(id=p['id'],status='review',added=TODAY,creationDateV21=True))
        r.update(p)
        age=(dt.date.fromisoformat(TODAY)-dt.date.fromisoformat(p['profileDate'])).days
        r['profileStale']=age>90
        if age>90:
            for k in ('minWords','maxWords','paid','payment','fee','simultaneous','reprints'): r[k]=None
            r['genres']=['Unclassified']
        if p['id'].startswith('profile-fractured-'):
            r['status']='review'; r['verified']=None
            try:
                t=' '.join(fetch(p['url']).lower().split()); r['sourceHealth']='reachable'
                if 'both micro and flash categories are open year round' in t and 'do not charge any submission fees' in t and not re.search(r'(?:micro|flash) (?:fiction |categories )?(?:submissions )?(?:are |is )?(?:currently )?closed',t):
                    r['status']='open'; r['verified']=TODAY; r['evidence']='Official portal states both regular categories open year round'
            except Exception as e: r['sourceHealth']='unavailable'; r['evidence']=str(e)
            r['checked']=TODAY
    # Parent contains mixed categories; avoid counting it as a separate open opportunity.
    if 'market-fractured-lit' in existing:
        existing['market-fractured-lit']['status']='review'
        existing['market-fractured-lit']['verified']=None


def main():
    rows=json.loads(P.read_text())
    # One-time migration: legacy market creation dates were unreliable.
    for r in rows:
        if r.get('kind')!='lead' and not r.get('creationDateV21'):
            r['firstSeenUnknown']=True
            r['added']=None
            r['creationDateV21']=True

    existing={r['id']:r for r in rows}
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
    for r in existing.values():
        if r.get('kind') in ('portalLead','portalCall') or r['id'].startswith('profile-'): continue
        if r.get('kind')=='lead':
            r['status']='closed' if r.get('duplicateOf') or (dt.date.fromisoformat(TODAY)-dt.date.fromisoformat(r['published'])).days>30 else 'review'
            continue
        if not r['id'].startswith('market-') and r.get('deadline') and r['deadline']<TODAY: r['status']='closed'; continue
        # Legacy markets without creation dates must not be counted as new.
        r.setdefault('firstSeenUnknown',not bool(r.get('added')))
        previous=r.get('status')
        r['checked']=TODAY
        try:
            page=fetch(r['url']); r['sourceHealth']='reachable'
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
                    r['portalHealth']='unavailable'; print('Portal unavailable:',r['name'],str(e))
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
            
            for k in r.get('extractedKeys',[]): r[k]=None
            r['status']='review'; r['evidence']=str(e); r['verified']=None; r['sourceHealth']='unavailable'; print(r['name'],str(e))
        if previous != r.get('status'): r['statusChanged']=TODAY
        print(r['name'],r['status'],r.get('evidence'))
    apply_profiles(existing)
    from collections import Counter
    print('Open evidence by source:',dict(Counter(r.get('source','Official guidelines') for r in existing.values() if r.get('status')=='open')))
    print('Status totals:',dict(Counter(r.get('status') for r in existing.values())))
    P.write_text(json.dumps(list(existing.values()),ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__': main()
