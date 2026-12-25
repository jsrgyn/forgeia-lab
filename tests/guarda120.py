"""Guarda permanente: nome de pessoa ou de fábrica de exemplo só pode existir em `apps/api/sementes`.
Lê os nomes das próprias sementes, então um nome novo de exemplo já entra na busca. Uso: python3 -B tests/guarda120.py"""
import re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];APPS=ROOT/'apps'
sys.path.insert(0,str(APPS/'api'))
from sementes import base
NAMES=sorted({n for f,p,_ in base.MEMBERS for n in (f,p)})
RX=re.compile(r'(?<![\wÀ-ÿ])('+'|'.join(NAMES)+r')(?![\wÀ-ÿ])')
# Conteúdo que não é pessoa nem fábrica do sistema: marcas inventadas dos exercícios e nomes de personas de IA.
BRANDS=re.compile(r'Horta Aurora|Clínica Aurora|horta-aurora|Bruno DBA')
PERSONAS={'kits57.py':{'Lia','Rui','Bia'},'design69.py':{'Lia'},'marketing70.py':{'Rui'},'social71.py':{'Bia'},'ops75.py':{'Ivo'},
    'DesignKit.jsx':{'Lia'},'MarketingKit.jsx':{'Rui'},'SocialKit.jsx':{'Bia'},'OpsKit.jsx':{'Ivo'},
    # Marcas, cidades e depoimentos inventados do conteúdo dos kits.
    'temas.json':{'Aurora'},'pseo_regioes.csv':{'Aurora','Boreal'},'praticas_proibidas.json':{'Ana'},'guia_marca.json':{'Ana'}}
# Uma persona de IA nunca decide: comparação com quem age ou responsável humano reprova mesmo nos arquivos acima.
DECIDES=re.compile(r"(?:actor|person|human|owner)\b['\"\])]*\s*(?:==|!=|=|in|not in|:)\s*[\[(]?\s*['\"](?:"+'|'.join(NAMES)+")['\"]")


def problems(files):
    out=[]
    for p,text in files:
        for n,line in enumerate(text.splitlines(),1):
            found=set(RX.findall(BRANDS.sub('',line)))-PERSONAS.get(p.name,set())
            if found or DECIDES.search(line):out.append(f"{p}:{n}: {', '.join(sorted(found)) or 'nome em decisão'}")
            if re.search(r'\bROLES\s*=',line) and p.name!='designer.py':out.append(f'{p}:{n}: tabela fixa de funções')
    return out


def files():
    for p in sorted(APPS.rglob('*')):
        parts=set(p.parts)
        if p.suffix in ('.py','.js','.jsx','.mjs','.txt','.json','.csv','.html') and not parts&{'sementes','node_modules','dist','__pycache__'} and p.name!='package-lock.json':
            yield p.relative_to(ROOT),p.read_text(errors='ignore')


if __name__=='__main__':
    bad=problems(files())
    # Controle negativo: a guarda precisa pegar uma regra escrita de volta no código.
    probe=[(Path('x.py'),"require(actor=='Lia')"),(Path('design69.py'),"human='Lia'"),(Path('y.py'),"ROLES={'a':1}"),(Path('z.jsx'),'<option>Boreal</option>')]
    assert len({p.split(':')[0] for p in problems(probe)})==4,'a guarda não detecta'
    if bad:sys.exit('Nome de exemplo fora de apps/api/sementes:\n'+'\n'.join(bad))
    print('guarda120 OK ·',len(NAMES),'nomes procurados em',len(list(files())),'arquivos')
