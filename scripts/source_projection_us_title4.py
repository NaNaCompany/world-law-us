"""Exact USLM section projection. Source notes/media/layout objects are explicit omissions."""
from collections import Counter
from html import escape as html_escape
from html.parser import HTMLParser
import hashlib,json
VERSION='uslm-section-text-v2-omitted-xhtml'
APPROVED_SOURCE_TREE_SHA256={'2398a250ba4b97b0abac6d59052ecbf520f198759bc187b068b418be5a276fa8', '8b8f5a0ffc5de22ac3ebaa09f9cc51dc3cd72c226f066b039a187c5530447aca', '8c6f5534d5246a83264764b09e9c779233c531bb720efda2a91399acf70723cc', '01a2fa4abda54cb70eb5cac1cb5fedf7868359be7f4fccdfabbbee246d9a507f', '9ef4685ed2595c2c1fde4d0fbf44ce0fd473e014e10ae9acdeff81e5d8b0c11f', 'a0617cf8c7fe4f3fb09e49f693ffa5b532e8bdbcbd1ab164e20c4ec0444829a1', '76e80de4665460f968825e9c8577b7d588af2287921efa0871c8aebe9e12ae76', '65b83b81fb613742eece1d9ebe79153187b1351b132fc3cda38c3ad74c8c978e', '0c0da0404e392379ef092f66fc2528f40b7c08c4a69b4fa658b535d459cd5043', '6acf8af542f334f1e02b91b2f62c26837b7ea75f71b9a88d2e2d73f88cc4cb3f', '3f541c1733dd2032a6793bb5d9c7f904f74a05c6f8575b8fe14e1252c73d473f', 'bff83ee935c96d7da9281741c1f3fd6d63c33f2966f259753581c6604ad44b25', '038140c3e145aa7488e7fff84f31f76008d8c9e0420caaf5423691d71a840bcd', '8b6dab8ce8aae3c27574a631a6faf5c68eb7420de0778bd8ec82ac74994f28cd', '502bf88efdbe98e41e7972d5e7166767829074345f612fe4a2d22218583baa8c', '7b3adf286de796178807c812434e117158255acf5459be6d78384f5bb34f5668', '572f92c00c40f8abb1dd96ffac949535099af0ff8d74697f40e31406caacab45', 'ed3e05c2567f52ac541f05e93d650d7f1bebcd3a1452d44324438427baa338eb', '267a1eb16afa4226e583ae6f6ccdf6055d8017353b645d4092b819df889be133', '296b71d2f9d3a5c999f0bc82f3f757a33535a57b95e1ae7ec465b7b56fcd3949', '89902b1444407808f7e6efe4c985ee341724b271097522b58c62f1bbb4a8463f', '47602f225d03bd9ae4c4bcbb9e53903ecf38428b389962ae4f155f8bae47b85f', 'fe4fa7d686cff14c2d736adff8e1bfb0ef00243b4ca28f46de578206ef75d52a', 'f2e60c635ac04c4b47bed851fff912c558efda8f78e09f81da1e04a405ff1605', 'f75a835a44007b3a026c2f9ee242cda06be88e78476e2171e626df16754a770d', '93a75e5a342f43175d983621ca4127736bb10a98b86f4b35f2af68b75ed2d586', 'eecfb62f9cc46666c7f532fe25010950eb82f9bbebb42eef8a693def008c18d8', '4df359016e56473f3c83460e51fa1438a878e88a5757a12274c2fba2aa108cb4', '545764eeb9a6228d33db3bb76dd366746a6bff9295e75f5877e3cd114b680f38', 'cca2a818e7852b251541473550bef286efd71fd0704534026f0e96ae7e52aa49', 'b3834401c2774907b75c996d737fb223ccb96cf368001c531de9c5b3b286cb77', '08df780120d2977dbccee90838141ef15a134c8ea28210f68a1ad2a99a5a79d1', '95871e9893ef8af6bd8ae14a91e5dbc60f6511f4cb32a00a97450d681881387e', '2c46207cf6331b4fa6833e06ce45f68ee48ba1fefffa6e753474abe05df80616', '0d258bc13e8a63b10dc84f6e4f5d429a68f020c782cb8a955dcb07bac4ca3218', '2dc7377ae8af6ecfc62493df3d6e25e6e3ef7fa209905b8ef59c69788b75cce2', '79339e9a6c649118c77f6ba34cef625ee7f1666ebcf576055dc5c3f6b55dbdab', '9be17adbf0fabb8661b8f755ed3a34e6a5f1c7d1dda50f5ba1a5f136dd8120a0', '1c82d2c0b5c00288fe71334a93ac7ebf16a1c858c705e0e66d391ec3e274bbee', 'fbbae9ea72081c859dc5f41211f4b07073f297058d9fe06d81ff9d4f02beedeb', '50e5bb4f3e987a31c030b8a170c7a8e0dbae06a8cbf4fa6379bd3b51e33ec8ac', 'c00df475d7fe89852a06dba696cb7752f8c36ec43612fe69fb1d79f3fdc2b0f5', '3c5f78dd18e0d8ed35af9fb57f104ecdd13a186894cf6abb8a26e302436b216c', '26d40261ab1ed7231d3f8997d802c069320c857324e08c8886dee0528d964308', 'b541197f60db7760642a3155c195a4ea8dfb7774e2cb2267b825917a33450fdb', '6ec98ea89dc84e28df3251af4aecbddeb4fc12fd944c1c0994dc2b10005e32d9', '4ca202cf45e4b6491419b0df39dc1a7de0ac5e9c1e25a9ec189d3c383ccb8a5c'}
APPROVED_OMITTED_QUALIFIED_TAGS={'{http://www.w3.org/1999/xhtml}thead', '{http://www.w3.org/1999/xhtml}colgroup', '{http://www.w3.org/1999/xhtml}td', '{http://www.w3.org/1999/xhtml}sup', '{http://www.w3.org/1999/xhtml}tbody', '{http://www.w3.org/1999/xhtml}th', '{http://www.w3.org/1999/xhtml}p', '{http://www.w3.org/1999/xhtml}span', '{http://www.w3.org/1999/xhtml}table', '{http://www.w3.org/1999/xhtml}col', '{http://www.w3.org/1999/xhtml}b', '{http://www.w3.org/1999/xhtml}sub', '{http://www.w3.org/1999/xhtml}i', '{http://www.w3.org/1999/xhtml}tr', '{http://www.w3.org/1999/xhtml}a'}
NAMESPACE='http://xml.house.gov/schemas/uslm/1.0'
EXCLUDE={'note':'editorial-or-separately-classifiable-note','notes':'editorial-or-separately-classifiable-notes','sourceCredit':'factual-source-credit-outside-statutory-body','toc':'editorial-navigation','table':'table','figure':'figure','img':'figure','math':'formula','formula':'formula','svg':'figure','object':'external-object','file':'external-file'}
INLINE={'num':'span','heading':'span','ref':'span','date':'span','i':'span','b':'span','inline':'span','sup':'sup','sub':'sub'}
ALLOWED={'section','num','heading','content','p','subsection','paragraph','subparagraph','clause','subclause','chapeau','continuation','ref','date','i','b','inline','sup','sub'}
def sha(b):return hashlib.sha256(b if isinstance(b,bytes) else b.encode('utf-8')).hexdigest()
def js(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'))
def escape(s,quote=True):return html_escape(s,quote=quote).replace('\r','&#13;').replace('\n','&#10;').replace('\t','&#9;')
def local(tag):return tag.rsplit('}',1)[-1]
def xml_tree(n):
 children=[]
 if n.text is not None:children.append(n.text)
 for c in n:
  children.append(xml_tree(c))
  if c.tail is not None:children.append(c.tail)
 return {'tag':n.tag,'attr':dict(n.attrib),'children':children}
def normative_body(section):
 def retain(n):
  if local(n.tag) in EXCLUDE:return ''
  value=n.text or ''
  for c in n:value+=retain(c)+(c.tail or '')
  return value
 return ''.join(retain(c) for c in section if local(c.tag) not in ['num','heading'])
def render(source,official):
 assert sha(js(source)) in APPROVED_SOURCE_TREE_SHA256,'Unreviewed Title4source tree'
 nodes=[];leaves=[];positions={};leaf_positions={};tagcounts=Counter()
 def enumerate_source(n,path,blocked=False):
  if isinstance(n,str):leaf_positions[path]=len(leaves);leaves.append(n);return
  assert set(n)=={'tag','attr','children'}
  if not n['tag'].startswith('{'+NAMESPACE+'}'):assert blocked and n['tag'] in APPROVED_OMITTED_QUALIFIED_TAGS,'Foreign namespace outside exact reviewed omission'
  positions[path]=len(nodes);nodes.append(n);tagcounts[local(n['tag'])]+=1
  for i,c in enumerate(n['children']):enumerate_source(c,path+'/children/'+str(i),blocked or local(n['tag']) in EXCLUDE)
 enumerate_source(source,'/section');retained=[];omissions=[]
 def make(n,path):
  if isinstance(n,str):
   index=leaf_positions[path];retained.append(index);return '<span data-ul="'+str(index)+'">'+escape(n)+'</span>'
  index=positions[path];tag=local(n['tag'])
  if tag in EXCLUDE:
   row={'sourcePosition':path,'sourceNode':index,'tag':tag,'reason':EXCLUDE[tag],'subtreeSha256':sha(js(n)),'officialURL':official,'notice':'Portal omission. This notice is not statutory wording.'};omissions.append(row)
   return '<aside class="us-omission" data-uo="'+str(index)+'"><strong>Omitted: '+escape(EXCLUDE[tag])+'</strong><p>This source subtree is omitted from this text-only reproduction. This notice is not statutory wording.</p><a href="'+escape(official)+'">Official source</a></aside>'
  assert tag in ALLOWED,('Unreviewed retained USLM element',tag,path)
  htmltag=INLINE.get(tag,'div');content=''.join(make(c,path+'/children/'+str(i)) for i,c in enumerate(n['children']))
  return '<'+htmltag+' data-un="'+tag+':'+str(index)+'" data-ut="'+escape(n['tag'])+'" data-ua="'+escape(js(n['attr']))+'">'+content+'</'+htmltag+'>'
 html='<div class="us-structured-source" data-us-renderer="'+VERSION+'">'+make(source,'/section')+'</div>';text=''.join(leaves[i] for i in retained)
 structure={'renderer':VERSION,'htmlSha256':sha(html),'textSha256':sha(text),'sourceTreeSha256':sha(js(source)),'sourceLeafSequenceSha256':sha(js(leaves)),'retainedLeafSequenceSha256':sha(js([leaves[i] for i in retained])),'sourceNodes':len(nodes),'sourceLeaves':len(leaves),'retainedLeaves':len(retained),'retainedCharacters':len(text),'sourceTagCounts':dict(tagcounts),'omittedSubtrees':len(omissions)}
 return html,text,structure,omissions
class Projection(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.stack=[];self.nodes=[];self.leaves=[];self.omissions=[];self.capture=None
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);parent=next((n for _,n in reversed(self.stack) if n is not None),None);node=a.get('data-un')
  if node:self.nodes.append((node,parent,a['data-ut'],json.loads(a['data-ua'])))
  if 'data-uo' in a:self.omissions.append(int(a['data-uo']))
  if 'data-ul' in a:assert self.capture is None;self.capture=[int(a['data-ul']),parent,'']
  assert tag not in ['script','img','svg','table','math','iframe','object','embed']
  self.stack.append((tag,node))
 def handle_data(self,data):
  if self.capture is not None:self.capture[2]+=data
 def handle_endtag(self,tag):
  assert self.stack and self.stack[-1][0]==tag,('Unbalanced source projection',tag)
  if self.capture is not None and tag=='span' and self.stack[-1][1] is None:self.leaves.append(tuple(self.capture));self.capture=None
  self.stack.pop()
def verify_projection(source,html):
 assert sha(js(source)) in APPROVED_SOURCE_TREE_SHA256,'Unreviewed Title4source tree'
 # Independent traversal enumerates every source node/leaf before exclusion.
 expected_nodes=[];expected_leaves=[];expected_omissions=[];ni=0;li=0
 def walk(n,parent=None,blocked=False):
  nonlocal ni,li
  if isinstance(n,str):
   if not blocked:expected_leaves.append((li,parent,n))
   li+=1;return
  index=ni;ni+=1;tag=local(n['tag']);identity=tag+':'+str(index);omit=tag in EXCLUDE
  if not n['tag'].startswith('{'+NAMESPACE+'}'):assert blocked and n['tag'] in APPROVED_OMITTED_QUALIFIED_TAGS
  if omit and not blocked:expected_omissions.append(index)
  if not blocked and not omit:assert tag in ALLOWED;expected_nodes.append((identity,parent,n['tag'],n['attr']))
  for c in n['children']:walk(c,identity,blocked or omit)
 walk(source);p=Projection();p.feed(html);p.close();assert not p.stack and p.capture is None
 assert p.nodes==expected_nodes,'Source node order/parents/namespaces/attributes differ'
 assert p.leaves==expected_leaves,'Retained source text/order/parents differ'
 assert p.omissions==expected_omissions,'Source-subtree omission partition differs'
 return {'sourceNodes':ni,'sourceLeaves':li,'retainedNodes':len(expected_nodes),'retainedLeaves':len(expected_leaves),'omittedSubtrees':len(expected_omissions)}
