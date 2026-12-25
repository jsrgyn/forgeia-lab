"""Confere links relativos e âncoras dos Markdown versionados e novos. Uso: python3 tests/links.py"""
import pathlib,re,subprocess,sys,unicodedata
root=pathlib.Path(__file__).resolve().parents[1]
files=[root/f for f in subprocess.check_output(['git','ls-files','-co','--exclude-standard','*.md'],cwd=root,text=True).splitlines()]
def anchors(p):
    out,seen=set(),{}
    for t in re.findall(r'^#{1,6} +(.+?)\s*$',re.sub(r'```.*?```','',p.read_text(),flags=re.S),re.M):
        t=re.sub(r'\[([^\]]*)\]\([^)]*\)',r'\1',t).replace('`','').replace('*','')
        a=''.join(ch for ch in t.lower() if ch.isalnum() or ch in ' -_').strip().replace(' ','-')
        n=seen.get(a,0);seen[a]=n+1;out.add(a+(f'-{n}' if n else ''))
    return out
bad=[];total=0
for p in files:
    for link in re.findall(r'\]\(([^)\s]+)\)',re.sub(r'```.*?```|`[^`\n]*`','',p.read_text(),flags=re.S)):
        if re.match(r'[a-z]+:',link):continue
        total+=1;path,_,frag=link.partition('#');target=(p.parent/path).resolve() if path else p
        if not target.exists():bad.append(f'{p.relative_to(root)}: {link}')
        elif frag and target.suffix=='.md' and unicodedata.normalize('NFC',frag) not in anchors(target):bad.append(f'{p.relative_to(root)}: âncora {link}')
print(len(files),'arquivos,',total,'links,',len(bad),'quebrados');print('\n'.join(bad));sys.exit(bool(bad))
