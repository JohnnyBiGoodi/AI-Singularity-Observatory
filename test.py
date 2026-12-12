from pathlib import Path
import re,json,xml.etree.ElementTree as ET,subprocess,tempfile,shutil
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
  assert link.startswith('https://') or (root/link).is_file(),link
 assert 'https://t.me/AI1Singularity' in s
 assert not re.search('ghp_|github_pat_|TELEGRAM_BOT_TOKEN|published.json|archive_review|[0-9]{7,}:[a-zA-Z0-9_-]{30,}',s)
with tempfile.TemporaryDirectory() as tmp:
 shutil.copytree('assets',Path(tmp)/'assets')
 def fail():
  (Path(tmp)/'data.json').write_text(json.dumps(data))
  assert subprocess.run(['python',str(Path('build.py').resolve())],cwd=tmp,capture_output=True).returncode
 data['events'].append(data['events'][0]);fail();data['events'].pop()
 data['events'][0]['sources']=['javascript:alert(1)'];fail()
print('OK',len(files))
