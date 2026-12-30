"""Conferência de um valor contra um esquema JSON simples. Serve à entrada e à saída das ferramentas e à entrega das tarefas.
Só as palavras listadas aqui valem: esquema com outra é recusado, para ninguém achar que uma regra é conferida quando não é."""
import re

TIPOS={'object':dict,'array':list,'string':str,'integer':int,'number':(int,float),'boolean':bool,'null':type(None)}
NOME={'object':'um grupo de campos','array':'uma lista','string':'um texto','integer':'um número inteiro','number':'um número','boolean':'sim ou não','null':'vazio'}
ACEITAS={'type','properties','required','additionalProperties','items','enum','minimum','maximum','minLength','maxLength','minItems','maxItems','description','title','default'}


def problema(s,path='esquema',nivel=0):
    """Por que este esquema não serve, ou vazio."""
    if not isinstance(s,dict):return f'{path}: escreva um grupo de campos'
    if nivel>8:return f'{path}: há níveis demais'
    if x:=set(s)-ACEITAS:return f'{path}: a palavra {sorted(x)[0]} não é aceita'
    t=s.get('type')
    if t is not None and (not isinstance(t,str) or t not in TIPOS):return f'{path}: tipo desconhecido'
    p=s.get('properties',{})
    if not isinstance(p,dict) or len(p)>60:return f'{path}: campos inválidos'
    r=s.get('required',[])
    if not isinstance(r,list) or any(not isinstance(k,str) for k in r):return f'{path}: a lista de obrigatórios é inválida'
    if not isinstance(s.get('additionalProperties',True),bool):return f'{path}: additionalProperties precisa ser sim ou não'
    if not isinstance(s.get('enum',[]),list):return f'{path}: enum precisa ser uma lista'
    if any(type(s[k]) not in (int,float) for k in ('minimum','maximum','minLength','maxLength','minItems','maxItems') if k in s):return f'{path}: um limite não é número'
    for k,v in p.items():
        if e:=problema(v,f'{path}.{k}',nivel+1):return e
    return problema(s['items'],path+'[]',nivel+1) if 'items' in s else ''
def tipo_ok(v,t):
    if t in ('integer','number') and isinstance(v,bool):return False
    return isinstance(v,TIPOS[t]) or t=='integer' and isinstance(v,float) and v.is_integer()
def erros(s,v,path='',top=12):
    """Lista de frases sobre o que não confere. Vazia quando confere."""
    out=[];onde=path or 'a resposta';t=s.get('type')
    if t and not tipo_ok(v,t):return [f'{onde}: esperado {NOME[t]}']
    if 'enum' in s and v not in s['enum']:out.append(f"{onde}: use um destes valores: {', '.join(map(str,s['enum'][:12]))}")
    if isinstance(v,dict):
        P=s.get('properties',{})
        out+=[f"{path+'.' if path else ''}{k}: falta preencher" for k in s.get('required',[]) if k not in v]
        if s.get('additionalProperties') is False:out+=[f"{path+'.' if path else ''}{str(k)[:60]}: este campo não existe" for k in v if k not in P]
        for k,x in P.items():
            if k in v and len(out)<top:out+=erros(x,v[k],f'{path}.{k}' if path else k,top)
    elif isinstance(v,list):
        if len(v)<s.get('minItems',0):out.append(f"{onde}: são {len(v)} itens, e o mínimo é {s['minItems']}")
        if len(v)>s.get('maxItems',len(v)):out.append(f"{onde}: são {len(v)} itens, e o máximo é {s['maxItems']}")
        for i,x in enumerate(v if 'items' in s else []):
            if len(out)>=top:break
            out+=erros(s['items'],x,f'{path}[{i+1}]',top)
    elif isinstance(v,str):
        if len(v)<s.get('minLength',0):out.append(f"{onde}: escreva pelo menos {s['minLength']} letras")
        if len(v)>s.get('maxLength',len(v)):out.append(f"{onde}: passou de {s['maxLength']} letras")
    elif isinstance(v,(int,float)) and not isinstance(v,bool):
        if v<s.get('minimum',v):out.append(f"{onde}: o mínimo é {s['minimum']}")
        if v>s.get('maximum',v):out.append(f"{onde}: o máximo é {s['maximum']}")
    return out[:top]
