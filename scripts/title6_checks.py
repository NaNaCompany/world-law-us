"""Exact Title6 source-family checks with immutable,read-only legacy metadata views."""
from pathlib import Path
from html import escape
import hashlib,json,re,xml.etree.ElementTree as ET
CATALOG='catalog-shards/us-title6-pl119-154-20261214.json'
CATALOG_SHA='188b9f05374963b814ec16e37ec949c6d4600b5eb003fde8b20769fb1d4d891c'
SOURCE_SHA='bd0b8e0430158c7dadbfa3e80e25a5e3326683842c884ffa63de5565047a0997'
RENDERER_SHA='3f845ffe5c02463194a64a219c9b7d51d9dc7056ed1971fe3365e5d8832bbb4f'
PINS_SHA='262cd6c30689b42f8c157de600ff4d466f3df5df31f7286bedfd1a9211b5e40b'
LEGACY_SHA='aa35924a169fabe25fc4706e0668a5c077b7f8319d5625fa91cd78a85e2f4026'
PRESERVED_SHA='237694826abea9809cca124a2c22bc599571758ec7821bd1e8d37a66a72058e2'
BASE='https://nanalab.kr/world-law-us/'
FAMILY='OLRC-USLM-nonpositive-law-code-sections'
def sha(raw):return hashlib.sha256(raw if isinstance(raw,bytes) else raw.encode('utf-8')).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
class FrozenRegistry:
    def __init__(self,value):self.value=value
    def read_text(self,encoding='utf-8-sig'):return json.dumps(self.value,ensure_ascii=False)
class LegacyRoot:
    """Only old content/documents.json metadata is virtual;all actual files stay real."""
    def __init__(self,root,registry):self.root=root;self.registry=registry
    def __truediv__(self,name):
        return FrozenRegistry(self.registry) if str(name)=='content/documents.json' else self.root/name
def input_checks(root,registry,release):
    assert registry['sourceFamily']=='OLRC-USLM-code-sections-mixed-title-status'
    assert registry['sourceFamilies']==['OLRC-USLM-positive-law-code-sections',FAMILY]
    documents=registry['documents'];assert len(documents)==registry['totalDocuments']==registry['sourceSnapshotRecords']==1825
    assert registry['distinctCodeSections']==1823 and registry['distinctRetainedBodyHashes']==1812
    legacy_raw=(root/'content/pre-title6-legacy-inputs.json').read_bytes();assert sha(legacy_raw)==LEGACY_SHA;legacy=json.loads(legacy_raw)
    assert len(release['sourcePackages'])==5 and [p['codeTitle'] for p in release['sourcePackages']]==[1,3,4,5,6]
    assert release['sourcePackages'][:4]==legacy['release']['sourcePackages']
    previous=[]
    for package in legacy['release']['sourcePackages']:
        raw=(root/package['catalogPath']).read_bytes();assert sha(raw)==package['catalogSha256'];catalog=json.loads(raw);assert len(catalog['documents'])==package['documents'];previous.extend(catalog['documents'])
    assert len(previous)==1273 and documents[:1273]==previous
    old_registry={**legacy['registryHeader'],'documents':previous}
    assert old_registry['totalDocuments']==1273 and old_registry['distinctCodeSections']==1271
    raw=(root/CATALOG).read_bytes();assert sha(raw)==CATALOG_SHA and len(raw)==5306487;new=json.loads(raw)
    assert new['sourceFamily']==FAMILY and len(new['documents'])==new['totalDocuments']==new['distinctCodeSections']==552
    assert documents[1273:]==new['documents'] and new['distinctRetainedBodyHashes']==552
    assert sha((root/'scripts/source_projection_us_title6.py').read_bytes())==RENDERER_SHA
    assert sha((root/'scripts/source_projection_us_title6-pins.json').read_bytes())==PINS_SHA
    pins=load(root/'scripts/source_projection_us_title6-pins.json');assert pins['sourceXMLSha256']==SOURCE_SHA and len(pins['records'])==552
    raw=(root/'content/pre-title6-preserved-pages.json').read_bytes();assert sha(raw)==PRESERVED_SHA;preserved=json.loads(raw)
    assert len(preserved['pages'])==1273 and set(preserved['pages'])=={d['localPath'] for d in previous}
    for path,digest in preserved['pages'].items():assert sha((root/path).read_bytes())==digest,'Earlier source HTML changed'
    assert len({d['id'] for d in documents})==1825 and len({d['sourceIdentifier'] for d in documents})==1823 and len({d['retainedStatutoryBodySha256'] for d in documents})==1812
    assert sum(d['retainedStatutoryBodyNonWhitespaceCharacters'] for d in documents)==4197747
    return {'documents':new['documents'],'legacy_registry':old_registry,'legacy_release':legacy['release'],'legacy_root':LegacyRoot(root,old_registry)}
def context_html(d):
    if d['codeTitle']!=6:
        from title5_checks import context_html as previous_context
        return previous_context(d)
    context=''.join('<li>'+escape(str(c['heading'] or c['sourceIdentifier']))+'</li>' for c in d['sourceContext'])
    return '<p class="scope">Official non-positive-law federal code compilation. The entire title is not certified enacted as positive law. Source enactment citations and statutory context are preserved; current legal force is not independently certified.</p><details class="source-facts"><summary>Statutory context</summary><ul>'+context+'</ul></details>'
def validate_documents(root,registry,release,landings):
    views=input_checks(root,registry,release);documents=views['documents'];old=registry['documents'][:1273];old_ids={d['id'] for d in old};old_hashes={d['retainedStatutoryBodySha256'] for d in old};old_sources={d['sourceIdentifier'] for d in old};keys=set();numbers=set();hashes=set();aliases=[];leaves=omissions=characters=0
    for d in documents:
        assert d['country']=='US' and d['repository']=='world-law-us' and d['kind']=='statutory-code-section' and d['documentLanguage']=='en' and d['codeTitle']==6 and d['machineTranslation'] is False
        assert d['id'] not in old_ids and d['sourceIdentifier'] not in old_sources and d['retainedStatutoryBodySha256'] not in old_hashes
        assert re.fullmatch(r'us-usc-t6-s[0-9]+[a-z0-9]*(?:-[0-9]+)?-pl119-154-bd0b8e043015',d['id'])
        route=d['id'][len('us-usc-t6-'):].split('-pl119')[0];assert d['sourcePage']=='https://uscode.house.gov/us/usc/119-154/t6/'+route+'/'
        assert d['sourceIdentifier']=='/us/usc/t6/s'+d['sectionNumber'];assert d['sourceSnapshotIdentityKey']==d['sourceIdentifier']+'|'+d['sourceSectionXMLSha256']
        assert d['sourceSnapshotIdentityKey'] not in keys and d['sourceIdentifier'] not in numbers and d['retainedStatutoryBodySha256'] not in hashes
        keys.add(d['sourceSnapshotIdentityKey']);numbers.add(d['sourceIdentifier']);hashes.add(d['retainedStatutoryBodySha256'])
        assert d['sourceSha256']==SOURCE_SHA and d['archiveSha256']=='c30ee36f90fe6e4c4fe8278181dd0b64a3e7e67a3554764ec21fcd1f9930ec79'
        assert d['sourceData']=='https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc06@119-154.zip'
        assert d['positiveLawTitleMetadataObserved'] is False and d['authoritativePromulgatedOriginal'] is False and d['currentLegalForceCertified'] is False
        assert d['sourceReleaseIdentifier']==d['revisionIdentifier']=='Online@119-154' and d['releasePointDate']=='2026-12-02' and d['sourceXMLCreatedMetadata']=='2026-09-09T11:00:14'
        assert d['effectiveDate'] is None and d['originalExecutionDate'] is None
        assert d['sourceReuseReview']['retainedBodyOnlyApproved'] and d['sourceReuseReview']['policy']=='US-government-legislative-text-17USC105' and d['sourceReuseReview']['sourceSha256']==SOURCE_SHA and d['sourceReuseReview']['sourceIdentifier']==d['sourceIdentifier']
        assert d['sourceCredit'] and d['sourceContext'][0]['sourceIdentifier']=='/us/usc/t6'
        assert not d['officialSourceExcerpt'] and d['sameNumberedSeparateEnactment'] is False and d['sameWordingDifferentContext'] is None and not d['retainedInlineFactualRepealNotices']
        assert not [o for o in d['omissions'] if o['reason']=='table'] and 'non-positive-law Title 6 compilation' in d['versionLabel']
        alias=d['officialIndexAddressAlias']
        if alias:
            assert alias['sourceSnapshotIdentityKey']==d['sourceSnapshotIdentityKey'] and alias['sourceIdentifierUnchanged']==d['sourceIdentifier'] and alias['officialURL']==d['sourcePage'];aliases.append(d['sourceIdentifier'])
        else:assert route=='s'+d['sectionNumber']
        assert d['localPath']=='world-laws/'+d['id']+'.html' and d['canonicalUrl']==BASE+d['localPath']
        body=load(root/'content/bodies'/(d['id']+'.json'))['html'];html=(root/d['localPath']).read_text(encoding='utf-8');assert sha(body)==d['structuredRendering']['htmlSha256'] and html.count(body)==1 and context_html(d) in html and html.count('<article ')==1
        assert d['structuredRendering']['renderer']=='uslm-section-text-v4-title6';assert d['retainedStatutoryBodyNonWhitespaceCharacters']>0;leaves+=d['projection']['retainedLeaves'];omissions+=d['projection']['omittedSubtrees'];characters+=d['retainedStatutoryBodyNonWhitespaceCharacters']
        for landing in landings:assert landing.count('href="'+d['canonicalUrl']+'"')==1
    assert len(keys)==len(numbers)==len(hashes)==552 and sorted(aliases)==sorted(['/us/usc/t6/s124h–1','/us/usc/t6/s124m–1','/us/usc/t6/s124n–1','/us/usc/t6/s321o–1'])
    assert leaves==50071 and omissions==1105 and characters==1526851
    return documents
def validate_private(root,task,documents):
    import source_projection_us_title6 as p
    raw=(task/'title06-source.xml').read_bytes();assert sha(raw)==SOURCE_SHA
    review=load(task/'source-review.json');assert sha((task/'source-review.json').read_bytes())=='ecebc281417df3d5d6043c3b2de4ba91705a5438fc4fdecedcc786306b16e3e9'
    assert review['passed'] and review['privateSourcesProjected']==552 and review['negativeCasesRejected']==40 and load(task/'official-body-container-check.json')['passed'] and load(task/'cross-existing-dedup-review.json')['passed']
    source=ET.fromstring(raw);nodes={n.attrib.get('id'):n for n in source.iter() if p.local(n.tag)=='section'};definitions={d['sourceSnapshotIdentityKey']:d for d in load(task/'intake.json')['documents'] if d['ownCodeSectionCandidate']};leaves=omissions=0
    for d in documents:
        row=definitions[d['sourceSnapshotIdentityKey']];node=nodes[row['attributes']['id']];assert sha(ET.tostring(node,encoding='utf-8'))==d['sourceSectionXMLSha256'];tree=p.xml_tree(node);body=load(root/'content/bodies'/(d['id']+'.json'))['html'];fragment,text,rendering,excluded=p.render(tree,d['sourcePage']);proof=p.verify_projection(tree,body)
        assert fragment==body and rendering==d['structuredRendering'] and excluded==d['omissions'] and proof==d['projection'] and sha(p.normative_body(node))==d['retainedStatutoryBodySha256'];leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
    assert leaves==50071 and omissions==1105
    d=documents[0];tree=p.xml_tree(nodes[definitions[d['sourceSnapshotIdentityKey']]['attributes']['id']]);body=load(root/'content/bodies'/(d['id']+'.json'))['html'];bad,count=re.subn(r'(<span data-ul="\d+">)',r'\1UNREVIEWED',body,count=1);assert count==1
    for call in [lambda:p.verify_projection(tree,bad),lambda:p.render(tree,'https://uscode.house.gov/unapproved-source/')]:
        try:call()
        except AssertionError:pass
        else:raise AssertionError('Unreviewed Title6 projection accepted')
    return {'privateSources':552,'leaves':leaves,'omissions':omissions,'newNegativeCasesRejected':2,'sourceReviewNegativeCasesProvenByFrozenRenderer':40}
