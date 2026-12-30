"""Ferramentas dos agentes: o que existe, o que a fábrica liberou e com que limite. O cadastro de cada ferramenta continua no lugar dela; aqui está a lista única e a liberação."""
import access,evo,ferramentas as fe,gov116
from catalog import require

AREA=fe.AREA
RISCO={fe.LEITURA:'Só lê',fe.LOCAL:'Grava dentro da fábrica',fe.FORA:'Age fora da fábrica'}


def _acha(x):
    t=fe.registro(x).get(x.text('ferramenta',80));require(t,404,'Esta ferramenta não existe mais');return t
def lista_de(v):return [i.strip() for i in str(v or '').replace('\n',',').split(',') if i.strip()]
def liberar(x):
    """Libera para a fábrica, com limite por argumento. Entregar a um agente é outro passo, no cadastro dele."""
    x.check('Autorizar ferramenta');t=_acha(x);require(not t.falta,409,t.falta);require(not t.trabalho and t.fonte in ('Pronta','Própria'),409,'Esta ferramenta é liberada no cadastro de origem dela')
    if t.fonte=='Própria':v=x.items('propria').get(t.nome);require(v and v['state']=='Revisada' and v['hash'][:12]==t.versao,409,'Teste a ferramenta e peça a revisão de outra pessoa antes de liberar')
    old=x.items('liberacao').get(t.chave) or {};lim={}
    for k,tipo in t.limites.items():
        # Campo que não veio mantém o limite que havia; vazio tira.
        if 'limite_'+k not in x.args:lim.update({k:old['limites'][k]} if k in (old.get('limites') or {}) else {});continue
        raw=x.args['limite_'+k]
        if raw in (None,'',[]):continue
        if tipo=='maximo':
            try:lim[k]=float(raw)
            except (TypeError,ValueError):require(False,422,f'O limite de {k} precisa ser um número')
        else:lim[k]=lista_de(raw);require(0<len(lim[k])<=50 and all(len(i)<=120 for i in lim[k]),422,f'Confira a lista de {k}')
    x.save('liberacao',dict(id=t.chave,nome=t.rotulo,state='Liberada',hash=t.versao,limites=lim,pessoa=bool(x.args.get('pessoa')),decidiu=x.actor),'liberar ferramenta');return dict(situacao='Liberada')
def suspender(x):
    x.check('Autorizar ferramenta');t=_acha(x);old=x.items('liberacao').get(t.chave) or dict(nome=t.rotulo,limites={},pessoa=False,hash=t.versao);x.save('liberacao',dict(old,id=t.chave,state='Suspensa',motivo=x.text('motivo',300,3),decidiu=x.actor),'suspender ferramenta');return dict(situacao='Suspensa')
def reativar(x):
    """Só para o que é liberado na origem: tira a suspensão feita aqui."""
    x.check('Autorizar ferramenta');t=_acha(x);r=x.items('liberacao').get(t.chave);require(r and r['state']=='Suspensa',409,'Esta ferramenta não está suspensa');x.save('liberacao',dict(r,state='Liberada',decidiu=x.actor),'retomar ferramenta');return dict(situacao='Liberada')
def testar(x):
    """Roda os testes do arquivo no contêiner isolado, fora da transação."""
    x.check('Editar');n=x.text('ferramenta',60);require(n in fe.proprias(),404,'Este arquivo não existe na pasta de ferramentas próprias')
    def go():
        h,out=fe.testa(n);good=all(r['ok'] for r in out)
        def grava(y):
            old=y.items('propria').get(n) or {}
            if old.get('hash')==h and old.get('state') in ('Em revisão','Revisada') and good:return
            y.save('propria',dict(id=n,hash=h,state='Testada' if good else 'Com falha',testes=out,testou=y.actor,author=y.actor),'testar ferramenta própria')
        evo.within(x.project,x.actor,AREA,grava);return dict(_mostrar=dict(situacao='Passou nos testes' if good else 'Um teste falhou',testes=[f"Teste {r['teste']}: {'passou' if r['ok'] else r['detalhe']}" for r in out]))
    x.after.append(go);return {}
def _propria(x):
    n=x.text('ferramenta',60);v=x.items('propria').get(n);require(v,409,'Teste a ferramenta antes');f=fe.proprias().get(n);require(f and f[3]==v['hash'],409,'O arquivo mudou depois do teste. Teste outra vez');return v,f
def enviar(x):
    x.check('Editar');v,_=_propria(x);require(v['state']=='Testada',409,'Só ferramenta que passou nos testes vai para revisão');x.save('propria',dict(v,state='Em revisão',author=x.actor),'pedir revisão da ferramenta');return dict(situacao='Em revisão')
def decidir(x):
    """Outra pessoa lê o código e decide. A decisão vale só para este conteúdo."""
    x.check('Editar');v,f=_propria(x);r=x.pick('resultado',['aprovar','recusar']);require(v['state']=='Em revisão',409,'Esta ferramenta não está em revisão');require(not (why:=access.sem_revisao(x.project,x.actor,v['author'],'pediu a revisão não aprova')),403,why)
    require(x.args.get('impressao')==v['hash'][:12],409,'O código mudou enquanto você lia. Atualize e leia de novo');x.save('propria',dict(v,state='Revisada' if r=='aprovar' else 'Recusada',revisou=x.actor,parecer=x.text('motivo',300,3)),r+' ferramenta própria');return dict(situacao='Revisada' if r=='aprovar' else 'Recusada')
def conferir(x):
    """Diz, camada por camada, o que aconteceria se este agente chamasse a ferramenta agora. Não executa nada."""
    m=fe.Mesa(x,x.text('agente',60));require(m.ficha,404,'Agente indisponível');t=_acha(x);args=x.args.get('argumentos') or {}
    if isinstance(args,str):
        import json
        try:args=json.loads(args or '{}')
        except ValueError:require(False,422,'Escreva os argumentos em JSON')
    try:_,p=fe.confere(m,t.nome,args);r=dict(resultado={'fazer':'Pode usar','pedir':'Pausa e pede uma pessoa','simular':'Só simula'}[p[0]],motivo='; '.join(p[1]['motivos']))
    except fe.Negada as e:r=dict(resultado='Não pode usar',parou_em=fe.CAMADAS.get(e.camada,''),motivo=str(e))
    return dict(ferramenta=t.rotulo,agente=m.ficha['label'],**r)


# ---------- Tela ----------
def limite_dito(t,r):return '; '.join(f"{k}: {'até '+format(v,'g') if isinstance(v,float) else ', '.join(v)}" for k,v in ((r or {}).get('limites') or {}).items())
def view(x):
    import roster
    F=evo.field;R=fe.registro(x);L=x.items('liberacao');V=x.items('propria');lib=x.can('Autorizar ferramenta');ed=x.can('Editar');P=roster.roster(x.c,x.org,x.project);usam=lambda t:sorted(r['label'] for r in P.values() if t.chave in r['tools'] and r['status']!='Inativo');cards=[];own=[]
    def linhas(t):return [t.descricao,RISCO[t.risco]+' · alcance: '+', '.join(t.escopos),f'Até {t.tempo} segundos e {t.tamanho} letras de resultado']
    def abre(t,r):return evo.form('liberar','Liberar' if not r or r['state']=='Suspensa' else 'Mudar liberação',*[F('limite_'+k,f"{fe.LIMITES[tipo]} · {t.entrada['properties'][k].get('description',k)}",value=', '.join((r or {}).get('limites',{}).get(k,[])) if tipo!='maximo' else (r or {}).get('limites',{}).get(k,''),optional=True,help='Separe por vírgula. Vazio não limita.' if tipo!='maximo' else 'Vazio não limita.') for k,tipo in t.limites.items()],F('pessoa','Sempre pedir uma pessoa antes de usar','checkbox',value=bool((r or {}).get('pessoa'))),extra=dict(ferramenta=t.nome))
    para=lambda t:evo.form('suspender','Suspender',F('motivo','Motivo'),extra=dict(ferramenta=t.nome),confirm=True)
    for t in R.values():
        if t.fonte!='Pronta' or t.trabalho or t.falta:continue
        r=L.get(t.chave);ok,_=fe.situacao(x,t,L);cards.append(evo.card(t.rotulo,*linhas(t),limite_dito(t,r) and 'Limites: '+limite_dito(t,r),r and r.get('pessoa') and 'Sempre pede uma pessoa','Entregue a: '+', '.join(usam(t)) if usam(t) else 'Ainda não foi entregue a nenhum agente',badge=r['state'] if r else 'Não liberada',key=t.nome,forms=[abre(t,r),*([para(t)] if ok else [])] if lib else []))
    for n,(t,tests,raw,h,why) in fe.proprias().items():
        v=V.get(n);fresh=bool(v and v['hash']==h);r=L.get(n);ok=bool(t) and fe.situacao(x,t,L)[0];state='Com erro' if why else 'Sem teste' if not v else 'Mudou depois da revisão' if not fresh else v['state'];forms=[]
        if ed and state=='Em revisão' and not access.sem_revisao(x.project,x.actor,v['author'],'pediu a revisão não aprova'):forms.append(evo.form('decidir','Decidir revisão',F('resultado','Decisão','text',['aprovar','recusar'],'aprovar'),F('motivo','O que você conferiu'),extra=dict(ferramenta=n,impressao=h[:12])))
        if lib and state=='Revisada':forms+=[abre(t,r),*([para(t)] if ok else [])]
        own.append(evo.card(t.rotulo if t else n,*(linhas(t) if t else [why]),f'Arquivo: apps/api/proprias/{n}.py · impressão {h[:12]}',f'{len(tests)} teste(s) no arquivo' if t else '',v and v.get('parecer') and fresh and 'Revisão de '+evo.access.people.label(x.project,v['revisou'])+': '+v['parecer'],ok and r and 'Liberada para a fábrica',badge=state,key=n,
            table=evo.table(['Teste','Resultado'],[[c['teste'],'Passou' if c['ok'] else c['detalhe']] for c in v['testes']]) if fresh and v.get('testes') else None,actions=([evo.action('testar','Testar',ferramenta=n)] if ed and t else [])+([evo.action('enviar','Pedir revisão',ferramenta=n)] if ed and state=='Testada' else []),forms=forms,**(dict(code=raw) if t else {})))
    esperam=[p for p in x.items('pedido',gov116.AREA).values() if p.get('ferramenta') and p['state']=='Aguardando aprovação'];outras=[]
    for t in R.values():
        if t.trabalho or t.falta and t.fonte=='Pronta' or t.fonte not in ('Pronta','Própria'):outras.append([t.rotulo,'Todo trabalho' if t.trabalho else t.fonte,RISCO[t.risco],('Suspensa aqui' if (L.get(t.chave) or {}).get('state')=='Suspensa' else t.falta or fe.situacao(x,t,L)[1])])
    deorigem=[dict(id=t.nome,name=t.rotulo+' · '+t.fonte) for t in R.values() if t.fonte in ('Biblioteca','Kit') and not t.falta];parada=[d for d in deorigem if (L.get(R[d['id']].chave) or {}).get('state')=='Suspensa']
    livres=[dict(id=t.nome,name=t.rotulo) for t in R.values() if t.fonte=='Pronta' and not t.trabalho and not t.falta or t.fonte=='Própria' and (V.get(t.nome) or {}).get('state')=='Revisada' and V[t.nome]['hash'][:12]==t.versao]
    vivos=[dict(id=k,name=r['label']) for k,r in P.items() if r['status']!='Inativo'];todas=[dict(id=t.nome,name=t.rotulo) for t in R.values()]
    return dict(title=AREA,intro='A mesma regra vale para toda ferramenta: a fábrica libera, o setor pode bloquear, o agente recebe, a tarefa permite e a política decide se faz, pede uma pessoa ou só simula. O que o modelo escreve não muda nada disso.',sections=[
        *([evo.section(f'Esperam uma pessoa · {len(esperam)}','O agente está parado até a decisão. A autorização vale só para estes argumentos.',cards=[evo.card('Usar '+p['ferramenta'],'Trabalho em '+p['demanda'],*[f'{k}: {v}' for k,v in p['args'].items()],'; '.join(p['why']),'Decida em Autonomia e emergência, Pedidos de ação.',badge='Aguardando aprovação',key=p['id']) for p in esperam])] if esperam else []),
        evo.section('Prontas','Funcionam sem saída de rede. Depois de liberar, entregue ao agente no cadastro dele, passo O que usa.',cards=cards,forms=[evo.form('liberar','Liberar ferramenta',F('ferramenta','Ferramenta','text',livres,help='O limite por pasta fica no cartão da ferramenta.'),F('pessoa','Sempre pedir uma pessoa antes de usar','checkbox',value=False))] if lib and livres else []),
        evo.section('Próprias','Cada uma é um arquivo na pasta do projeto, com testes. O código roda isolado, sem rede e sem banco. Só vale depois de outra pessoa ler e aprovar.',cards=own),
        evo.section('De outras telas','Continuam cadastradas na tela de origem e seguem a mesma regra.',open=False,table=evo.table(['Ferramenta','De onde vem','O que faz','Situação'],outras),forms=([evo.form('suspender','Suspender ferramenta de outra tela',F('ferramenta','Ferramenta','text',deorigem),F('motivo','Motivo'),confirm=True)] if lib and deorigem else [])+([evo.form('reativar','Retomar ferramenta suspensa',F('ferramenta','Ferramenta','text',parada))] if lib and parada else [])),
        *([evo.section('Conferir permissão','Mostra o que aconteceria agora, sem executar.',open=False,forms=[evo.form('conferir','Conferir',F('agente','Agente','text',vivos),F('ferramenta','Ferramenta','text',todas),F('argumentos','Argumentos em JSON','textarea',value='{}',optional=True))])] if vivos else [])])


OPS=dict(liberar=liberar,suspender=suspender,reativar=reativar,testar=testar,enviar=enviar,decidir=decidir,conferir=conferir)
READS=('conferir',)
