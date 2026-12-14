"""Validate every public route and independently reproject the private official39section source."""
from pathlib import Path
from urllib.parse import urljoin,urlsplit,unquote
import hashlib,json,re,sys,xml.etree.ElementTree as ET
from source_projection_us import xml_tree,render,verify_projection,normative_body,sha
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-us/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
registry=load(ROOT/'content/documents.json');documents=registry['documents'];assert len(documents)==registry['totalDocuments']==39
assert load(ROOT/'catalog-shards/us-title1-pl119-154-20261214.json')==load(ROOT/'additions-catalog.json')==load(ROOT/'document-manifest.json')==registry
pages=list(ROOT.rglob('*.html'));assert len(pages)==43;manifest=load(ROOT/'site-manifest.json');assert len(manifest['pages'])==43
canonical=set();links=0
for page in pages:
 relative=page.relative_to(ROOT).as_posix();raw=page.read_bytes();html=raw.decode('utf-8');assert sha(raw)==manifest['pages'][relative]
 url=BASE+(relative.removesuffix('index.html') if relative.endswith('index.html') else relative)
 assert re.findall(r'<link\b[^>]*rel="canonical"[^>]*href="([^"]+)"',html)==[url] and url not in canonical;canonical.add(url)
 for tag in ['adsense','gtm','ga4-loader','ga4-config','gtm-noscript','cloudflare-fallback']:assert html.count('data-nana-publisher="'+tag+'"')==1,(relative,tag)
 for token in ['GTM-NV2WWQXB','G-2ZYSF0173P','ca-pub-9767176956440077','9f3423bb0d034d91bbe1a12afeff2429','https://nanalab.kr/src_cdn/banner/astra.js','https://nanalab.kr/apps/']:assert token in html,(relative,token)
 before=html[:html.index('data-nana-publisher="adsense"')];assert before.index('data-nana-local-guard')<before.index('https://nanalab.kr/src_cdn/banner/astra.js')
 assert all(t in before for t in ['localhost','127','file:','Content-Security-Policy','connect-src'])
 assert not re.search(r'<(?:img|svg|picture|table|math|object|embed|video|audio|canvas)\b',html,re.I)
 assert not re.search(r'<meta[^>]+name="(?:robots|googlebot)"[^>]+content="[^"]*noindex',html,re.I) and '\ufffd' not in html
 assert 'NaNa Law Library' not in html
 for article in re.findall(r'<article\b[^>]*>(.*?)</article>',html,re.S):assert not re.search(r'<script\b|\son[a-z]+\s*=|(?:href|src)="(?:javascript|data):',article,re.I)
 for href in re.findall(r'(?:href|src)="([^"]+)"',html):
  u=urlsplit(urljoin(url,href.replace('&amp;','&')))
  if u.netloc=='nanalab.kr' and u.path.startswith('/world-law-us/'):
   path=unquote(u.path[len('/world-law-us/'):]);path+='index.html' if not path or path.endswith('/') else '';assert (ROOT/path).is_file(),(relative,path);links+=1
landings=[(ROOT/(p+'index.html')).read_text(encoding='utf-8') for p in ['','en/','zh/','es/']]
ids=set();section_ids=set();body_hashes=set()
for d in documents:
 assert d['id'] not in ids and d['sourceIdentifier'] not in section_ids and d['retainedStatutoryBodySha256'] not in body_hashes;ids.add(d['id']);section_ids.add(d['sourceIdentifier']);body_hashes.add(d['retainedStatutoryBodySha256'])
 assert d['country']=='US' and d['repository']=='world-law-us' and d['kind']=='statutory-code-section' and d['documentLanguage']=='en' and d['codeTitle']==1
 assert d['sourceReleaseIdentifier']==d['revisionIdentifier']=='Online@119-154' and d['sourcePage']=='https://uscode.house.gov/us/usc/119-154/t1/s'+d['sectionNumber']+'/'
 assert d['sourceIdentifier']=='/us/usc/t1/s'+d['sectionNumber'] and d['canonicalUrl']==BASE+d['localPath'] and d['localPath']=='world-laws/'+d['id']+'.html'
 assert d['effectiveDate'] is None and d['originalExecutionDate'] is None and not d['currentLegalForceCertified'] and not d['authoritativePromulgatedOriginal'] and not d['machineTranslation']
 assert d['sourceReuseReview']['retainedBodyOnlyApproved'] and d['sourceReuseReview']['policy']=='US-government-legislative-text-17USC105' and d['sourceReuseReview']['sourceSha256']==d['sourceSha256']
 assert not d['officialSourceExcerpt'] and d['retainedStatutoryBodyNonWhitespaceCharacters']>0
 html=(ROOT/d['localPath']).read_text(encoding='utf-8');body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert html.count(body)==1 and html.count('<article ')==1 and sha(body)==d['structuredRendering']['htmlSha256']
 for landing in landings:assert landing.count('href="'+d['canonicalUrl']+'"')==1
urls=[n.text for n in ET.parse(ROOT/'sitemap.xml').findall('{*}url/{*}loc')];assert len(urls)==len(set(urls))==43 and set(urls)==canonical
assert 'User-agent: *\nAllow: /' in (ROOT/'robots.txt').read_text(encoding='utf-8')
private=0;leaves=0;omissions=0
if len(sys.argv)==2:
 task=Path(sys.argv[1]).resolve();review=load(task/'source-review.json');source_raw=(task/'title01-source.xml').read_bytes();assert sha(source_raw)==review['sourceXMLSha256'] and review['allRetainedMaterialReuseApproved'] and review['reviewedOwnCodeSections']==39
 source=ET.fromstring(source_raw);by_source={n.attrib.get('identifier'):n for n in source.iter() if n.tag.rsplit('}',1)[-1]=='section' and n.attrib.get('identifier') in section_ids};assert len(by_source)==39
 for d in documents:
  section=by_source[d['sourceIdentifier']];tree=xml_tree(section);fragment=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];generated,text,structure,excluded=render(tree,d['sourcePage']);proof=verify_projection(tree,fragment)
  assert generated==fragment and structure==d['structuredRendering'] and excluded==d['omissions'] and proof==d['projection'] and sha(normative_body(section))==d['retainedStatutoryBodySha256']
  assert sha(ET.tostring(section,encoding='utf-8'))==d['sourceSectionXMLSha256'];private+=1;leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
 d=documents[0];tree=xml_tree(by_source[d['sourceIdentifier']]);fragment=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];mutated,n=re.subn(r'(<span data-ul="\d+">)',r'\1CORRUPTED',fragment,count=1);assert n==1
 try:verify_projection(tree,mutated)
 except AssertionError:pass
 else:raise AssertionError('Corrupt retained source text accepted')
 mutated=fragment.replace('data-ua="','data-ua="CORRUPTED',1)
 try:verify_projection(tree,mutated)
 except (AssertionError,json.JSONDecodeError):pass
 else:raise AssertionError('Corrupt source attribute accepted')
 assert omissions==59 and sum(d['retainedStatutoryBodyNonWhitespaceCharacters'] for d in documents)==31307
result={'passed':True,'ownCodeSections':39,'htmlPages':43,'sitemapURLs':43,'internalLinksChecked':links,'privateOfficialSourcesReprojected':private,'retainedLeaves':leaves,'positionOmissions':omissions,'allFourPublisherTagsAndNoscript':True,'localPreviewGuardBeforeNetworkScripts':True,'centralBookBannerInEveryHTML':True,'originalXMLNotNormalized':True,'mutatedTextAndAttributesRejected':bool(private),'nationalCompletenessCertified':False,'currentLegalForceCertified':False}
if len(sys.argv)==2:(Path(sys.argv[1])/'source-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(result))
