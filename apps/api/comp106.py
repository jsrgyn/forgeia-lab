"""Etapa 106 · comparação com os mesmos casos e roteamento para o menor modelo aprovado que atende a tarefa.
Permissão e classe de dados eliminam antes de custo e qualidade. Dado que não pode sair nunca vai para fornecedor externo."""
import time
import evo,obs103,aval105,sec97,motor103 as motor
from catalog import digest,require
import ambiente

AREA='Comparação e roteamento';TASKS=['simples','complexa'];CLASSES=obs103.CLASSES
# Fornecedores citados no roteiro. Sem credencial autorizada neste ciclo, ficam só no catálogo.
CATALOG=[('GPT','OpenAI'),('Claude','Anthropic'),('Gemini','Google'),('DeepSeek','DeepSeek'),('Qwen local','Alibaba, execução local')]


def profile(x):
    """Habilitar um modelo exige pessoa diferente de quem pediu."""
    x.role('Engenharia','Operações','Produto');m=x.pick('model',list(motor.MODELS));return dict(id=x.save('perfil',dict(id=m,model=m,state='Aguardando aprovação',max_class=x.pick('max_class',CLASSES,'Pública' if motor.MODELS[m]['external'] else 'Interna'),tasks=x.many('tasks',TASKS) or TASKS,requester=x.actor),'pedir habilitação')['id'])
def profile_decide(x):p=x.get('perfil',x.text('id',40));x.role('Operações','Produto');require(p['requester']!=x.actor,403,'Quem pede não aprova');r=x.pick('result',['habilitar','desabilitar']);require(not(motor.MODELS[p['model']]['external'] and p['max_class'] in ('Pessoal','Sensível')),409,'Fornecedor externo não recebe dado pessoal ou sensível neste ciclo');x.save('perfil',dict(p,state='Habilitado' if r=='habilitar' else 'Desabilitado',decided=x.actor),'decidir habilitação')
def outage(x):x.role('Operações');ambiente.only_trial();m=x.pick('model',list(motor.MODELS));x.save('disponibilidade',dict(id=m,down=x.args.get('down') is True),'simular disponibilidade')
def down(x,m):return x.items('disponibilidade',AREA).get(m,{}).get('down',False)
def cost_of(u):return dict(u['custos']) if not u['sem_tarifa'] else None
def money(c,n=1):return 'desconhecido: sem tarifa' if c is None else ', '.join(f'{k} {v/n:.6f}' for k,v in c.items()) or 'sem chamada'


def compare(x):
    """Mesmos casos, prompt, recuperação, repetições e teto. Cada modelo e tarefa gera histórico próprio."""
    x.role('Engenharia','QA','Produto');s=x.get('suite',x.text('suite',20),aval105.AREA);require(s['state']=='Aprovada',409,'Suíte sem revisão independente');ms=x.many('models',list(motor.MODELS)) or list(motor.MODELS);reps=x.num('reps',1,3,1);cap=x.num('max_calls',10,2000,400);require(len(ms)*len(s['cases'])*reps<=cap,409,'A comparação passa do limite de chamadas');base=motor.config();out=[]
    for m in ms:
        cfg=motor.config(base['prompt'],m)
        for t in TASKS:
            r=aval105.execute(x,cfg,s,reps,t,'fora do ar' if down(x,m) else '');ok=[c['ok'] for c in r['rows']];n=len(ok);crit=[c['case'] for c in r['rows'] if not c['ok'] and c['severity']=='crítica' and c['bad']!=['indisponível']]
            d=x.save('historico',dict(model=m,task=t,config=motor.config_hash(cfg),suite=s['id'],revision=s['revision'],evaluator=aval105.EVALUATOR,n=n,ok=sum(ok),quality=round(sum(ok)/n,4) if n and r['errors']<n else None,critical=crit,errors=r['errors'],p95=r['p95'],cost=cost_of(r['usage']),tokens=r['usage']['entrada']+r['usage']['saida'],real=motor.MODELS[m]['real'],valid_until=time.time()+30*86400),'registrar comparação');out.append(dict(modelo=m,tarefa=t,qualidade=f"{d['ok']}/{n}" if d['quality'] is not None else 'indisponível',erros=d['errors'],p95_ms=d['p95'],tokens=d['tokens'],custo=money(d['cost']),medicao='executada' if d['real'] else 'simulada'))
    return dict(resultado=out,conclusao='Sem vencedor comercial: não houve medição de fornecedor real')


# ---------- Roteamento ----------
def history(x,m,task):
    """Vale só a medição mais recente, e se a configuração, a suíte e o avaliador ainda são os mesmos. Uma medição antiga não substitui a nova."""
    H=[h for h in x.items('historico',AREA).values() if h['model']==m and h['task']==task]
    if not H:return None
    h=H[-1];s=x.items('suite',aval105.AREA).get(h['suite']);return h if h['config']==motor.config_hash(motor.config(model=m)) and h['evaluator']==aval105.EVALUATOR and h['valid_until']>time.time() and s and s['revision']==h['revision'] and s['state']=='Aprovada' else None
def kind(q):
    """Pergunta com mais de um pedido ou que compara fontes é complexa."""
    import re
    return 'complexa' if len(q)>240 or re.search(r'(?i)\b(compare|diferen|diverg|versus)\b|\?.+\?|\b(qual|quem|quando|como|onde|o que)\b.+\be\b.+\b(qual|quem|quando|como|onde|exig\w+|aceite|atualizar|consome)\b',q) else 'simples'
def route(x,task,klass,quality=.9,latency=None,budget=None,need=0,caps=('texto',),skip=()):
    """Devolve a fila de candidatos em ordem e o motivo de cada exclusão. Eliminatórias primeiro."""
    P=x.items('perfil',AREA);ok=[];out={}
    for m,d in motor.MODELS.items():
        p=P.get(m);h=history(x,m,task);why=''
        if not p or p['state']!='Habilitado':why='Perfil não habilitado'
        elif task not in p['tasks']:why='Tarefa não autorizada para este perfil'
        elif d['external'] and klass!='Pública':why='O contexto não pode sair para fornecedor externo'
        elif CLASSES.index(klass)>CLASSES.index(p['max_class']):why=f'Classe {klass} acima do permitido'
        elif not set(caps)<=set(d['caps']):why='Falta capacidade: '+', '.join(sorted(set(caps)-set(d['caps'])))
        elif need>d['context']:why=f"Contexto de {need} tokens não cabe em {d['context']}"
        elif d['external'] and (w:=sec97.standing(x.of(sec97.AREA),d['provider'],'modelo',klass,False)):why='Fornecedor: '+w
        elif down(x,m):why='Indisponível agora'
        elif not h or h['quality'] is None:why='Sem histórico válido nesta tarefa'
        elif h['critical']:why='Falhou em caso crítico: '+', '.join(h['critical'][:3])
        elif h['quality']<quality:why=f"Qualidade {h['quality']:.2f}, mínimo {quality:.2f}"
        elif latency and h['p95']>latency:why=f"p95 de {h['p95']} ms, limite {latency} ms"
        elif budget is not None:
            # Preço desconhecido não cabe em teto de custo.
            t=obs103.price(x,d['provider'],m,time.time());est=t and (need*t['input']+200*t['output'])/1e6
            if est is None:why='Custo desconhecido com teto definido'
            elif t['currency']!='BRL':why='Tarifa em outra moeda, sem conversão'
            elif est>budget:why=f'Estimativa de BRL {est:.6f} acima do teto'
        if m in skip:why='Já tentado nesta pergunta'
        if why:out[m]=why
        else:ok.append((d['size'],h['cost'] is None,sum((h['cost'] or {}).values())/max(1,h['n']),h['p95'],m))
    return [k[-1] for k in sorted(ok)],out
def args(x):return dict(klass=x.pick('class',CLASSES,'Interna'),quality=x.num('quality',0,1,.9,float),latency=x.args.get('latency') and x.num('latency',1,60000),budget=x.num('budget',0,1000,None,float) if x.args.get('budget') is not None else None)
def choose(x):
    q=str(x.args.get('question') or '')[:500];t=x.pick('task',TASKS,kind(q));a=args(x);L,why=route(x,t,need=x.num('context',0,100000,motor.tokens(q)+motor.tokens(motor.config()['prompt'])),caps=x.many('caps') or ('texto',),**a);return dict(tarefa=t,escolhido=L[0] if L else 'nenhum',proximos=L[1:] or 'nenhum',motivo='Menor modelo habilitado com qualidade aprovada nesta tarefa' if L else 'Nenhum modelo atende às condições',excluidos=why)
def answer(x,q,docs=None,klass='Interna',quality=.9,latency=None,budget=None,feature='ensaio',refs=None,task=None,classes=None,parent=''):
    """Responde com o menor modelo. Escala uma vez, dentro da verba restante, quando a validação reprova a resposta."""
    if len(motor.STEM(q))<2:return dict(situacao='Preciso de mais detalhes',resposta='Diga o sistema, a versão ou o documento a que se refere.',caminho=[],requisicoes=[],_a=None,_r=None)
    t=task or kind(q);tried=[];path=[];left=budget;last=None;need=motor.tokens(q)+motor.tokens(motor.config()['prompt'])
    for _ in range(2):
        L,why=route(x,t,klass,quality,latency,left,need,('texto','comparação') if t=='complexa' else ('texto',),tried)
        if not L:break
        m=L[0];r,a,tr=obs103.ask(x,q,motor.config(model=m),feature,refs,docs=docs,classes=classes,parent=parent);tried.append(m);last=(r,a);spent=r['usage']['custos'].get('BRL',0)
        if left is not None:left=max(0,left-spent)
        bad=a['problems'] if a else ['modelo indisponível'];path.append(dict(modelo=m,motivo='menor modelo aprovado' if len(path)==0 else 'escalado: '+', '.join(path[-1]['problemas']),problemas=bad,custo=money(cost_of(r['usage']))))
        if a and not bad:return dict(situacao='abstenção' if a['abstained'] else 'ok',resposta=a['text'],tarefa=t,caminho=path,requisicoes=[p for p in [r['id']]],_a=a,_r=r)
    if not path:return dict(situacao='Sem modelo autorizado',resposta='Nenhum modelo pode atender com estas condições.',tarefa=t,caminho=[],excluidos=why,requisicoes=[],_a=None,_r=None)
    return dict(situacao='Revisão humana',resposta='A resposta não passou na validação e foi retida.',tarefa=t,caminho=path,requisicoes=[last[0]['id']],_a=None,_r=last[0])
def ask(x):x.check('Usar conexão');r=answer(x,evo.mask(x.text('question',500,2)),**args(x));return {k:v for k,v in r.items() if not k.startswith('_')}


def view(x):
    F=evo.field;P=x.items('perfil');S=[dict(id=s['id'],name=s['name']) for s in x.items('suite',aval105.AREA).values() if s['state']=='Aprovada'];team=x.job in ('Engenharia','Operações','Produto');rows=[]
    for m,d in motor.MODELS.items():
        for t in TASKS:h=history(x,m,t);rows.append([m,t,f"{h['ok']}/{h['n']}" if h and h['quality'] is not None else 'sem medição',h and h['p95'],money(h['cost'],h['n']) if h else 'sem medição',('executada' if h['real'] else 'simulada') if h else ''])
    return dict(title=AREA,intro='Usa o menor modelo que passou na avaliação da tarefa. Conteúdo interno não sai para fornecedor externo.',sections=[
        evo.section('Escolher e responder',forms=[evo.form('ask','Perguntar com roteamento',F('question','Pergunta','textarea'),F('class','Classe dos dados','text',CLASSES,'Interna'),F('quality','Qualidade mínima','number',value=.9),F('latency','p95 máximo (ms)','number',optional=True),F('budget','Teto em BRL','number',optional=True)),evo.form('choose','Ver escolha sem executar',F('question','Pergunta','textarea'),F('class','Classe dos dados','text',CLASSES,'Interna'),F('quality','Qualidade mínima','number',value=.9),F('latency','p95 máximo (ms)','number',optional=True),F('budget','Teto em BRL','number',optional=True))]),
        evo.section('Resultados por tarefa','Não há vencedor comercial: provedores simulados não representam fornecedores reais.',table=evo.table(['Modelo','Tarefa','Casos certos','p95 (ms)','Custo por caso','Medição'],rows),forms=[evo.form('compare','Comparar modelos',F('suite','Suíte','text',S),F('models','Modelos','multi',list(motor.MODELS)),F('reps','Repetições','number',value=1))] if x.job in ('Engenharia','QA','Produto') else []),
        evo.section('Perfis',cards=[evo.card(m,f"{d['provider']} · contexto de {d['context']} tokens · {', '.join(d['caps'])}",'Fornecedor externo simulado' if d['external'] else 'Execução local',P.get(m) and f"Até classe {P[m]['max_class']} · {', '.join(P[m]['tasks'])}",down(x,m) and 'Indisponível agora',badge=P[m]['state'] if m in P else 'Não habilitado',key=m,forms=([evo.form('profile','Pedir habilitação',F('max_class','Classe máxima','text',CLASSES,'Pública' if d['external'] else 'Interna'),F('tasks','Tarefas','multi',TASKS,TASKS),extra=dict(model=m))] if team else [])+([evo.form('profile_decide','Decidir',F('result','Decisão','text',['habilitar','desabilitar']),extra=dict(id=m))] if m in P and P[m]['requester']!=x.actor and x.job in ('Operações','Produto') else [])) for m,d in motor.MODELS.items()]),
        evo.section('Fornecedores sem habilitação',open=False,table=evo.table(['Família','Fornecedor','Situação','Condição para usar'],[[a,b,'sem credencial e sem medição','fornecedor aprovado, credencial no cofre, tarifa e avaliação na suíte'] for a,b in CATALOG]))])


OPS={k:globals()[k] for k in ('profile','profile_decide','outage','compare','choose','ask')}
READS=('choose',)
