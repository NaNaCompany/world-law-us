"""Exact additive Title7 checks;all previous source helpers remain unchanged."""
from pathlib import Path
from html import escape
from collections import defaultdict
import hashlib,json,re,xml.etree.ElementTree as ET
CATALOG='catalog-shards/us-title7-pl119-154-20261214.json'
CATALOG_SHA='5199d8022f9606fa1f4eccd5825121068bc37e000aab89819b8555fe60f1d5a2'
SOURCE_SHA='b5cbd044b86f551efd8219526c2b3894982d481f8a6ed224c62e16b16fd023de'
RENDERER_SHA='7948dc4db7ef2fae60df632de050f1cf24d2a95a01944e14b154459b5b463066'
PINS_SHA='97abb3e8f891ca2f077dc6703bd54b3055f433fdbf9f24ea83c5e8a1bb1908d3'
LEGACY_SHA='9e38c6c0627b174d4882c20b6d09ce03f264ed1b9035505d7a766fcf2c87a7dd'
PRESERVED_SHA='72674f246f19d0ceb33e4f5a54f3b2af8a9ce20b28d364d704721438f59d00ce'
BASE='https://nanalab.kr/world-law-us/'
FAMILY='OLRC-USLM-nonpositive-law-code-sections'
def sha(raw):return hashlib.sha256(raw if isinstance(raw,bytes) else raw.encode('utf-8')).hexdigest()
def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
class FrozenRegistry:
 def __init__(self,value):self.value=value
 def read_text(self,encoding='utf-8-sig'):return json.dumps(self.value,ensure_ascii=False)
class LegacyRoot:
 """Only earlier registry metadata is virtual;every actual body/catalog/HTML remains real."""
 def __init__(self,root,registry):self.root=root;self.registry=registry
 def __truediv__(self,name):return FrozenRegistry(self.registry) if str(name)=='content/documents.json' else self.root/name
def input_checks(root,registry,release):
 assert registry['sourceFamily']=='OLRC-USLM-code-sections-mixed-title-status' and registry['sourceFamilies']==['OLRC-USLM-positive-law-code-sections',FAMILY]
 docs=registry['documents'];assert len(docs)==registry['totalDocuments']==registry['sourceSnapshotRecords']==4290 and registry['distinctCodeSections']==4288 and registry['distinctRetainedBodyHashes']==4253
 raw=(root/'content/pre-title7-legacy-inputs.json').read_bytes();assert sha(raw)==LEGACY_SHA;legacy=json.loads(raw)
 assert len(release['sourcePackages'])==6 and [p['codeTitle'] for p in release['sourcePackages']]==[1,3,4,5,6,7] and release['sourcePackages'][:5]==legacy['release']['sourcePackages']
 previous=[]
 for package in legacy['release']['sourcePackages']:
  raw=(root/package['catalogPath']).read_bytes();assert sha(raw)==package['catalogSha256'];part=json.loads(raw);assert len(part['documents'])==package['documents'];previous+=part['documents']
 assert len(previous)==1825 and previous==docs[:1825];old={**legacy['registryHeader'],'documents':previous};assert old['totalDocuments']==1825 and old['distinctCodeSections']==1823
 raw=(root/CATALOG).read_bytes();assert sha(raw)==CATALOG_SHA and len(raw)==23697776;new=json.loads(raw)
 assert new['sourceFamily']==FAMILY and len(new['documents'])==new['totalDocuments']==new['distinctCodeSections']==2465 and new['distinctRetainedBodyHashes']==2441 and docs[1825:]==new['documents']
 assert sha((root/'scripts/source_projection_us_title7.py').read_bytes())==RENDERER_SHA and sha((root/'scripts/source_projection_us_title7-pins.json').read_bytes())==PINS_SHA
 raw=(root/'content/pre-title7-preserved-pages.json').read_bytes();assert sha(raw)==PRESERVED_SHA;pages=json.loads(raw)['pages'];assert len(pages)==1825 and set(pages)=={d['localPath'] for d in previous}
 for name,digest in pages.items():assert sha((root/name).read_bytes())==digest,'Previously published source HTML changed'
 assert len({d['id'] for d in docs})==4290 and len({d['sourceIdentifier'] for d in docs})==4288 and len({d['retainedStatutoryBodySha256'] for d in docs})==4253
 assert sum(d['retainedStatutoryBodyNonWhitespaceCharacters'] for d in docs)==10268037
 return {'documents':new['documents'],'legacy_registry':old,'legacy_release':legacy['release'],'legacy_root':LegacyRoot(root,old)}
def context_html(d):
 if d['codeTitle']!=7:
  from title6_checks import context_html as previous_context
  return previous_context(d)
 result='<p class="scope">Official non-positive-law federal code compilation. The entire title is not certified enacted as positive law. Source citations and legal contexts are preserved; current legal force is not independently certified.</p>'
 result+='<details class="source-facts"><summary>Statutory context</summary><ul>'+''.join('<li>'+escape(str(c['heading'] or c['sourceIdentifier']))+'</li>' for c in d['sourceContext'])+'</ul></details>'
 if d['officialSourceExcerpt']:result+='<p class="scope"><strong>Partial reproduction.</strong> Normative tables and dependent table footnotes are omitted. <a href="'+escape(d['sourcePage'])+'">Read the official source for them.</a></p>'
 same=d.get('sameWordingDifferentContext')
 if same:result+='<p class="scope">The retained wording also appears in distinct official legal contexts: '+', '.join('<a href="'+BASE+'world-laws/'+escape(i)+'.html">'+escape(i.split('-pl119')[0].replace('us-usc-t7-s','7 U.S.C. §'))+'</a>' for i in same['peerIDs'])+'. Each source identity and citation is preserved.</p>'
 if d['retainedInlineFactualRepealNotices']:result+='<p class="scope">Marked inline code repeal notices are factual source annotations, not independently certified operative wording.</p>'
 return result
def validate_documents(root,registry,release,landings):
 views=input_checks(root,registry,release);docs=views['documents'];old=registry['documents'][:1825];oldids={d['id'] for d in old};oldhashes={d['retainedStatutoryBodySha256'] for d in old};keys=set();numbers=set();hashes=defaultdict(list);aliases=[];partial=tables=leaves=omissions=characters=factual_records=0
 for d in docs:
  assert d['country']=='US' and d['repository']=='world-law-us' and d['kind']=='statutory-code-section' and d['documentLanguage']=='en' and d['codeTitle']==7 and d['machineTranslation'] is False
  assert d['id'] not in oldids and d['retainedStatutoryBodySha256'] not in oldhashes and re.fullmatch(r'us-usc-t7-s[0-9][a-z0-9]*(?:-[a-z0-9]+)*-pl119-154-b5cbd044b86f',d['id'])
  route=d['id'][len('us-usc-t7-'):].split('-pl119')[0];assert d['sourcePage']=='https://uscode.house.gov/us/usc/119-154/t7/'+route+'/' and d['sourceIdentifier']=='/us/usc/t7/s'+d['sectionNumber']
  assert d['sourceSnapshotIdentityKey']==d['sourceIdentifier']+'|'+d['sourceSectionXMLSha256'] and d['sourceSnapshotIdentityKey'] not in keys and d['sourceIdentifier'] not in numbers
  keys.add(d['sourceSnapshotIdentityKey']);numbers.add(d['sourceIdentifier']);hashes[d['retainedStatutoryBodySha256']].append(d)
  assert d['sourceSha256']==SOURCE_SHA and d['archiveSha256']=='954914085f79fd6816e6f78e55aa22fff3713ce891fb1837bed5a78727af35b3' and d['sourceData']=='https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc07@119-154.zip'
  assert d['positiveLawTitleMetadataObserved'] is False and d['authoritativePromulgatedOriginal'] is False and d['currentLegalForceCertified'] is False and d['effectiveDate'] is None and d['originalExecutionDate'] is None
  assert d['sourceReleaseIdentifier']==d['revisionIdentifier']=='Online@119-154' and d['releasePointDate']=='2026-12-02' and d['sourceXMLCreatedMetadata']=='2026-09-09T11:00:19'
  assert d['sourceReuseReview']['retainedBodyOnlyApproved'] and d['sourceReuseReview']['policy']=='US-government-legislative-text-17USC105' and d['sourceReuseReview']['sourceSha256']==SOURCE_SHA and d['sourceReuseReview']['sourceIdentifier']==d['sourceIdentifier']
  assert d['sourceCredit'] and d['sourceContext'][0]['sourceIdentifier']=='/us/usc/t7' and d['sameNumberedSeparateEnactment'] is False
  count=sum(o['reason']=='table' for o in d['omissions']);assert d['officialSourceExcerpt']==bool(count)
  if count:assert d['sourceExcerptReason'] and 'PARTIAL REPRODUCTION' in d['versionLabel'];partial+=1
  tables+=count;factual_records+=bool(d['retainedInlineFactualRepealNotices'])
  alias=d['officialIndexAddressAlias']
  if alias:assert alias['sourceSnapshotIdentityKey']==d['sourceSnapshotIdentityKey'] and alias['sourceIdentifierUnchanged']==d['sourceIdentifier'] and alias['officialURL']==d['sourcePage'] and alias['addressAlias'];aliases.append(d['sourceIdentifier'])
  else:assert route=='s'+d['sectionNumber']
  assert d['localPath']=='world-laws/'+d['id']+'.html' and d['canonicalUrl']==BASE+d['localPath'] and d['structuredRendering']['renderer']=='uslm-section-text-v5-title7'
  body=load(root/'content/bodies'/(d['id']+'.json'))['html'];html=(root/d['localPath']).read_text(encoding='utf-8');assert sha(body)==d['structuredRendering']['htmlSha256'] and html.count(body)==1 and context_html(d) in html and html.count('<article ')==1
  for landing in landings:assert landing.count('href="'+d['canonicalUrl']+'"')==1
  leaves+=d['projection']['retainedLeaves'];omissions+=d['projection']['omittedSubtrees'];characters+=d['retainedStatutoryBodyNonWhitespaceCharacters']
 assert len(keys)==len(numbers)==2465 and len(hashes)==2441 and len(aliases)==131 and partial==7 and tables==28 and factual_records==19
 repeated=[rows for rows in hashes.values() if len(rows)>1];assert len(repeated)==14 and sum(len(rows) for rows in repeated)==38
 for rows in repeated:
  for d in rows:
   case=d['sameWordingDifferentContext'];assert case['bodySha256']==d['retainedStatutoryBodySha256'] and case['distinctStatutoryContextsVerified'] and case['newUniqueWordingAsserted'] is False and set(case['peerIDs'])=={r['id'] for r in rows if r['id']!=d['id']}
 assert leaves==178102 and omissions==4798 and characters==6070290
 return docs
def validate_private(root,task,documents):
 import source_projection_us_title7 as p
 raw=(task/'title07-source.xml').read_bytes();assert sha(raw)==SOURCE_SHA and sha((task/'source-review.json').read_bytes())=='7286cb707bb7ab7fd37c48c258467ac6213bda06889db9754c717a312cc87b56'
 review=load(task/'source-review.json');assert review['passed'] and review['privateSourcesProjected']==2465 and review['negativeCasesRejected']==60 and load(task/'cross-existing-dedup-review.json')['passed'] and load(task/'official-body-container-check.json')['passed']
 source=ET.fromstring(raw);nodes={n.attrib.get('id'):n for n in source.iter() if p.local(n.tag)=='section'};definitions={d['sourceSnapshotIdentityKey']:d for d in load(task/'intake.json')['documents'] if d['ownCodeSectionCandidate']};leaves=omissions=0
 for d in documents:
  row=definitions[d['sourceSnapshotIdentityKey']];node=nodes[row['attributes']['id']];assert sha(ET.tostring(node,encoding='utf-8'))==d['sourceSectionXMLSha256'];tree=p.xml_tree(node);body=load(root/'content/bodies'/(d['id']+'.json'))['html'];rendered,text,rendering,excluded=p.render(tree,d['sourcePage']);proof=p.verify_projection(tree,body)
  assert rendered==body and rendering==d['structuredRendering'] and excluded==d['omissions'] and proof==d['projection'] and sha(p.normative_body(node))==d['retainedStatutoryBodySha256'];leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
 assert leaves==178102 and omissions==4798
 d=documents[0];tree=p.xml_tree(nodes[definitions[d['sourceSnapshotIdentityKey']]['attributes']['id']]);body=load(root/'content/bodies'/(d['id']+'.json'))['html'];bad,count=re.subn(r'(<span data-ul="\d+">)',r'\1UNREVIEWED',body,count=1);assert count==1
 for call in [lambda:p.verify_projection(tree,bad),lambda:p.render(tree,'https://uscode.house.gov/unapproved-source/')]:
  try:call()
  except AssertionError:pass
  else:raise AssertionError('Unreviewed Title7 projection accepted')
 return {'privateSources':2465,'leaves':leaves,'omissions':omissions,'newNegativeCasesRejected':2,'sourceReviewNegativeCasesProvenByFrozenRenderer':60}
