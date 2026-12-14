"""Build reviewed original English US Code sections;preserve all earlier page bytes."""
from pathlib import Path
import json,os
from source_projection_us import escape,sha
from title5_checks import input_checks,context_html
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-us/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temporary=p.with_name(p.name+'.build-tmp');assert not temporary.exists()
 with temporary.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert temporary.read_bytes()==raw;os.replace(temporary,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
registry=load(ROOT/'content/documents.json');documents=registry['documents'];release=load(ROOT/'content/release.json');assert len(documents)==registry['totalDocuments']==1273
all_packages=release['sourcePackages'];packages=all_packages[:3];assert [(r['codeTitle'],r['documents'],r['catalogSha256']) for r in packages[:2]]==[(1,39,'24d83a60f762eeb152b6bba2f0df2ba9e9ab09607811b76fe98d42365fd90aec'),(3,58,'45b4bcf6aca55b6980977b15e7bed64e7abe4a0e72edf94bd0f1ef5c4700f8f1')]
assert len(packages)==3 and (packages[2]['codeTitle'],packages[2]['documents'],packages[2]['catalogSha256'])==(4,47,'53becf87c914571ceb452ee371e36e90a7e968e493fea2694c49ff9f92446243')
assert sha((ROOT/'scripts/source_projection_us_title4.py').read_bytes())=='ec3d851810667dfb5ec59480bd370b6eba6a5323461fd664a7b7053354c77a3a'
parts=[]
for package in packages:
 raw=(ROOT/package['catalogPath']).read_bytes();assert sha(raw)==package['catalogSha256'];part=load(ROOT/package['catalogPath']);assert len(part['documents'])==part['totalDocuments']==package['documents'];assert all(d['codeTitle']==package['codeTitle'] for d in part['documents']);parts+=part['documents']
assert parts==documents[:144]
title5_documents=input_checks(ROOT,registry,release)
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
 facts={'Official source':d['sourcePage'],'Source edition':d['sourceReleaseIdentifier'],'Release current-through label':d['releasePointPublicLaw']+' ('+d['releasePointDate']+')','Source publisher':d['sourcePublisher'],'Source citation':d['sourceCredit'],'XML created (metadata,not release or commencement)':d['sourceXMLCreatedMetadata'],'XML retrieved':d['retrievedAt'],'Commencement/current legal force':'Not independently certified','Official XML SHA-256':d['sourceSha256'],'Retained statutory body SHA-256':d['retainedStatutoryBodySha256']}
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
scopes={'ko':'미국 연방법전 Title 1·3·4·5 원문 기록 1,273건(고유 조문 식별자 1,271개). 규범적 표를 생략한 9건은 부분 재현입니다. 본문 없는 폐지 표지 6개는 본문 수에 포함하지 않습니다. 원문은 영어입니다. 공식 OLRC 판본 Online@119-154를 가공하여 텍스트만 제공합니다. 주석·그림·표·수식은 표시된 위치에서 생략합니다. 국가 전체 법령의 전수 수록이나 현재 효력을 보증하지 않습니다.','en':'1,273 original code source records from U.S. Code Titles 1, 3, 4 and 5 (1,271 code identifiers). Nine partial reproductions omit normative tables. Six empty repealed placeholders are not counted as statutory bodies. Original English from official OLRC release Online@119-154;processed text-only reproduction. Notes,figures,tables and formulas omitted at marked source positions. Not complete national coverage or a certification of current legal force.','zh':'美国法典第1、3、4和5编的1273份原文记录（1271个条文标识符）。其中9份省略规范性表格，仅为部分再现。不将6个无正文的废止占位条目计入条文正文数量。正文为英语原文，来源于官方OLRC版本Online@119-154。仅提供处理后的文字，注释、图形、表格和公式在标示位置省略。不保证完整收录或当前法律效力。','es':'1273 registros originales de los Títulos 1, 3, 4 y 5 del Código de Estados Unidos (1271 identificadores de sección). Nueve reproducciones parciales omiten tablas normativas. No se cuentan como texto normativo seis entradas derogadas sin cuerpo. Texto original en inglés de la versión oficial OLRC Online@119-154. Reproducción procesada de texto;notas,figuras,tablas y fórmulas omitidas en las posiciones indicadas. No garantiza cobertura nacional completa ni vigencia jurídica actual.'}
for language,(path,label) in languages.items():pending[path+'index.html']=page(label,BASE+path,language,'<h1>'+label+'</h1>'+navigation+'<p class="scope">'+scopes[language]+'</p><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a></p>'+''.join('<section><h2>U.S. Code · Title '+str(title)+' · Online@119-154</h2><ol>'+items_for([d for d in documents if d['codeTitle']==title])+'</ol></section>' for title in [1,3,4,5])+'<footer>Source: <a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Interface language does not translate the original English statutory body.</footer>')
for name,html in pending.items():put(ROOT/name,html.encode('utf-8'))
save(ROOT/'additions-catalog.json',registry);save(ROOT/'document-manifest.json',registry)
urls=[BASE+path for path,_ in languages.values()]+[d['canonicalUrl'] for d in documents];assert len(urls)==len(set(urls))==1277
put(ROOT/'sitemap.xml',('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(url)+'</loc></url>\n' for url in urls)+'</urlset>\n').encode('utf-8'))
put(ROOT/'robots.txt',('User-agent: *\nAllow: /\n\nSitemap: '+BASE+'sitemap.xml\n').encode('utf-8'))
counts={'distinctCodeSections': 1271, 'sourceSnapshotRecords': 1273, 'sourceTitlePackages': 4, 'localNormativeBodyDocuments': 1264, 'sourceExcerptDocuments': 9, 'localLawDocuments': 1273, 'localHtmlPages': 1277, 'sitemapUrls': 1277, 'noteContainedSectionsNotCounted': 235, 'emptyStatusOnlySourceBlocksNotCounted': 40, 'emptyRepealedPlaceholdersNotCounted': 33}
publication={'schemaVersion':1,'repository':'world-law-us','publicBase':BASE,'counts':counts,'asOf':release['asOf'],'languages':list(languages),'languagePaths':{k:v[0] for k,v in languages.items()},'sourceFamily':'OLRC-USLM-positive-law-code-sections','officialRelease':'Online@119-154','textOnly':True,'pdfsProvided':False,'imagesProvided':False,'machineTranslation':False,'allFourPublisherIntegrationsInEveryHTML':True,'GTMNoscriptInEveryHTML':True,'localPreviewGuardBeforeIntegrations':True,'sharedBookBanner':'https://nanalab.kr/src_cdn/banner/astra.js','nationalCompletenessCertified':False,'currentLegalForceCertified':False}
for name in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/name,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us','pages':{name:sha(html) for name,html in pending.items()},'counts':counts})
print(json.dumps({'builtHTML':1277,'originalEnglishSourceSnapshots':1273,'distinctCodeIdentifiers':1271,'sitemapURLs':1277,'machineTranslatedBodies':0}))
