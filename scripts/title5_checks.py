"""Additional exact Title5 checks; earlier Title1/3/4 assertions remain in validate_site.py."""
from pathlib import Path
from html import escape
from collections import defaultdict
import hashlib
import json
import re
import xml.etree.ElementTree as ET

CATALOG = 'catalog-shards/us-title5-pl119-154-20261214.json'
CATALOG_SHA = '413f8edef8ccd0de54ef99453f773cb4d7909a65171c5e6b579c1bfdbb475ebc'
SOURCE_XML_SHA = '624ae40ad14dd3251e5a6440889483bce55159f37d02f114cbe130b1b42e1e0a'
RENDERER_SHA = '2bcf59ac9135c0b1c14d8e536d371708b5d7a30f78a29705993f9233ff70c888'
PINS_SHA = '98deeff5d8b08ab13d77d688aa0596caa185cf28c8a8a925d10d08e1e013b1e8'
PRESERVED_PAGES_SHA = '5bba6d33526a330f21134dabc9479731ca7eb32840dc18e878dd649b89212dee'
BASE = 'https://nanalab.kr/world-law-us/'

def sha(raw):
    return hashlib.sha256(raw if isinstance(raw, bytes) else raw.encode('utf-8')).hexdigest()

def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def input_checks(root, registry, release):
    assert len(registry['documents']) == registry['totalDocuments'] == 1273
    assert registry['distinctCodeSections'] == 1271
    assert len(release['sourcePackages']) == 4
    assert [p['codeTitle'] for p in release['sourcePackages']] == [1, 3, 4, 5]
    raw = (root / CATALOG).read_bytes()
    assert sha(raw) == CATALOG_SHA and len(raw) == 10928367
    catalog = json.loads(raw)
    assert catalog['totalDocuments'] == len(catalog['documents']) == 1129
    assert catalog['distinctCodeSections'] == 1127
    assert registry['documents'][144:] == catalog['documents']
    assert sha((root / 'scripts/source_projection_us_title5.py').read_bytes()) == RENDERER_SHA
    assert sha((root / 'scripts/source_projection_us_title5-pins.json').read_bytes()) == PINS_SHA
    pins = load(root / 'scripts/source_projection_us_title5-pins.json')
    assert pins['sourceXMLSha256'] == SOURCE_XML_SHA
    assert len(pins['records']) == 1129
    assert sha((root / 'content/pre-title5-preserved-pages.json').read_bytes()) == PRESERVED_PAGES_SHA
    saved = load(root / 'content/pre-title5-preserved-pages.json')
    assert len(saved['pages']) == 144
    assert set(saved['pages']) == {d['localPath'] for d in registry['documents'][:144]}
    for name, digest in saved['pages'].items():
        assert sha((root / name).read_bytes()) == digest, 'Earlier source HTML changed'
    return catalog['documents']

def context_html(document):
    if document['codeTitle'] != 5:
        return ''
    contexts = ''.join('<li>' + escape(str(c['heading'] or c['sourceIdentifier'])) + '</li>' for c in document['sourceContext'])
    result = '<details class="source-facts"><summary>Statutory context</summary><ul>' + contexts + '</ul></details>'
    if document['sameNumberedSeparateEnactment']:
        result += '<p class="scope">The official source separately lists more than one section with this number. This page preserves the identified enactment and its source citation.</p>'
        result += '<p class="edition">Separate source enactment: ' + escape(document['sourceCredit']) + '</p>'
    same = document.get('sameWordingDifferentContext')
    if same:
        result += '<p class="scope">The retained wording also appears in separately identified statutory contexts: ' + ', '.join('<a href="' + BASE + 'world-laws/' + escape(i) + '.html">' + escape(i.split('-pl119')[0].replace('us-usc-t5-s', '5 U.S.C. §')) + '</a>' for i in same['peerIDs']) + '. Each source identity and citation is preserved.</p>'
    if document['officialSourceExcerpt']:
        result += '<p class="scope"><strong>Partial reproduction.</strong> Normative tables are omitted. <a href="' + escape(document['sourcePage']) + '">Read the official source for the omitted material.</a></p>'
    return result

def validate_documents(root, all_documents, release, landings):
    documents = input_checks(root, load(root / 'content/documents.json'), release)
    identities = set()
    code_ids = set()
    numbered = defaultdict(list)
    hashes = defaultdict(list)
    all_ids = {d['id'] for d in all_documents[:144]}
    for d in documents:
        assert d['id'] not in all_ids
        all_ids.add(d['id'])
        assert d['country'] == 'US' and d['repository'] == 'world-law-us' and d['kind'] == 'statutory-code-section'
        assert d['documentLanguage'] == 'en' and d['codeTitle'] == 5 and not d['machineTranslation']
        assert re.fullmatch(r'us-usc-t5-s[0-9]+[a-z0-9]*(?:-[0-9]+)?-pl119-154-624ae40ad14d', d['id'])
        assert d['sourceIdentifier'] == '/us/usc/t5/s' + d['sectionNumber']
        key = d['sourceIdentifier'] + '|' + d['sourceSectionXMLSha256']
        assert d['sourceSnapshotIdentityKey'] == key and key not in identities
        identities.add(key)
        code_ids.add(d['sourceIdentifier'])
        numbered[d['sourceIdentifier']].append(d)
        hashes[d['retainedStatutoryBodySha256']].append(d)
        assert d['sourceSha256'] == SOURCE_XML_SHA and d['archiveSha256'] == '1fb786032b84c7d15b26cace4a22c5de97c26a925a32ef21c245d077a3c5abce'
        assert d['sourceData'] == 'https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc05@119-154.zip'
        assert d['sourceReleaseIdentifier'] == d['revisionIdentifier'] == 'Online@119-154'
        assert d['sourceXMLCreatedMetadata'] == '2026-09-09T11:00:03' and d['releasePointDate'] == '2026-12-02'
        assert d['effectiveDate'] is None and d['originalExecutionDate'] is None and not d['currentLegalForceCertified'] and not d['authoritativePromulgatedOriginal']
        assert d['sourceReuseReview']['retainedBodyOnlyApproved'] and d['sourceReuseReview']['policy'] == 'US-government-legislative-text-17USC105'
        assert d['sourceReuseReview']['sourceSha256'] == SOURCE_XML_SHA and d['sourceReuseReview']['sourceIdentifier'] == d['sourceIdentifier']
        assert d['sourceCredit'] and d['sourceContext'] and d['sourceContext'][0]['sourceIdentifier'] == '/us/usc/t5'
        assert d['structuredRendering']['renderer'] == 'uslm-section-text-v3-title5'
        assert d['retainedStatutoryBodyNonWhitespaceCharacters'] > 0
        tables = [o for o in d['omissions'] if o['reason'] == 'table']
        assert d['officialSourceExcerpt'] == bool(tables)
        if tables:
            assert 'PARTIAL REPRODUCTION' in d['versionLabel'] and d['sourceExcerptReason']
        assert d['localPath'] == 'world-laws/' + d['id'] + '.html' and d['canonicalUrl'] == BASE + d['localPath']
        body = load(root / 'content/bodies' / (d['id'] + '.json'))['html']
        page = (root / d['localPath']).read_text(encoding='utf-8')
        assert sha(body) == d['structuredRendering']['htmlSha256'] and page.count(body) == 1 and page.count('<article ') == 1
        assert context_html(d) in page
        for landing in landings:
            assert landing.count('href="' + d['canonicalUrl'] + '"') == 1
    assert len(identities) == 1129 and len(code_ids) == 1127 and len(all_ids) == 1273
    collisions = {k: v for k, v in numbered.items() if len(v) > 1}
    assert set(collisions) == {'/us/usc/t5/s3598', '/us/usc/t5/s5757'}
    for group in collisions.values():
        assert len(group) == 2 and all(d['sameNumberedSeparateEnactment'] for d in group)
        assert len({d['sourcePage'] for d in group}) == len({d['sourceCredit'] for d in group}) == 2
    repeated = {h: rows for h, rows in hashes.items() if len(rows) > 1}
    assert len(repeated) == 9 and sum(len(rows) for rows in repeated.values()) == 22
    for digest, group in repeated.items():
        for d in group:
            case = d['sameWordingDifferentContext']
            assert case and case['bodySha256'] == digest and case['distinctStatutoryContextsVerified']
            assert set(case['peerIDs']) == {r['id'] for r in group if r['id'] != d['id']}
    assert len(hashes) == 1116 and sum(d['officialSourceExcerpt'] for d in documents) == 9
    assert sum(o['reason'] == 'table' for d in documents for o in d['omissions']) == 12
    assert sum(d['retainedStatutoryBodyNonWhitespaceCharacters'] for d in documents) == 2524013
    return documents

def validate_private(root, task, documents):
    import source_projection_us_title5 as projection
    raw = (task / 'title05-source.xml').read_bytes()
    assert sha(raw) == SOURCE_XML_SHA
    review = load(task / 'source-review.json')
    assert review['passed'] and review['privateSourcesProjected'] == 1129 and review['negativeCasesRejected'] == 40
    assert sha((task / 'source-review.json').read_bytes()) == '4d295323295da91deeb61c0d2cc1d6613b7fe854b69bd4167e52864408e473f8'
    assert load(task / 'cross-existing-dedup-review.json')['passed']
    assert load(task / 'official-body-container-check.json')['all1129OwnStatutoryContainersMatched']
    source = ET.fromstring(raw)
    by_id = {n.attrib.get('id'): n for n in source.iter() if projection.local(n.tag) == 'section'}
    definitions = {d['sourceSnapshotIdentityKey']: d for d in load(task / 'intake.json')['documents'] if d['ownCodeSectionCandidate']}
    leaves = 0
    omissions = 0
    for d in documents:
        definition = definitions[d['sourceSnapshotIdentityKey']]
        node = by_id[definition['attributes']['id']]
        assert sha(ET.tostring(node, encoding='utf-8')) == d['sourceSectionXMLSha256']
        tree = projection.xml_tree(node)
        fragment = load(root / 'content/bodies' / (d['id'] + '.json'))['html']
        generated, text, rendering, excluded = projection.render(tree, d['sourcePage'])
        proof = projection.verify_projection(tree, fragment)
        assert fragment == generated and rendering == d['structuredRendering'] and excluded == d['omissions'] and proof == d['projection']
        assert sha(projection.normative_body(node)) == d['retainedStatutoryBodySha256']
        leaves += proof['retainedLeaves']
        omissions += proof['omittedSubtrees']
    assert leaves == 72578 and omissions == 2331
    first = documents[0]
    node = by_id[definitions[first['sourceSnapshotIdentityKey']]['attributes']['id']]
    tree = projection.xml_tree(node)
    fragment = load(root / 'content/bodies' / (first['id'] + '.json'))['html']
    changed, count = re.subn(r'(<span data-ul="\d+">)', r'\1UNREVIEWED', fragment, count=1)
    assert count == 1
    try:
        projection.verify_projection(tree, changed)
    except AssertionError:
        pass
    else:
        raise AssertionError('Corrupted Title5 text accepted')
    try:
        projection.render(tree, 'https://uscode.house.gov/unapproved-binding/')
    except AssertionError:
        pass
    else:
        raise AssertionError('Unapproved Title5 official route accepted')
    return {'privateSources': 1129, 'leaves': leaves, 'omissions': omissions, 'newNegativeCasesRejected': 2, 'sourceReviewNegativeCasesProvenByFrozenRenderer': 40}
