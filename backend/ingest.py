"""Run offline to prepare a reviewed legal corpus from explicit official URLs or local text."""
import argparse,json,time
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).parent
p=argparse.ArgumentParser(); p.add_argument('--url',action='append',default=[]); p.add_argument('--local',help='JSON array of title, url, text objects'); a=p.parse_args()
records=json.loads(Path(a.local).read_text(encoding='utf-8')) if a.local else []
for url in a.url:
    u=urlparse(url)
    if u.scheme!='https' or u.hostname not in {'www.indiacode.nic.in','indiacode.nic.in','doj.gov.in','nalsa.gov.in'}: raise ValueError('Use an approved official HTTPS source.')
    robots=RobotFileParser(u.scheme+'://'+u.netloc+'/robots.txt'); robots.read()
    if not robots.can_fetch('NyayaAI',url): raise ValueError('Robots policy disallows this URL')
    r=requests.get(url,headers={'User-Agent':'NyayaAI'},timeout=30,allow_redirects=False); r.raise_for_status()
    if r.status_code!=200: raise ValueError('Source did not return HTTP 200')
    soup=BeautifulSoup(r.text,'html.parser')
    for tag in soup(['script','style','nav','footer','header']): tag.decompose()
    records.append({'title':soup.title.get_text(strip=True) if soup.title else url,'url':url,'text':soup.get_text(' ',strip=True)})
    time.sleep(2)
chunks=[]
for rec in records:
    words=rec['text'].split()
    for start in range(0,len(words),100):
        text=' '.join(words[start:start+130])
        if text: chunks.append({'title':rec['title'],'url':rec['url'],'text':text})
if not chunks: raise SystemExit('No text collected. Supply reviewed legal documents.')
(ROOT/'data').mkdir(exist_ok=True); (ROOT/'data/chunks.json').write_text(json.dumps(chunks,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'Saved {len(chunks)} chunks. Review for accuracy and restart API.')
