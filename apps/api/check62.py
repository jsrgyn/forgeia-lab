"""Corretor determinístico do laboratório. Somente biblioteca padrão e regras explícitas."""
import re

RULES={
 'pt-BR':[
 ('Ortografia',r'\b(?:excessão|exceçâo)\b','exceção','Grafia de exceção'),
 ('Ortografia',r'\bconcerteza\b','com certeza','Locução escrita separadamente'),
 ('Acentuação',r'\bvoce\b','você','Oxítona terminada em e'),
 ('Acentuação',r'\btambem\b','também','Oxítona terminada em em'),
 ('Crase',r'\ba (?=(?:equipe|diretoria)\b)','à ','Verifique a preposição de destino e o artigo feminino'),
 ('Pontuação',r',(?=[A-Za-zÀ-ÿ])',', ','Espaço depois de vírgula'),
 ('Concordância nominal',r'\bas proposta\b','as propostas','Plural após artigo plural'),
 ('Concordância verbal',r'\bos clientes precisa\b','os clientes precisam','Verbo no plural'),
 ('Regência',r'\bassisti o filme\b','assisti ao filme','Assistir no sentido de ver rege a'),
 ('Coesão',r'\b(mas|porém|então|e) +\1\b',r'\1','Conectivo repetido'),
 ('Clareza',r'\bno que diz respeito a\b','sobre','Expressão direta'),
 ('Legibilidade',r'\bcom a finalidade de\b','para','Encurtar locução sem mudar o sentido')],
 'en': [('Ortografia',r'\bteh\b','the','Transposição de letras')],
 'es': [('Acentuação',r'\btambien\b','también','Acento gráfico')]
}


def check(text,guide):
    rules=list(RULES[guide['language']])
    for original,replacement in guide['glossary'].items():
        rules.append(('Glossário',r'(?<!\w)'+re.escape(original)+r'(?!\w)',replacement,'Termo preferido pela organização'))
    for term in guide['forbidden']:
        rules.append(('Termos proibidos',r'(?<!\w)'+re.escape(term)+r'(?!\w)','[revisar]','Termo vetado no guia'))
    result=[]
    for category,pattern,repl,why in rules:
        for m in re.finditer(pattern,text,re.I):
            if category=='Crase' and not re.search(r'\b(?:enviei|entreguei|encaminhei|dirigi-me) $',text[:m.start()],re.I):
                continue
            new=m.expand(repl) if category=='Coesão' else repl
            if m.group()[0].isupper() and category!='Glossário':
                new=new[:1].upper()+new[1:]
            if new!=m.group() and not any(x['start']<m.end() and x['end']>m.start() for x in result):
                result.append(dict(category=category,start=m.start(),end=m.end(),before=m.group(),after=new,why=why))
    return sorted(result,key=lambda x:x['start'])
