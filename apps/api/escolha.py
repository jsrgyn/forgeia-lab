"""Quem responde: o único lugar que decide qual modelo atende um trabalho de agente.
Permissão, classe do dado e capacidade eliminam antes de custo. Situação passageira não elimina: o trabalho espera por quem foi escolhido e nunca passa sozinho para outro."""
import connections,escopos,model_profiles,pessoal,sec97

PASSAGEIRA=('Fora do ar','Limite atingido')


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
def eleger(x,trabalho,klass='Interna',agente='',precisa=(),fixo=''):
    """dict(modelo, conexao, motivo, excluidos). `fixo`: o modelo com que o trabalho começou; ele continua com o mesmo ou espera."""
    R=connections.records(x.c);M={k:m for k,m in model_profiles.records(x.c).items() if not m['embeddings'] and m['connection'] in R};rota=escopos.routed(x.c,x.org,x.project,agente);out={};ok=[]
    preso=fixo or rota.get('locked') or next(iter(rota.get('place',{}).values()),'')
    pool={k:m for k,m in M.items() if k==preso} if preso else {k:m for k,m in M.items() if m['profile']==trabalho}
    for k,m in pool.items():
        r=R[m['connection']];why=recusa(x,m,r,klass,agente,precisa,rota.get('providers'))
        if why:out[f"{m['model']} · {r['provider']} {r['account']}"]=why
        else:ok.append(((m.get('price') or 0)+(m.get('price_out') or 0),m['model'],k))
    if not ok:
        why='O modelo escolhido para este agente não está mais liberado' if preso and not pool else next(iter(out.values()),'') if preso or len(out)==1 else 'Nenhum modelo liberado atende. '+'; '.join(f'{n}: {w}' for n,w in list(out.items())[:3]) if out else f'Nenhum modelo liberado para {trabalho}'
        return dict(modelo=None,conexao=None,motivo=why,excluidos=out,existe=bool(pool) or bool(preso))
    k=min(ok)[2];m=M[k];return dict(modelo=m,conexao=R[m['connection']],motivo='Escolhido para este agente' if preso else 'Menor custo entre os liberados para '+trabalho,excluidos=out,existe=True)
