"""Exact additive Title10 evidence; earlier immutable helper chain is preserved."""
from pathlib import Path
from html import escape
from collections import defaultdict
import hashlib,json,re,xml.etree.ElementTree as ET
CATALOG='catalog-shards/us-title10-pl119-154-20261214.json'
CATALOG_SHA='3fdbb99a2296fc308a963c5066295df87470f9ec1bdc0af71b0295efb6572f17'
SOURCE_SHA='28d2b2be6c14331684560ed7287af5d7d90c983600882a5a61d67ba46933378c'
RENDERER_SHA='96c03d17320ee6739d60f2aa19a8d8bfefc20d4363c0f8741820667f1325f485'
PINS_SHA='784ff296f98655c2f8bd1bc938d4abbe02f51e113e896276dffda5260374b4fc'
REVIEW_SHA='8bcede9b71867c2e236c7891838677c90f5c5bae2cff3ae10e96a3758e6b3ddd'
LEGACY_SHA='0ab934d55d9d46d746f50ae0fafda8d9c4c221dcfbbcdc59ea57f5fc0634aed8'
PRESERVED_SHA='1610edc071edbec41c599d89ba199f3f5d4a4a6092ad8c6235cd2f8f1cc49afc'
BASE='https://nanalab.kr/world-law-us/'
def sha(raw):return hashlib.sha256(raw if isinstance(raw,bytes) else raw.encode('utf-8')).hexdigest()
def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
from title9_checks import LegacyRoot
def input_checks(root,registry,release):
 docs=registry['documents'];assert registry['sourceFamily']=='OLRC-USLM-code-sections-mixed-title-status'
 assert len(docs)==registry['totalDocuments']==registry['sourceSnapshotRecords']==8127 and registry['distinctCodeSections']==8124 and registry['distinctRetainedBodyHashes']==8079
 raw=(root/'content/pre-title10-legacy-inputs.json').read_bytes();assert sha(raw)==LEGACY_SHA;legacy=json.loads(raw)
 assert len(release['sourcePackages'])==9 and [p['codeTitle'] for p in release['sourcePackages']]==[1,3,4,5,6,7,8,9,10] and release['sourcePackages'][:8]==legacy['release']['sourcePackages']
 previous=[]
 for package in legacy['release']['sourcePackages']:
  raw=(root/package['catalogPath']).read_bytes();assert sha(raw)==package['catalogSha256'];part=json.loads(raw);assert len(part['documents'])==package['documents'];previous+=part['documents']
 assert len(previous)==4609 and previous==docs[:4609];old={**legacy['registryHeader'],'documents':previous};assert old['totalDocuments']==4609
 raw=(root/CATALOG).read_bytes();assert sha(raw)==CATALOG_SHA;new=json.loads(raw)
 assert len(new['documents'])==new['totalDocuments']==3518 and new['distinctCodeSections']==3517 and new['distinctRetainedBodyHashes']==3507 and docs[4609:]==new['documents']
 assert sha((root/'scripts/source_projection_us_title10.py').read_bytes())==RENDERER_SHA and sha((root/'scripts/source_projection_us_title10-pins.json').read_bytes())==PINS_SHA
 raw=(root/'content/pre-title10-preserved-pages.json').read_bytes();assert sha(raw)==PRESERVED_SHA;pages=json.loads(raw)['pages'];assert len(pages)==4609 and set(pages)=={d['localPath'] for d in previous}
 for name,digest in pages.items():assert sha((root/name).read_bytes())==digest,'Previously published HTML changed'
 assert len({d['id'] for d in docs})==8127 and len({d['sourceIdentifier'] for d in docs})==8124 and len({d['retainedStatutoryBodySha256'] for d in docs})==8079
 assert sum(d['retainedStatutoryBodyNonWhitespaceCharacters'] for d in docs)==18307958
 return {'documents':new['documents'],'legacy_registry':old,'legacy_release':legacy['release'],'legacy_root':LegacyRoot(root,old)}
def context_html(d):
 if d['codeTitle']!=10:
  from title9_checks import context_html as previous_context
  return previous_context(d)
 result='<p class="scope">Official positive-law Title 10 code. The title codification Act of August 10, 1956 and each later enactment or amendment are distinct. Individual commencement and current legal force are not independently certified.</p>'
 result+='<details class="source-facts"><summary>Statutory context</summary><ul>'+''.join('<li>'+escape(str(c['heading'] or c['sourceIdentifier']))+'</li>' for c in d['sourceContext'])+'</ul></details>'
 if not d['originalSourceCreditContainerPresent']:
  proof=d['separatelyVerifiedEnactmentEvidence'];assert d['sourceCredit'] is None and proof['passedAlternativeEnactmentEvidence']
  result+='<p class="scope">The original code provides no source-credit container for this section. Separately verified enactment: <a href="'+escape(proof['officialEnactedLawHTTP']['url'])+'">'+escape(proof['factualEnactmentCitation'])+'</a>. This separate evidence is not an original source-credit transcription.</p>'
 if d['officialSourceExcerpt']:
  result+='<p class="scope"><strong>Partial reproduction.</strong> Normative tables and dependent footnotes are omitted. <a href="'+escape(d['sourceData'])+'">Complete official XML download</a>.</p>'
  if not d['omittedTableVerification']['allExcludedTableTextVerified']:result+='<p class="scope">The official HTML formula tables omit text present in the complete official XML. These omitted table texts are not claimed to match. Consult the XML download for the complete tables.</p>'
 same=d.get('sameWordingDifferentContext')
 if same:result+='<p class="scope">The retained wording also appears in distinct statutory contexts: '+', '.join('<a href="'+BASE+'world-laws/'+escape(i)+'.html">'+escape(i.split('-pl119')[0])+'</a>' for i in same['peerIDs'])+'. Each source identity, context and citation is preserved.</p>'
 if d['sameNumberedSeparateEnactment']:
  route=d['sourcePage'].rstrip('/').rsplit('/',1)[1];assert route in ['s130g','s130g-1'];peer='us-usc-t10-'+('s130g-1' if route=='s130g' else 's130g')+'-pl119-154-'+SOURCE_SHA[:12];result+='<p class="scope">Separate enactments use this same section number. <a href="'+BASE+'world-laws/'+escape(peer)+'.html">Other separately enacted section 130g</a>. Each original body and legislative citation is preserved.</p>'
 if d['retainedInlineFactualRepealNotices']:result+='<p class="scope">Marked inline repeal notices are factual source annotations, not independently certified operative wording.</p>'
 return result
def validate_documents(root,registry,release,landings):
 docs=input_checks(root,registry,release)['documents'];keys=set();numbers=defaultdict(list);hashes=defaultdict(list);tables=partial=chars=leaves=omissions=missing=nonmatch=aliases=0
 for d in docs:
  assert d['country']=='US' and d['repository']=='world-law-us' and d['documentLanguage']=='en' and d['codeTitle']==10 and d['machineTranslation'] is False
  assert d['sourceSha256']==SOURCE_SHA and d['archiveSha256']=='ee33995a844c0f55b6d8f2d9d2c11eb2a51482e4d37bef4bae5451387b788331'
  assert d['sourceXMLCreatedMetadata']=='2026-04-17T11:10:48' and d['positiveLawTitleMetadataObserved'] and not d['currentLegalForceCertified'] and d['effectiveDate'] is None
  assert d['sourceIdentifier']=='/us/usc/t10/s'+d['sectionNumber'] and d['sourceSnapshotIdentityKey']==d['sourceIdentifier']+'|'+d['sourceSectionXMLSha256'] and d['sourceSnapshotIdentityKey'] not in keys
  route=d['sourcePage'].rstrip('/').rsplit('/',1)[1];assert d['sourcePage']=='https://uscode.house.gov/us/usc/119-154/t10/'+route+'/' and d['id']=='us-usc-t10-'+route+'-pl119-154-'+SOURCE_SHA[:12]
  assert d['localPath']=='world-laws/'+d['id']+'.html' and d['canonicalUrl']==BASE+d['localPath'] and d['structuredRendering']['renderer']=='uslm-section-text-v8-title10'
  keys.add(d['sourceSnapshotIdentityKey']);numbers[d['sourceIdentifier']].append(d);hashes[d['retainedStatutoryBodySha256']].append(d)
  assert d['sourceContext'][0]['sourceIdentifier']=='/us/usc/t10' and any(c['qualifiedTag'].endswith('}subtitle') for c in d['sourceContext'])
  if d['originalSourceCreditContainerPresent']:assert d['sourceCredit'] and d['separatelyVerifiedEnactmentEvidence'] is None
  else:assert d['sourceIdentifier']=='/us/usc/t10/s6302' and d['sourceCredit'] is None and d['separatelyVerifiedEnactmentEvidence']['passedAlternativeEnactmentEvidence'];missing+=1
  count=sum(o['reason']=='table' for o in d['omissions']);assert d['officialSourceExcerpt']==bool(count);tables+=count;partial+=bool(count)
  assert d['omittedTableVerification']['sourceTableBoundaryAndRawXMLHashVerified']
  if not d['omittedTableVerification']['allExcludedTableTextVerified']:assert d['sourceIdentifier'] in ['/us/usc/t10/s1402','/us/usc/t10/s1402a','/us/usc/t10/s8262'];nonmatch+=1
  alias=d['officialIndexAddressAlias']
  if alias:assert alias['sourceSnapshotIdentityKey']==d['sourceSnapshotIdentityKey'] and alias['officialURL']==d['sourcePage'];aliases+=1
  body=load(root/'content/bodies'/(d['id']+'.json'))['html'];html=(root/d['localPath']).read_text(encoding='utf-8');assert sha(body)==d['structuredRendering']['htmlSha256'] and html.count(body)==1 and context_html(d) in html and html.count('<article ')==1
  for landing in landings:assert landing.count('href="'+d['canonicalUrl']+'"')==1
  chars+=d['retainedStatutoryBodyNonWhitespaceCharacters'];leaves+=d['projection']['retainedLeaves'];omissions+=len(d['omissions'])
 assert len(keys)==3518 and len(numbers)==3517 and len(hashes)==3507 and tables==32 and partial==22 and missing==1 and nonmatch==3 and aliases==8
 assert chars==6652010 and leaves==207947 and omissions==6973
 repeated=[r for r in hashes.values() if len(r)>1];assert len(repeated)==10 and sum(len(r) for r in repeated)==21
 for rows in repeated:
  for d in rows:assert set(d['sameWordingDifferentContext']['peerIDs'])=={r['id'] for r in rows if r['id']!=d['id']} and d['sameWordingDifferentContext']['distinctStatutoryContextsVerified']
 duplicate=[r for r in numbers.values() if len(r)>1];assert len(duplicate)==1 and len(duplicate[0])==2
 for d in duplicate[0]:assert d['sourceIdentifier']=='/us/usc/t10/s130g' and d['sameNumberedSeparateEnactment'] and next(r['canonicalUrl'] for r in duplicate[0] if r['id']!=d['id']) in context_html(d)
 return docs
def validate_private(root,task,documents):
 import source_projection_us_title10 as p
 raw=(task/'title10-source.xml').read_bytes();assert sha(raw)==SOURCE_SHA and sha((task/'source-review-v2.json').read_bytes())==REVIEW_SHA
 review=load(task/'source-review-v2.json');assert review['passed'] and review['privateSourcesProjected']==3518 and review['negativeCasesRejected']==60 and review['newBodyNonWhitespaceCharacters']==6652010
 assert load(task/'cross-existing-dedup-review.json')['passed'] and load(task/'official-body-container-check.json')['passed'] and load(task/'status-source-classification.json')['passed']
 source=ET.fromstring(raw);nodes={n.attrib.get('id'):n for n in source.iter() if p.local(n.tag)=='section'};definitions={d['sourceSnapshotIdentityKey']:d for d in load(task/'intake.json')['documents'] if d['ownCodeSectionCandidate']};leaves=omissions=0
 for d in documents:
  row=definitions[d['sourceSnapshotIdentityKey']];node=nodes[row['attributes']['id']];assert sha(ET.tostring(node,encoding='utf-8'))==d['sourceSectionXMLSha256'];tree=p.xml_tree(node);body=load(root/'content/bodies'/(d['id']+'.json'))['html'];rendered,text,rendering,excluded=p.render(tree,d['sourcePage']);proof=p.verify_projection(tree,body)
  assert rendered==body and rendering==d['structuredRendering'] and excluded==d['omissions'] and proof==d['projection'] and sha(p.normative_body(node))==d['retainedStatutoryBodySha256'];leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
 assert leaves==207947 and omissions==6973
 d=documents[0];tree=p.xml_tree(nodes[definitions[d['sourceSnapshotIdentityKey']]['attributes']['id']]);body=load(root/'content/bodies'/(d['id']+'.json'))['html'];bad,count=re.subn(r'(<span data-ul="\d+">)',r'\1UNREVIEWED',body,count=1);assert count==1
 for call in[lambda:p.verify_projection(tree,bad),lambda:p.render(tree,'https://uscode.house.gov/unapproved-source/')]:
  try:call()
  except AssertionError:pass
  else:raise AssertionError('Unreviewed Title10 projection accepted')
 return {'privateSources':3518,'leaves':leaves,'omissions':omissions,'newNegativeCasesRejected':2,'sourceReviewNegativeCasesProvenByFrozenRenderer':60}
