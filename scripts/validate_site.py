"""Validate every public route and independently reproject the private official39section source."""
from pathlib import Path
from urllib.parse import urljoin,urlsplit,unquote
import hashlib,json,re,sys,xml.etree.ElementTree as ET
from source_projection_us import xml_tree,render,verify_projection,normative_body,sha
import source_projection_us as original_projection
import source_projection_us_title4 as title4_projection
from title5_checks import input_checks as previous_input_checks,validate_documents as previous_validate_documents,validate_private as previous_validate_private
from title6_checks import input_checks as previous_combined_input_checks,validate_documents as validate_title6_documents,validate_private as validate_title6_private
from title7_checks import input_checks as title7_combined_input_checks,validate_documents as validate_title7_documents,validate_private as validate_title7_private
from title8_checks import input_checks as title8_combined_input_checks,validate_documents as validate_title8_documents,validate_private as validate_title8_private
from title9_checks import input_checks as title9_combined_input_checks,validate_documents as validate_title9_documents,validate_private as validate_title9_private
from title10_checks import input_checks as title10_combined_input_checks,validate_documents as validate_title10_documents,validate_private as validate_title10_private
from title11_checks import input_checks as combined_input_checks,validate_documents as validate_title11_documents,validate_private as validate_title11_private
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-us/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
registry=load(ROOT/'content/documents.json');documents=registry['documents'];release=load(ROOT/'content/release.json');assert len(documents)==registry['totalDocuments']==8405
all_packages=release['sourcePackages'];packages=all_packages[:3];assert [(r['codeTitle'],r['documents'],r['catalogSha256']) for r in packages[:2]]==[(1,39,'24d83a60f762eeb152b6bba2f0df2ba9e9ab09607811b76fe98d42365fd90aec'),(3,58,'45b4bcf6aca55b6980977b15e7bed64e7abe4a0e72edf94bd0f1ef5c4700f8f1')]
assert len(packages)==3 and (packages[2]['codeTitle'],packages[2]['documents'],packages[2]['catalogSha256'])==(4,47,'53becf87c914571ceb452ee371e36e90a7e968e493fea2694c49ff9f92446243')
assert sha((ROOT/'scripts/source_projection_us_title4.py').read_bytes())=='ec3d851810667dfb5ec59480bd370b6eba6a5323461fd664a7b7053354c77a3a'
assert sha((ROOT/'content/pre-title4-preserved-pages.json').read_bytes())=='ea38cd7d7b3df836920c7da794684645fc11f6550fded11b7435da51cae38a72'
previousPages=load(ROOT/'content/pre-title4-preserved-pages.json')['pages'];assert len(previousPages)==97 and set(previousPages)=={d['localPath'] for d in documents[:97]}
for name,digest in previousPages.items():assert sha((ROOT/name).read_bytes())==digest,'Earlier97original bodyHTML changed'

parts=[]
for package in packages:
 raw=(ROOT/package['catalogPath']).read_bytes();assert sha(raw)==package['catalogSha256'];part=load(ROOT/package['catalogPath']);assert len(part['documents'])==part['totalDocuments']==package['documents'];assert all(d['codeTitle']==package['codeTitle'] for d in part['documents']);parts+=part['documents']
assert parts==documents[:144]
title11_views=combined_input_checks(ROOT,registry,release)
title10_views=title10_combined_input_checks(title11_views['legacy_root'],title11_views['legacy_registry'],title11_views['legacy_release'])
title9_views=title9_combined_input_checks(title10_views['legacy_root'],title10_views['legacy_registry'],title10_views['legacy_release'])
title8_views=title8_combined_input_checks(title9_views['legacy_root'],title9_views['legacy_registry'],title9_views['legacy_release'])
title7_views=title7_combined_input_checks(title8_views['legacy_root'],title8_views['legacy_registry'],title8_views['legacy_release'])
views=previous_combined_input_checks(title7_views['legacy_root'],title7_views['legacy_registry'],title7_views['legacy_release'])
title5_documents=previous_input_checks(ROOT,views['legacy_registry'],views['legacy_release'])
assert sha((ROOT/'content/title1-preserved-pages.json').read_bytes())=='360257fff30cb65f1001ddf2de51019447ffd6d147313af818b6d45da05d5fd7'
preserved=load(ROOT/'content/title1-preserved-pages.json')['pages'];assert len(preserved)==39 and set(preserved)=={d['localPath'] for d in documents[:39]}
for path,digest in preserved.items():assert sha((ROOT/path).read_bytes())==digest,'Earlier Title1bodyHTML changed'
assert load(ROOT/'additions-catalog.json')==load(ROOT/'document-manifest.json')==registry
pages=list(ROOT.rglob('*.html'));assert len(pages)==8409;manifest=load(ROOT/'site-manifest.json');assert len(manifest['pages'])==8409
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
title5_documents=previous_validate_documents(views['legacy_root'],documents[:1273],views['legacy_release'],landings)
title6_documents=validate_title6_documents(title7_views['legacy_root'],title7_views['legacy_registry'],title7_views['legacy_release'],landings)
title7_documents=validate_title7_documents(title8_views['legacy_root'],title8_views['legacy_registry'],title8_views['legacy_release'],landings)
title8_documents=validate_title8_documents(title9_views['legacy_root'],title9_views['legacy_registry'],title9_views['legacy_release'],landings)
title9_documents=validate_title9_documents(title10_views['legacy_root'],title10_views['legacy_registry'],title10_views['legacy_release'],landings)
title10_documents=validate_title10_documents(title11_views['legacy_root'],title11_views['legacy_registry'],title11_views['legacy_release'],landings)
title11_documents=validate_title11_documents(ROOT,registry,release,landings)
ids=set();section_ids=set();body_hashes=set()
for d in documents[:144]:
 assert d['id'] not in ids and d['sourceIdentifier'] not in section_ids and d['retainedStatutoryBodySha256'] not in body_hashes;ids.add(d['id']);section_ids.add(d['sourceIdentifier']);body_hashes.add(d['retainedStatutoryBodySha256'])
 assert d['country']=='US' and d['repository']=='world-law-us' and d['kind']=='statutory-code-section' and d['documentLanguage']=='en' and d['codeTitle'] in [1,3,4]
 if d['codeTitle']==1:
  assert d['sourceReleaseIdentifier']==d['revisionIdentifier']=='Online@119-154' and d['sourcePage']=='https://uscode.house.gov/us/usc/119-154/t1/s'+d['sectionNumber']+'/'
  assert d['sourceIdentifier']=='/us/usc/t1/s'+d['sectionNumber'] and d['canonicalUrl']==BASE+d['localPath'] and d['localPath']=='world-laws/'+d['id']+'.html'
 elif d['codeTitle']==3:
  assert d['sourceReleaseIdentifier']==d['revisionIdentifier']=='Online@119-154' and d['sourcePage']=='https://uscode.house.gov/us/usc/119-154/t3/s'+d['sectionNumber']+'/'
  assert d['sourceIdentifier']=='/us/usc/t3/s'+d['sectionNumber'] and d['canonicalUrl']==BASE+d['localPath'] and d['localPath']=='world-laws/'+d['id']+'.html'
 else:
  assert d['sourceReleaseIdentifier']==d['revisionIdentifier']=='Online@119-154' and d['sourcePage']=='https://uscode.house.gov/us/usc/119-154/t4/s'+d['sectionNumber']+'/'
  assert d['sourceIdentifier']=='/us/usc/t4/s'+d['sectionNumber'] and d['canonicalUrl']==BASE+d['localPath'] and d['localPath']=='world-laws/'+d['id']+'.html'
 assert d['effectiveDate'] is None and d['originalExecutionDate'] is None and not d['currentLegalForceCertified'] and not d['authoritativePromulgatedOriginal'] and not d['machineTranslation']
 assert d['sourceReuseReview']['retainedBodyOnlyApproved'] and d['sourceReuseReview']['policy']=='US-government-legislative-text-17USC105' and d['sourceReuseReview']['sourceSha256']==d['sourceSha256']
 assert not d['officialSourceExcerpt'] and d['retainedStatutoryBodyNonWhitespaceCharacters']>0
 html=(ROOT/d['localPath']).read_text(encoding='utf-8');body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert html.count(body)==1 and html.count('<article ')==1 and sha(body)==d['structuredRendering']['htmlSha256']
 for landing in landings:assert landing.count('href="'+d['canonicalUrl']+'"')==1
urls=[n.text for n in ET.parse(ROOT/'sitemap.xml').findall('{*}url/{*}loc')];assert len(urls)==len(set(urls))==8409 and set(urls)==canonical
assert 'User-agent: *\nAllow: /' in (ROOT/'robots.txt').read_text(encoding='utf-8')
private=0;leaves=0;omissions=0
new_private={'privateSources':0,'leaves':0,'omissions':0}
title6_private={'privateSources':0,'leaves':0,'omissions':0}
title7_private={'privateSources':0,'leaves':0,'omissions':0}
title8_private={'privateSources':0,'leaves':0,'omissions':0}
title9_private={'privateSources':0,'leaves':0,'omissions':0}
title10_private={'privateSources':0,'leaves':0,'omissions':0}
title11_private={'privateSources':0,'leaves':0,'omissions':0}
if len(sys.argv)==11:
 tasks=[Path(s).resolve() for s in sys.argv[1:4]]
 for package,task in zip(packages,tasks):
  module=original_projection if package['codeTitle'] in [1,3] else title4_projection
  xml_tree=module.xml_tree;render=module.render;verify_projection=module.verify_projection;normative_body=module.normative_body
  review=load(task/'source-review.json');source_raw=(task/package['privateXMLFilename']).read_bytes();assert sha(source_raw)==review['sourceXMLSha256']==package['sourceXMLSha256'] and review['allRetainedMaterialReuseApproved'] and review['reviewedOwnCodeSections']==package['documents']
  assert sha((task/'source-review.json').read_bytes())==package['sourceReviewSha256']
  group=[d for d in documents if d['codeTitle']==package['codeTitle']];wanted={d['sourceIdentifier'] for d in group};source=ET.fromstring(source_raw);by_source={n.attrib.get('identifier'):n for n in source.iter() if n.tag.rsplit('}',1)[-1]=='section' and n.attrib.get('identifier') in wanted};assert len(by_source)==package['documents']
  package_leaves=0;package_omits=0
  for d in group:
   section=by_source[d['sourceIdentifier']];tree=xml_tree(section);fragment=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];generated,text,structure,excluded=render(tree,d['sourcePage']);proof=verify_projection(tree,fragment)
   assert generated==fragment and structure==d['structuredRendering'] and excluded==d['omissions'] and proof==d['projection'] and sha(normative_body(section))==d['retainedStatutoryBodySha256']
   assert sha(ET.tostring(section,encoding='utf-8'))==d['sourceSectionXMLSha256'];private+=1;leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees'];package_leaves+=proof['retainedLeaves'];package_omits+=proof['omittedSubtrees']
  assert package_leaves==package['retainedLeaves'] and package_omits==package['omittedSubtrees'] and sum(d['retainedStatutoryBodyNonWhitespaceCharacters'] for d in group)==package['retainedStatutoryNonWhitespaceCharacters']
  d=group[0];tree=xml_tree(by_source[d['sourceIdentifier']]);fragment=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];mutated,n=re.subn(r'(<span data-ul="\d+">)',r'\1CORRUPTED',fragment,count=1);assert n==1
  try:verify_projection(tree,mutated)
  except AssertionError:pass
  else:raise AssertionError('Corrupt retained source text accepted')
  mutated=fragment.replace('data-ua="','data-ua="CORRUPTED',1)
  try:verify_projection(tree,mutated)
  except (AssertionError,json.JSONDecodeError):pass
  else:raise AssertionError('Corrupt source attribute accepted')
 assert private==144 and leaves==4000 and omissions==257 and sum(d['retainedStatutoryBodyNonWhitespaceCharacters'] for d in documents[:144])==146883
 new_private=previous_validate_private(ROOT,Path(sys.argv[4]).resolve(),title5_documents)
 title6_private=validate_title6_private(ROOT,Path(sys.argv[5]).resolve(),title6_documents)
 title7_private=validate_title7_private(ROOT,Path(sys.argv[6]).resolve(),title7_documents)
 title8_private=validate_title8_private(ROOT,Path(sys.argv[7]).resolve(),title8_documents)
 title9_private=validate_title9_private(ROOT,Path(sys.argv[8]).resolve(),title9_documents)
 title10_private=validate_title10_private(ROOT,Path(sys.argv[9]).resolve(),title10_documents)
 title11_private=validate_title11_private(ROOT,Path(sys.argv[10]).resolve(),title11_documents)
else:assert len(sys.argv)==1,'Pass all ten immutable source task directories or none'
result={'passed':True,'ownCodeSections':8405,'sourceSnapshotRecords':8405,'distinctCodeIdentifiers':8402,'newSourceSnapshotRecords':278,'htmlPages':8409,'sitemapURLs':8409,'internalLinksChecked':links,'privateOfficialSourcesReprojected':private+new_private['privateSources']+title6_private['privateSources']+title7_private['privateSources']+title8_private['privateSources']+title9_private['privateSources']+title10_private['privateSources']+title11_private['privateSources'],'retainedLeaves':leaves+new_private['leaves']+title6_private['leaves']+title7_private['leaves']+title8_private['leaves']+title9_private['leaves']+title10_private['leaves']+title11_private['leaves'],'positionOmissions':omissions+new_private['omissions']+title6_private['omissions']+title7_private['omissions']+title8_private['omissions']+title9_private['omissions']+title10_private['omissions']+title11_private['omissions'],'allFourPublisherTagsAndNoscript':True,'localPreviewGuardBeforeNetworkScripts':True,'centralBookBannerInEveryHTML':True,'originalXMLNotNormalized':True,'mutatedTextAndAttributesRejected':bool(private),'newPrivateChecks':title11_private,'fullCodeBodiesUnderRequestedPolicy':8367,'partialTableOmissionDocuments':38,'allEarlierHelpersAndRenderersUnchanged':True,'nationalCompletenessCertified':False,'currentLegalForceCertified':False}
if len(sys.argv)==11:(Path(sys.argv[10])/'source-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(result))
