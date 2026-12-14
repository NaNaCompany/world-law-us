"""Exact additive Title11 checks;all previous source helpers remain unchanged."""
from pathlib import Path
from html import escape
from collections import defaultdict
import hashlib,json,re,xml.etree.ElementTree as ET
CATALOG='catalog-shards/us-title11-pl119-154-20261214.json'
CATALOG_SHA='99681b5023ec524cc991de7ac725a08418c2cec3a7bc1a57b464eba662755b3e'
SOURCE_SHA='0f987cd223a79c5270f7f51230c081c5efab4abf52300064aef35455e47388df'
RENDERER_SHA='2b8a4abbafbe4e32c0a0523c1bf6d71049323d2843da44c9eed0df8ae3cb2130'
PINS_SHA='9ea54b028502d327f6eec919f47e62863f55d37be32c31f29de78e7f2d23c64f'
LEGACY_SHA='4cab603201571b7f42d96ca250d12b12886498232ba3c73e7ec4dac0ad32593c'
PRESERVED_SHA='78076c5b6d4a24b9ec83e975eba2cd7bec8c378d32ce719e233d45425643f7c5'
BASE='https://nanalab.kr/world-law-us/'
FAMILY='OLRC-USLM-positive-law-code-sections'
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
 assert registry['sourceFamily']=='OLRC-USLM-code-sections-mixed-title-status' and registry['sourceFamilies']==['OLRC-USLM-positive-law-code-sections','OLRC-USLM-nonpositive-law-code-sections']
 docs=registry['documents'];assert len(docs)==registry['totalDocuments']==registry['sourceSnapshotRecords']==8405 and registry['distinctCodeSections']==8402 and registry['distinctRetainedBodyHashes']==8356
 raw=(root/'content/pre-title11-legacy-inputs.json').read_bytes();assert sha(raw)==LEGACY_SHA;legacy=json.loads(raw)
 assert len(release['sourcePackages'])==10 and [p['codeTitle'] for p in release['sourcePackages']]==[1,3,4,5,6,7,8,9,10,11] and release['sourcePackages'][:9]==legacy['release']['sourcePackages']
 previous=[]
 for package in legacy['release']['sourcePackages']:
  raw=(root/package['catalogPath']).read_bytes();assert sha(raw)==package['catalogSha256'];part=json.loads(raw);assert len(part['documents'])==package['documents'];previous+=part['documents']
 assert len(previous)==8127 and previous==docs[:8127];old={**legacy['registryHeader'],'documents':previous};assert old['totalDocuments']==8127 and old['distinctCodeSections']==8124
 raw=(root/CATALOG).read_bytes();assert sha(raw)==CATALOG_SHA and len(raw)==2778532;new=json.loads(raw)
 assert new['sourceFamily']==FAMILY and len(new['documents'])==new['totalDocuments']==new['distinctCodeSections']==278 and new['distinctRetainedBodyHashes']==277 and docs[8127:]==new['documents']
 assert sha((root/'scripts/source_projection_us_title11.py').read_bytes())==RENDERER_SHA and sha((root/'scripts/source_projection_us_title11-pins.json').read_bytes())==PINS_SHA
 raw=(root/'content/pre-title11-preserved-pages.json').read_bytes();assert sha(raw)==PRESERVED_SHA;pages=json.loads(raw)['pages'];assert len(pages)==8127 and set(pages)=={d['localPath'] for d in previous}
 for name,digest in pages.items():assert sha((root/name).read_bytes())==digest,'Previously published source HTML changed'
 assert len({d['id'] for d in docs})==8405 and len({d['sourceIdentifier'] for d in docs})==8402 and len({d['retainedStatutoryBodySha256'] for d in docs})==8356
 assert sum(d['retainedStatutoryBodyNonWhitespaceCharacters'] for d in docs)==18915086
 return {'documents':new['documents'],'legacy_registry':old,'legacy_release':legacy['release'],'legacy_root':LegacyRoot(root,old)}
def context_html(d):
 if d['codeTitle']!=11:
  from title10_checks import context_html as previous_context
  return previous_context(d)
 result='<p class="scope">Official positive-law Title 9 code. The title codification note and each later legislative citation are distinct. Current legal force and individual commencement are not independently certified.</p>'
 result+='<details class="source-facts"><summary>Statutory context</summary><ul>'+''.join('<li>'+escape(str(c['heading'] or c['sourceIdentifier']))+'</li>' for c in d['sourceContext'])+'</ul></details>'
 if d['officialSourceExcerpt']:result+='<p class="scope"><strong>Partial reproduction.</strong> Normative tables and dependent table footnotes are omitted. <a href="'+escape(d['sourcePage'])+'">Read the official source for them.</a></p>'
 same=d.get('sameWordingDifferentContext')
 if same:result+='<p class="scope">The retained wording also appears in distinct official legal contexts: '+', '.join('<a href="'+BASE+'world-laws/'+escape(i)+'.html">'+escape(i.split('-pl119')[0].replace('us-usc-t11-s','11 U.S.C. §'))+'</a>' for i in same['peerIDs'])+'. Each source identity and citation is preserved.</p>'
 if d['retainedInlineFactualRepealNotices']:result+='<p class="scope">Marked inline code repeal notices are factual source annotations, not independently certified operative wording.</p>'
 return result
def validate_documents(root,registry,release,landings):
 views=input_checks(root,registry,release);docs=views['documents'];old=registry['documents'][:8127];oldids={d['id'] for d in old};oldhashes={d['retainedStatutoryBodySha256'] for d in old};keys=set();numbers=set();hashes=defaultdict(list);aliases=[];partial=tables=leaves=omissions=characters=factual_records=0
 for d in docs:
  assert d['country']=='US' and d['repository']=='world-law-us' and d['kind']=='statutory-code-section' and d['documentLanguage']=='en' and d['codeTitle']==11 and d['machineTranslation'] is False
  assert d['id'] not in oldids and d['retainedStatutoryBodySha256'] not in oldhashes and re.fullmatch(r'us-usc-t11-s[0-9][a-z0-9]*(?:-[a-z0-9]+)*-pl119-154-0f987cd223a7',d['id'])
  route=d['id'][len('us-usc-t11-'):].split('-pl119')[0];assert d['sourcePage']=='https://uscode.house.gov/us/usc/119-154/t11/'+route+'/' and d['sourceIdentifier']=='/us/usc/t11/s'+d['sectionNumber']
  assert d['sourceSnapshotIdentityKey']==d['sourceIdentifier']+'|'+d['sourceSectionXMLSha256'] and d['sourceSnapshotIdentityKey'] not in keys and d['sourceIdentifier'] not in numbers
  keys.add(d['sourceSnapshotIdentityKey']);numbers.add(d['sourceIdentifier']);hashes[d['retainedStatutoryBodySha256']].append(d)
  assert d['sourceSha256']==SOURCE_SHA and d['archiveSha256']=='520e1fc0c5c223719f9a4fe5dca014bb3e743e88dfecc7dc599b21f16abe3d1d' and d['sourceData']=='https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc11@119-154.zip'
  assert d['positiveLawTitleMetadataObserved'] is True and d['authoritativePromulgatedOriginal'] is False and d['currentLegalForceCertified'] is False and d['effectiveDate'] is None and d['originalExecutionDate'] is None
  assert d['sourceReleaseIdentifier']==d['revisionIdentifier']=='Online@119-154' and d['releasePointDate']=='2026-12-02' and d['sourceXMLCreatedMetadata']=='2026-11-13T01:13:27'
  assert d['sourceReuseReview']['retainedBodyOnlyApproved'] and d['sourceReuseReview']['policy']=='US-government-legislative-text-17USC105' and d['sourceReuseReview']['sourceSha256']==SOURCE_SHA and d['sourceReuseReview']['sourceIdentifier']==d['sourceIdentifier']
  assert d['sourceCredit'] and d['sourceContext'][0]['sourceIdentifier']=='/us/usc/t11' and d['sameNumberedSeparateEnactment'] is False
  count=sum(o['reason']=='table' for o in d['omissions']);assert d['officialSourceExcerpt']==bool(count)
  if count:assert d['sourceExcerptReason'] and 'PARTIAL REPRODUCTION' in d['versionLabel'];partial+=1
  tables+=count;factual_records+=bool(d['retainedInlineFactualRepealNotices'])
  alias=d['officialIndexAddressAlias']
  if alias:assert alias['sourceSnapshotIdentityKey']==d['sourceSnapshotIdentityKey'] and alias['sourceIdentifierUnchanged']==d['sourceIdentifier'] and alias['officialURL']==d['sourcePage'] and alias['addressAlias'];aliases.append(d['sourceIdentifier'])
  else:assert route=='s'+d['sectionNumber']
  assert d['localPath']=='world-laws/'+d['id']+'.html' and d['canonicalUrl']==BASE+d['localPath'] and d['structuredRendering']['renderer']=='uslm-section-text-v9-title11'
  body=load(root/'content/bodies'/(d['id']+'.json'))['html'];html=(root/d['localPath']).read_text(encoding='utf-8');assert sha(body)==d['structuredRendering']['htmlSha256'] and html.count(body)==1 and context_html(d) in html and html.count('<article ')==1
  for landing in landings:assert landing.count('href="'+d['canonicalUrl']+'"')==1
  leaves+=d['projection']['retainedLeaves'];omissions+=d['projection']['omittedSubtrees'];characters+=d['retainedStatutoryBodyNonWhitespaceCharacters']
 assert len(keys)==len(numbers)==278 and len(hashes)==277 and len(aliases)==0 and partial==0 and tables==0 and factual_records==1
 repeated=[rows for rows in hashes.values() if len(rows)>1];assert len(repeated)==1 and sum(len(rows) for rows in repeated)==2
 for rows in repeated:
  for d in rows:
   case=d['sameWordingDifferentContext'];assert case['bodySha256']==d['retainedStatutoryBodySha256'] and case['distinctStatutoryContextsVerified'] and case['newUniqueWordingAsserted'] is False and set(case['peerIDs'])=={r['id'] for r in rows if r['id']!=d['id']}
 assert leaves==16692 and omissions==584 and characters==607128
 return docs
def validate_private(root,task,documents):
 import source_projection_us_title11 as p
 raw=(task/'title11-source.xml').read_bytes();assert sha(raw)==SOURCE_SHA and sha((task/'source-review.json').read_bytes())=='a8670a8696995d4ed79e7898c2980e6f0230613b209bc9098532f14094ad251b'
 review=load(task/'source-review.json');assert review['passed'] and review['privateSourcesProjected']==278 and review['negativeCasesRejected']==60 and load(task/'cross-existing-dedup-review.json')['passed'] and load(task/'official-body-container-check.json')['passed']
 source=ET.fromstring(raw);nodes={n.attrib.get('id'):n for n in source.iter() if p.local(n.tag)=='section'};definitions={d['sourceSnapshotIdentityKey']:d for d in load(task/'intake.json')['documents'] if d['ownCodeSectionCandidate']};leaves=omissions=0
 for d in documents:
  row=definitions[d['sourceSnapshotIdentityKey']];node=nodes[row['attributes']['id']];assert sha(ET.tostring(node,encoding='utf-8'))==d['sourceSectionXMLSha256'];tree=p.xml_tree(node);body=load(root/'content/bodies'/(d['id']+'.json'))['html'];rendered,text,rendering,excluded=p.render(tree,d['sourcePage']);proof=p.verify_projection(tree,body)
  assert rendered==body and rendering==d['structuredRendering'] and excluded==d['omissions'] and proof==d['projection'] and sha(p.normative_body(node))==d['retainedStatutoryBodySha256'];leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
 assert leaves==16692 and omissions==584
 d=documents[0];tree=p.xml_tree(nodes[definitions[d['sourceSnapshotIdentityKey']]['attributes']['id']]);body=load(root/'content/bodies'/(d['id']+'.json'))['html'];bad,count=re.subn(r'(<span data-ul="\d+">)',r'\1UNREVIEWED',body,count=1);assert count==1
 for call in [lambda:p.verify_projection(tree,bad),lambda:p.render(tree,'https://uscode.house.gov/unapproved-source/')]:
  try:call()
  except AssertionError:pass
  else:raise AssertionError('Unreviewed Title11 projection accepted')
 return {'privateSources':278,'leaves':leaves,'omissions':omissions,'newNegativeCasesRejected':2,'sourceReviewNegativeCasesProvenByFrozenRenderer':60}
