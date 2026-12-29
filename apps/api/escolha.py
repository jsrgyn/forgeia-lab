"""Quem responde: o único lugar que decide qual modelo atende um trabalho de agente.
Permissão, classe do dado e capacidade eliminam antes de custo. Situação passageira não elimina: o trabalho espera por quem foi escolhido e nunca passa sozinho para outro."""
ORDEM=['Sessão','Atividade','Evento','Etapa','Agente','Processo','Setor','Fábrica','Padrão']
MODOS=['Fixo','Preferência ordenada','Automático limitado']
import connections,escopos,model_profiles,pessoal,sec97

# Trabalho de julgamento pede o modelo mais forte entre os liberados; o resto, o mais barato.
PASSAGEIRA=('Fora do ar','Limite atingido','Sem saldo')
JULGAMENTO=('Raciocínio complexo','Revisão','QA')


def recusa(x,m,r,klass='Interna',agente='',precisa=(),provedores=None):
    """Motivo de este modelo não poder atender, ou vazio."""
    if not r:return 'Conexão indisponível'
    if why:=connections.blocked(x,r,agente):return why
    if not connections.local(r) and not r['provider']==connections.SIMULADOR:
        if klass=='Sensível':return 'Dado classificado como Sensível só usa modelo deste Mac'
        if why:=sec97.standing(x.of(sec97.AREA),connections.vendor(r),'modelo',klass):return why
    if provedores is not None and r['provider'] not in provedores and not (connections.local(r) and 'Modelo local' in provedores):return 'Provedor não permitido neste lugar'
    C=m.get('capacidades') or {}
    for k in precisa:
        if C.get(k,{}).get('tem',{'ferramentas':m['tools'],'imagem':m.get('imagem')}.get(k,True)) is False:return 'O modelo não tem: '+k
    if not connections.free(r) and r['provider']!=connections.SIMULADOR and m.get('price') is None:return 'Custo desconhecido: informe o preço do modelo'
    return ''
def pela_ponte(x,klass,fixo='',tela=False):
    """A ponte pessoal só entra quando a própria pessoa pediu na tela e ligou a ponte para os trabalhos dela. O que começou nela não passa sozinho para outro modelo."""
    preso=fixo==pessoal.ID
    if not preso and (fixo or not tela or klass not in ('Pública','Interna')):return None
    aberta=pessoal.estado(x.project,x.actor)['trabalhos']
    if not aberta and not preso:return None
    return dict(modelo=pessoal.MODELO if aberta else None,conexao=pessoal.CONEXAO if aberta else None,motivo='Sua ponte pessoal está ligada para os seus trabalhos' if aberta else pessoal.FECHADA,excluidos={},existe=True)
def politica(x,M):
    """Política em vigor da fábrica que fala de modelo real: a última criada. As que só citam o Simulador não mudam os agentes."""
    import routing
    L={}
    for r in x.c.execute('SELECT info FROM admin_log WHERE area=%s AND info ? %s ORDER BY seq',(routing.AREA,'item')):L[r['info']['item']['id']]=r['info']['item']
    return next((p for p in reversed(list(L.values())) if any(k in M for k in p['choices'])),None)
def forca(m):
    """Sem nota de qualidade própria, a força é estimada pelo que a tela mostra: preço de saída e, depois, tamanho do contexto."""
    return (m.get('price_out') or 0,m.get('price') or 0,m.get('context') or 0)
def eleger(x,trabalho,klass='Interna',agente='',precisa=(),fixo=''):
    """dict(modelo, conexao, motivo, excluidos, existe). `fixo`: o modelo com que o trabalho começou; ele continua com o mesmo ou espera.
    Ordem: o que o trabalho já usa, o fixado ou escolhido para o agente, a política da fábrica e, por fim, o perfil do trabalho."""
    R=connections.records(x.c);M={k:m for k,m in model_profiles.records(x.c).items() if not m['embeddings'] and m['connection'] in R};rota=escopos.routed(x.c,x.org,x.project,agente);out={};ok=[]
    # O modelo fixado para o agente é de texto: não vale para imagem, vídeo e fala.
    if trabalho in connections.MIDIA:rota=dict(rota,**{k:v for k,v in (('locked',''),('place',{})) if (f_:=rota.get('locked') or next(iter(rota.get('place',{}).values()),'')) and M.get(f_,{}).get('profile')!=trabalho})
    preso=fixo or rota.get('locked') or next(iter(rota.get('place',{}).values()),'');P=None if preso else politica(x,M);fora={}
    if preso:pool={k:m for k,m in M.items() if k==preso}
    elif P:
        L=[k for k in P['choices'] if k in M and M[k]['profile']==trabalho];pool={k:M[k] for k in (L[:1] if P['mode']==MODOS[0] else L)}
        fora={k:'A política da fábrica revogou este modelo' if k in P['revoked'] else 'A política da fábrica só aceita modelo deste Mac' for k in pool if k in P['revoked'] or P['local']=='Sim' and not connections.local(R[pool[k]['connection']])}
        if not pool:P=None
    if not preso and not P:pool={k:m for k,m in M.items() if m['profile']==trabalho}
    for k,m in pool.items():
        r=R[m['connection']];why=fora.get(k) or recusa(x,m,r,klass,agente,precisa,rota.get('providers'))
        if why:out[f"{m['model']} · {r['provider']} {r['account']}"]=why
        else:ok.append(k)
    if not ok:
        breve=bool(pool) and not fora and all(connections.situation(R[m['connection']]) in PASSAGEIRA for m in pool.values())
        why='O modelo escolhido para este agente não está mais liberado' if preso and not pool else next(iter(out.values()),'') if preso or len(out)==1 else 'Nenhum modelo liberado atende. '+'; '.join(f'{n}: {w}' for n,w in list(out.items())[:3]) if out else f'Nenhum modelo liberado para {trabalho}'
        return dict(modelo=None,conexao=None,motivo=why,excluidos=out,existe=bool(pool) or bool(preso),passageiro=breve)
    forte=trabalho in JULGAMENTO
    if preso:k,why=ok[0],'Escolhido para este agente'
    elif P and P['mode']!=MODOS[2]:
        first=next((v[0] for n in ORDEM[4:] if (v:=P['rules'].get(n)) and v[0] in ok),ok[0]);k,why=first,f"Política da fábrica: {P['name']}"
    else:k,why=(max(ok,key=lambda k:(*forca(pool[k]),k)),'O mais forte entre os liberados para '+trabalho) if forte else (min(ok,key=lambda k:((pool[k].get('price') or 0)+(pool[k].get('price_out') or 0),pool[k]['model'],k)),'Menor custo entre os liberados para '+trabalho)
    m=M[k];return dict(modelo=m,conexao=R[m['connection']],motivo=why,excluidos=out,existe=True)
def reserva(x,item,atual,klass,agente='',precisa=()):
    """Modelo reserva escolhido por uma pessoa, se puder receber os mesmos dados. Devolve (modelo, conexão) ou o motivo de não valer."""
    M=model_profiles.records(x.c);R=connections.records(x.c);m=M.get(item)
    if not m or m['connection'] not in R:return None,'O modelo reserva não está mais liberado'
    if item==atual['id'] or m['connection']==atual['connection']:return None,'O modelo reserva usa a mesma conexão'
    r=R[m['connection']];P=politica(x,M)
    if P and (item in P['revoked'] or P['local']=='Sim' and not connections.local(r)):return None,'A política da fábrica não aceita o modelo reserva'
    why=recusa(x,m,r,klass,agente,precisa,escopos.routed(x.c,x.org,x.project,agente).get('providers'));return (None,'Modelo reserva: '+why) if why else ((m,r),'')


def pela_politica(policy,profiles,metrics,request,permitted,now):
    """Política da fábrica sobre a fila simulada e os créditos de ensaio. Os trabalhos dos agentes usam `eleger`, que lê a mesma política."""
    refused={}
    scores={}
    scope='Padrão'
    preferred=None
    # Valor fixado em um nível vem antes de regra, sessão e escolha de quem pede.
    if request.get('locked'):scope,preferred='Configuração fixada',request['locked']
    for k in () if preferred else ORDEM:
        matches=policy['rules'].get(k,[])
        if k=='Sessão' and request.get('session'):
            matches=[request['session']]
        if k=='Agente' and request.get('agent'):
            matches=[request['agent']]
        if not matches and k in request.get('place',{}):
            matches=[request['place'][k]]
        if matches:
            scope=k
            if len(set(matches))>1:
                return dict(status='Aguardar intervenção',reason='Empate obrigatório',scope=k)
            preferred=matches[0]
            break
    choices=policy['choices']
    if request.get('locked'):
        choices=[preferred] if preferred in choices else []
    elif policy['mode']=='Fixo':
        choices=choices[:1]
    for key in choices:
        m=profiles.get(key)
        reason=None
        if not permitted or not m:
            reason='Permissão ou organização'
        elif request.get('providers') is not None and request['vendors'].get(m['connection']) not in request['providers']:
            reason='Provedor não permitido neste lugar'
        elif key in policy['revoked']:
            reason='Modelo revogado'
        elif m['embeddings'] or m['profile'] not in (request.get('task','Programação'),'Simulação'):
            reason='Capacidade'
        elif m['connection']!='fake':
            reason='Privacidade e residência' if policy['local']=='Sim' or request['data']=='Restrita' else 'Conexão externa desabilitada'
        elif policy['until'].get(key,0)>now:
            reason='Circuito aberto'
        elif policy['spent']+sum(x['amount'] for x in policy['holds'].values())+1>policy['budget'] or policy['calls']>=policy['quota']:
            reason='Orçamento ou cota'
        elif policy['mode']==MODOS[2]:
            report=metrics.get(key)
            if not report or (policy['cost'] and report['cost'] is None):
                reason='Métrica ausente'
            else:
                scores[key]=policy['quality']*report['success']/6-policy['cost']*(report['cost'] or 0)-policy['latency']*report['latency_us']/1000
        if reason:
            refused[key]=reason
    eligible=[k for k in choices if k not in refused]
    if preferred not in choices and preferred:
        refused[preferred]='Fora da lista autorizada'
    selected=None
    if preferred in eligible:
        selected=preferred
    elif eligible:
        selected=max(eligible,key=lambda k:scores.get(k,0))
    return dict(status='Selecionado' if selected else 'Aguardar intervenção',selected=selected,scope=scope,
                rejected=refused,scores=scores)
