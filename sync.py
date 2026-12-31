import json, pathlib, re, urllib.request
# Download only the public price and parameter snapshot (not files or private data).
src='https://it-cost-evidence-library.fairtern2048.chatgpt.site/api/records'
req=urllib.request.Request(src,headers={'User-Agent':'Mozilla/5.0 (compatible; DreamConsultingPriceDailySync/1.0)'})
with urllib.request.urlopen(req, timeout=45) as response:
    if response.status != 200: raise RuntimeError('Public price feed not available')
    snapshot=json.load(response)
if not isinstance(snapshot.get('records'),list) or len(snapshot['records']) < 3364:
    raise RuntimeError('Incomplete source snapshot; preserve previous deployment')
allowed='id name category brand model spec price unit qty total months basis normalized kind date region project source attachment locator supplier verified checked issue note level projectNature costNature natureReason classificationMethod'.split()
records=[]
for r in snapshot['records']:
    item={k:r[k] for k in allowed if k in r}
    item['parameterEvidence']=[{k:a[k] for k in ('parameterSpec','parameterSource','parameterLocator','parameterStatus') if k in a} for a in r.get('parameterEvidence',[])]
    records.append(item)
if len({r.get('id') for r in records}) != len(records): raise RuntimeError('Non-unique IDs')
logs=[{k:x[k] for k in ('checked_at','summary','inserted','duplicates') if k in x} for x in snapshot.get('logs',[])]
data=json.dumps({'records':records,'logs':logs},ensure_ascii=False,separators=(',',':')).replace('&','\\u0026').replace('<','\\u003c').replace('>','\\u003e').replace('\u2028','\\u2028').replace('\u2029','\\u2029')
html=pathlib.Path('index.html').read_text()
pattern=r'<script type="application/json" id="snapshot-data">[\s\S]*?</script>'
html,count=re.subn(pattern,lambda m:'<script type="application/json" id="snapshot-data">'+data+'</script>',html,count=1)
if count != 1: raise RuntimeError('Snapshot placeholder not found')
pathlib.Path('public').mkdir(exist_ok=True)
pathlib.Path('public/index.html').write_text(html,encoding='utf-8')
print(f'Published read-only snapshot: {len(records)} price and policy records; {len(logs)} update logs.')
