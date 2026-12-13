from pathlib import Path
import sys,re,json,xml.etree.ElementTree as ET,subprocess,tempfile,shutil
root=Path('docs')
verification='google2f95663d36080f95.html'
assert (root/verification).read_bytes()==(Path('assets')/verification).read_bytes()==b'google-site-verification: google2f95663d36080f95.html'
files=[f for f in root.glob('*.html') if f.name!=verification]
assert len(files)==len(ET.parse(root/'sitemap.xml').getroot())
data=json.loads(Path('data.json').read_text(encoding='utf8'))
assert len(ET.parse(root/'rss.xml').findall('.//item'))==len(data['posts'])
for f in files:
 s=f.read_text(encoding='utf8')
 for link in re.findall(r'(?:href|src)="(.*?)"',s):
  assert link.startswith(('https://','#')) or (root/link).is_file(),link
 assert 'https://t.me/AI1Singularity' in s
 assert not re.search('ghp_|github_pat_|TELEGRAM_BOT_TOKEN|published.json|archive_review|[0-9]{7,}:[a-zA-Z0-9_-]{30,}',s)
with tempfile.TemporaryDirectory() as tmp:
 shutil.copytree('assets',Path(tmp)/'assets')
 def fail():
  (Path(tmp)/'data.json').write_text(json.dumps(data))
  assert subprocess.run(['python',str(Path('build.py').resolve())],cwd=tmp,capture_output=True).returncode
 if data['events']:
  data['events'].append(data['events'][0]);fail();data['events'].pop()
  data['events'][0]['sources']=['javascript:alert(1)'];fail()
 # The landing pages must build even before the first observation.
 empty={'events':[],'scores':[],'posts':[]}
 (Path(tmp)/'data.json').write_text(json.dumps(empty))
 subprocess.run([sys.executable,str(Path('build.py').resolve())],cwd=tmp,check=True,capture_output=True)
 assert (Path(tmp)/'docs/progress.html').is_file()
for name in ['progress','autonomy','economics','efficiency','coding','mathematics','generations']:
 html=(root/(name+'.html')).read_text(encoding='utf8')
 raw=re.search(r'<script type="application/json" id="points">(.*?)</script>',html,re.S)
 assert raw and json.loads(raw[1])==json.load(open('data.json',encoding='utf8'))['scores']
for name in ['discoveries','road-to-agi']:
 assert (root/(name+'.html')).is_file()
print('OK',len(files))

# Exercise private draft exclusion and a temporary approved release.
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp)
 shutil.copytree('assets',t/'assets')
 shutil.copy('data.json',t)
 (t/'articles').mkdir()
 def example(status):
  a=dict(id='fixture',slug='sample',title='Test & title',category='Sample',description='Review',tags=['ai'],language='ru',status=status,published_at='2026-01-01',updated_at='2026-01-02',sources=[dict(title='Paper',url='https://example.org/')])
  (t/'articles/sample.md').write_text('---\n'+json.dumps(a)+'\n---\n## A\n\n## B\n\n## C\n\nfixture-only-needle')
  subprocess.run([sys.executable,str(Path('build.py').resolve())],cwd=t,check=True,capture_output=True)
  return t/'docs'
 d=example('published')
 s=(d/'article-sample.html').read_text()
 assert all(x in s for x in ['"@type": "Article"','og:title','rel="canonical"','dateModified','href="#part-3"'])
 for f in ['articles.xml','sitemap.xml','articles.html']:assert 'article-sample.html' in (d/f).read_text()
 assert len(ET.parse(d/'articles.xml').findall('.//item'))==1
 example('draft')
 assert not (d/'article-sample.html').exists()
 for f in ['articles.xml','sitemap.xml','articles.html','rss.xml']:assert 'article-sample' not in (d/f).read_text()
