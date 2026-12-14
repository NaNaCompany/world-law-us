"""Build reviewed original English US Code sections;preserve all earlier page bytes."""
from pathlib import Path
import json,os
from source_projection_us import escape,sha
from title5_checks import input_checks as previous_input_checks
from title6_checks import input_checks as previous_combined_input_checks
from title7_checks import input_checks as title7_combined_input_checks
from title8_checks import input_checks as title8_combined_input_checks
from title9_checks import input_checks as title9_combined_input_checks
from title10_checks import input_checks as title10_combined_input_checks
from title11_checks import input_checks as combined_input_checks,context_html
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-us/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temporary=p.with_name(p.name+'.build-tmp');assert not temporary.exists()
 with temporary.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert temporary.read_bytes()==raw;os.replace(temporary,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
registry=load(ROOT/'content/documents.json');documents=registry['documents'];release=load(ROOT/'content/release.json');assert len(documents)==registry['totalDocuments']==8405
all_packages=release['sourcePackages'];packages=all_packages[:3];assert [(r['codeTitle'],r['documents'],r['catalogSha256']) for r in packages[:2]]==[(1,39,'24d83a60f762eeb152b6bba2f0df2ba9e9ab09607811b76fe98d42365fd90aec'),(3,58,'45b4bcf6aca55b6980977b15e7bed64e7abe4a0e72edf94bd0f1ef5c4700f8f1')]
assert len(packages)==3 and (packages[2]['codeTitle'],packages[2]['documents'],packages[2]['catalogSha256'])==(4,47,'53becf87c914571ceb452ee371e36e90a7e968e493fea2694c49ff9f92446243')
assert sha((ROOT/'scripts/source_projection_us_title4.py').read_bytes())=='ec3d851810667dfb5ec59480bd370b6eba6a5323461fd664a7b7053354c77a3a'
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

assert sha((ROOT/'content/pre-title4-preserved-pages.json').read_bytes())=='ea38cd7d7b3df836920c7da794684645fc11f6550fded11b7435da51cae38a72'
previousPages=load(ROOT/'content/pre-title4-preserved-pages.json')['pages'];assert len(previousPages)==97 and set(previousPages)=={d['localPath'] for d in documents[:97]}
for name,digest in previousPages.items():assert sha((ROOT/name).read_bytes())==digest,'Earlier97original bodyHTML changed'
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
languages={'ko':('','미국 법령'),'en':('en/','United States legislation'),'zh':('zh/','美国法律'),'es':('es/','Legislación de Estados Unidos')}
def page(title,url,language,body):return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',language)+'<main>'+body+'</main>'+suffix
pending={}
for d in documents:
 group=[row for row in documents if row['codeTitle']==d['codeTitle'] and row['sourceSha256']==d['sourceSha256']];i=group.index(d)
 assert d['documentLanguage']=='en' and d['repository']=='world-law-us' and d['canonicalUrl']==BASE+d['localPath']
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 facts={'Official source':d['sourcePage'],'Source edition':d['sourceReleaseIdentifier'],'Release current-through label':d['releasePointPublicLaw']+' ('+d['releasePointDate']+')','Source publisher':d['sourcePublisher'],'Source citation':d['sourceCredit'] if d['sourceCredit'] is not None else 'Not provided in original code; separately verified enactment is disclosed below.','XML created (metadata,not release or commencement)':d['sourceXMLCreatedMetadata'],'XML retrieved':d['retrievedAt'],'Commencement/current legal force':'Not independently certified','Official XML SHA-256':d['sourceSha256'],'Retained statutory body SHA-256':d['retainedStatutoryBodySha256']}
 metadata='<details class="source-facts"><summary>Source and edition</summary><dl>'+''.join('<dt>'+escape(k)+'</dt><dd>'+('<a href="'+escape(v)+'">'+escape(v)+'</a>' if k=='Official source' else escape(v))+'</dd>' for k,v in facts.items())+'</dl></details>'
 navigation='<nav><a href="'+BASE+'">U.S. Code directory</a>'
 if i:navigation+='<a rel="prev" href="'+group[i-1]['canonicalUrl']+'">Previous section</a>'
 if i+1<len(group):navigation+='<a rel="next" href="'+group[i+1]['canonicalUrl']+'">Next section</a>'
 navigation+='</nav>'
 article='<article lang="en" data-source-identifier="'+escape(d['sourceIdentifier'])+'"><h1>'+escape(d['title'])+'</h1><p class="edition">'+escape(d['versionLabel'])+'</p>'+metadata+context_html(d)+body+'</article>'
 attribution='<footer>Source: <a href="'+d['sourcePage']+'">Office of the Law Revision Counsel,U.S. House of Representatives</a>. Federal statutory government text: <a href="'+d['rightsUrl']+'">17 U.S.C. §105</a>. Original English,processed text-only reproduction. Source notes,figures,tables,formulas and external material omitted at the marked source positions;factual citations retained separately. No missing wording reconstructed. No government endorsement. <a href="https://nanalab.kr/world-law-portal/">World law portal</a>.</footer>'
 html=page(d['title'],d['canonicalUrl'],'en',navigation+article+attribution);p=ROOT/d['localPath']
 if p.exists():assert p.read_bytes()==html.encode('utf-8'),'Existing source page would change'
 pending[d['localPath']]=html
def items_for(group):return ''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">'+escape(d['sourceReleaseIdentifier'])+' · Original English</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in group)
navigation='<nav class="country-nav">'+''.join('<a href="'+BASE+path+'" lang="'+language+'">'+label+'</a>' for language,(path,label) in languages.items())+'</nav>'
scopes={'ko': '미국 연방법전 Title 1·3·4·5·6·7·8·9·10·11 영어 원문 8,405건, 조문 식별자 8,402개. Title 6·7·8은 비실정법 편찬본입니다. 표를 생략한 부분 재현은 38건이며, 본문 없는 상태 표시 1,125블록은 본문 수에서 제외합니다. 주석·그림·표·수식은 표시된 위치에서 생략합니다. 현재 효력이나 전수 수록을 보증하지 않습니다.', 'en': '8,405 original English U.S. Code source snapshots from Titles 1,3,4,5,6,7,8,9,10 and11; 8,402 identifiers. Titles6,7,8 are non-positive-law compilations.38 partial reproductions omit normative tables;1,125 status-only blocks are not body pages. Notes,figures,tables and formulas are omitted at marked positions. No national completeness or current-force certification.', 'zh': '美国法典第1、3、4、5、6、7、8、9、10和11编英语原文记录8,405份，条文标识8,402个。第6、7、8编为非实定法编纂。38份因省略表格而为部分再现；1,125个状态区块不计为正文页。注释、图、表和公式在标示位置省略。不保证完整收录或当前效力。', 'es': '8.405 registros originales en inglés de los Títulos1,3,4,5,6,7,8,9,10 y11;8.402 identificadores. Los Títulos6,7,8 son compilaciones no promulgadas en su totalidad como derecho positivo.38 reproducciones parciales omiten tablas;1.125 bloques de estado no son páginas de texto. Notas y medios omitidos en posiciones marcadas. Sin garantía de cobertura completa ni vigencia actual.'}
for language,(path,label) in languages.items():pending[path+'index.html']=page(label,BASE+path,language,'<h1>'+label+'</h1>'+navigation+'<p class="scope">'+scopes[language]+'</p><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a></p>'+''.join('<section><h2>U.S. Code · Title '+str(title)+' · Online@119-154</h2><ol>'+items_for([d for d in documents if d['codeTitle']==title])+'</ol></section>' for title in [1,3,4,5,6,7,8,9,10,11])+'<footer>Source: <a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Interface language does not translate the original English statutory body.</footer>')
for name,html in pending.items():put(ROOT/name,html.encode('utf-8'))
save(ROOT/'additions-catalog.json',registry);save(ROOT/'document-manifest.json',registry)
urls=[BASE+path for path,_ in languages.values()]+[d['canonicalUrl'] for d in documents];assert len(urls)==len(set(urls))==8409
put(ROOT/'sitemap.xml',('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(url)+'</loc></url>\n' for url in urls)+'</urlset>\n').encode('utf-8'))
put(ROOT/'robots.txt',('User-agent: *\nAllow: /\n\nSitemap: '+BASE+'sitemap.xml\n').encode('utf-8'))
counts={'distinctCodeSections': 8402, 'sourceSnapshotRecords': 8405, 'sourceTitlePackages': 10, 'localNormativeBodyDocuments': 8367, 'sourceExcerptDocuments': 38, 'localLawDocuments': 8405, 'localHtmlPages': 8409, 'sitemapUrls': 8409, 'noteContainedSectionsNotCounted': 778, 'emptyStatusOnlySourceBlocksNotCounted': 1125, 'emptyRepealedPlaceholdersNotCounted': 610}
publication={'schemaVersion':1,'repository':'world-law-us','publicBase':BASE,'counts':counts,'asOf':release['asOf'],'languages':list(languages),'languagePaths':{k:v[0] for k,v in languages.items()},'sourceFamily':registry['sourceFamily'],'sourceFamilies':registry['sourceFamilies'],'officialRelease':'Online@119-154','textOnly':True,'pdfsProvided':False,'imagesProvided':False,'machineTranslation':False,'allFourPublisherIntegrationsInEveryHTML':True,'GTMNoscriptInEveryHTML':True,'localPreviewGuardBeforeIntegrations':True,'sharedBookBanner':'https://nanalab.kr/src_cdn/banner/astra.js','nationalCompletenessCertified':False,'currentLegalForceCertified':False}
for name in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/name,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us','pages':{name:sha(html) for name,html in pending.items()},'counts':counts})
print(json.dumps({'builtHTML':8409,'originalEnglishSourceSnapshots':8405,'distinctCodeIdentifiers':8402,'sitemapURLs':8409,'machineTranslatedBodies':0}))
