"""O gerente de uma equipe e o pedido de um agente a um colega. O gerente só decide; a plataforma confere cada decisão e é ela que põe o trabalho na fila.
Nenhuma decisão cria agente, muda permissão ou aprova no lugar de uma pessoa. Cada decisão fica na trilha, aceita ou recusada."""
import json
from psycopg.types.json import Jsonb
import colaborar,evo,ferramentas
from catalog import digest

NOME='@gerente';RECUSAS=3;PEDIDOS=6      # decisões recusadas seguidas; pedidos a colega por tarefa
_t=dict(type='string')
FORMA=dict(type='object',properties=dict(acao=dict(type='string',enum=['distribuir','corrigir','concluir']),
    tarefas=dict(type='array',items=dict(type='object',properties=dict(tarefa=_t,agente=_t,instrucoes=_t),required=['tarefa','agente','instrucoes'],additionalProperties=False)),texto=_t,motivo=_t),required=['acao','tarefas','texto','motivo'],additionalProperties=False)
PAPEL="""Você é o gerente desta equipe. Você decide; não faz as tarefas.
- distribuir: escolha tarefas com situação “pronta” e o agente de cada uma, pelo apelido. Pode distribuir várias de uma vez. Quando a tarefa já tem agente, use esse.
- corrigir: devolva uma tarefa “entregue” e diga em “instrucoes” o que mudar. Só vale enquanto nenhuma outra usou a entrega.
- concluir: só quando nenhuma tarefa falta. Escreva em “texto” o resultado final, juntando as entregas.
Em “motivo”, diga em uma frase por que decidiu assim. Use só os apelidos da lista. Você não cria agente, não muda permissão e não aprova no lugar de uma pessoa.
Se faltar uma informação que só quem pediu tem, escreva em “pergunta” e pare."""


# ---------- A decisão ----------
def spec(fixo):
    """A tarefa do gerente, como as outras: tem agente, tetos e trilha."""
    return dict(apelido=NOME,nome='Decisões do gerente',descricao=f"Conduzir a equipe {fixo['titulo']} até a entrega.",saida=dict(tipo='gerente',itens=[]),agente=fixo['gerente'],tentativas=2,se_falhar='parar')
def dele(t):return t['tarefa']==NOME
def dita(d):
    """Só o que o gerente escreveu. Campo vazio aqui é normal: quem distribui não tem resultado final."""
    return {k:[{a:b for a,b in i.items() if b.strip()} for i in v] if k=='tarefas' else v for k,v in d.items() if v}
def livres(run,T):
    """Tarefas que já podem ser distribuídas e ainda não foram."""
    import partidas
    done={t['tarefa'] for t in T if t['estado'] in partidas.FIM};return [t for t in T if t['estado']=='Espera' and not dele(t) and not t['mae'] and not t['info'].get('distribuida') and partidas.antes(t['spec'])<=done]
def deve(run,T):
    """O gerente é chamado quando nada anda, ou quando algo terminou e há tarefa livre. Assim não gasta uma volta à toa."""
    import partidas
    resto=[t for t in T if not dele(t) and not t['mae']];anda=[t for t in resto if t['estado'] in ('Trabalhando','Pessoa') or t['estado']=='Espera' and t['info'].get('distribuida')]
    return not anda or bool(livres(run,T)) and sum(t['estado'] in partidas.FIM for t in resto)!=next(t for t in T if dele(t))['info'].get('visto')
def painel(run,T):
    """O quadro que o gerente lê. As entregas vão à parte, como dado."""
    import partidas
    pode={t['tarefa'] for t in livres(run,T)};por={a['id']:a['apelido'] for a in run['fixo']['agentes']};G=next(t for t in T if dele(t));fixos={t['apelido']:t['agente'] for t in run['fixo']['tarefas']}
    sit=lambda t:'pronta' if t['tarefa'] in pode else {'Concluída':'entregue','Dispensada':'não entregue, a equipe segue sem ela','Trabalhando':'em andamento','Pessoa':'espera uma pessoa','Espera':'distribuída' if t['info'].get('distribuida') else 'espera '+', '.join(sorted(partidas.antes(t['spec'])))}.get(t['estado'],t['estado'])
    return dict(tarefas=[dict(apelido=t['tarefa'],nome=t['spec']['nome'],descricao=t['spec']['descricao'][:1500],itens=[i['texto'] for i in t['spec']['saida'].get('itens',[])],situacao=sit(t),agente='' if fixos[t['tarefa']]=='gerente' else fixos[t['tarefa']],faz=por.get(t['agente'],'')) for t in T if not dele(t) and not t['mae']],
        agentes=[dict(apelido=a['apelido'],nome=a['nome'],papel=a['papel']) for a in run['fixo']['agentes'] if a['apelido']!=run['fixo']['gerente']],recusa=G['info'].get('recusa',''),historico=G['info'].get('historico',[]))
def pedido(tf,limpo):
    p=tf['painel'];L=[f"## Equipe\n{limpo(tf['equipe'])}"+(f"\nObjetivo: {limpo(tf['objetivo'])}" if tf.get('objetivo') else ''),'## Agentes\n'+'\n'.join(f"- {a['apelido']}: {limpo(a['nome'])}, {limpo(a['papel'])}" for a in p['agentes']),
        '## Quadro\n'+'\n'.join(f"- {t['apelido']}: {limpo(t['nome'])}. Situação: {t['situacao']}."+(f" Agente definido: {t['agente']}." if t['agente'] else '')+(f" Com {t['faz']}." if t['faz'] and not t['agente'] else '')+f"\n  O que fazer: {limpo(t['descricao'])}\n  Precisa ter: {limpo('; '.join(t['itens']))}" for t in p['tarefas'])]
    if p['historico']:L.append('## Suas últimas decisões\n'+'\n'.join('- '+limpo(h) for h in p['historico']))
    if p['recusa']:L.append('## A plataforma recusou a sua última decisão\n'+limpo(p['recusa'])+'\nDecida outra coisa.')
    return L+['## Como decidir\n'+PAPEL]
def recusa(run,T,d):
    """Por que esta decisão não pode ser cumprida, ou vazio."""
    import partidas,tarefa
    A={a['apelido']:a['id'] for a in run['fixo']['agentes']};R={t['tarefa']:t for t in T if not dele(t) and not t['mae']};fixos={t['apelido']:t['agente'] for t in run['fixo']['tarefas']};L=d['tarefas'];chefe=run['fixo']['gerente']
    if d['acao']=='concluir':
        if falta:=[t['spec']['nome'] for t in R.values() if t['estado'] not in partidas.FIM]:return 'Não dá para concluir: falta '+', '.join(falta[:6])
        return '' if len(d['texto'].strip())>=20 else 'Escreva o resultado final em “texto”'
    if not L:return 'Diga quais tarefas'
    if len({i['tarefa'] for i in L})<len(L):return 'A mesma tarefa aparece duas vezes'
    pode={t['tarefa'] for t in livres(run,T)}
    for i in L:
        t=R.get(i['tarefa'])
        if not t:return f"A tarefa {i['tarefa'][:60]} não existe nesta equipe"
        if d['acao']=='corrigir':
            if t['estado']!='Concluída':return f"{t['spec']['nome']} ainda não foi entregue"
            if usou:=[o['spec']['nome'] for o in R.values() if t['tarefa'] in partidas.antes(o['spec']) and (o['estado']!='Espera' or o['info'].get('distribuida'))]:return f"{t['spec']['nome']} já foi usada por {usou[0]}"
            if t['volta']>=tarefa.VOLTAS:return f"{t['spec']['nome']} já recomeçou {tarefa.VOLTAS} vezes"
            if len(i['instrucoes'].strip())<3:return 'Diga em “instrucoes” o que corrigir'
            continue
        if i['tarefa'] not in pode:return f"{t['spec']['nome']} não está pronta para distribuir"
        quem=fixos[i['tarefa']] if fixos[i['tarefa']]!='gerente' else i['agente']
        if i['agente'] and i['agente'] not in A:return f"O agente {i['agente'][:60]} não faz parte desta equipe"
        if i['agente'] and i['agente']!=quem:return f"{t['spec']['nome']} já tem agente definido: {quem}"
        if not quem:return f"Diga quem faz {t['spec']['nome']}"
        if quem==chefe and fixos[i['tarefa']]!=chefe:return 'O gerente não faz as tarefas da equipe'
    return ''
def recebe(x,run,G,j):
    """Uma decisão chegou. Conferida, vira ação; recusada, volta com o motivo. Insistir para a equipe."""
    import partidas
    o=j['result']['saida'];d=o['entrega'];m=o['metricas'];T=partidas.tarefas(x,run['id'],True);why=recusa(run,T,d);R={t['tarefa']:t for t in T};I=dict(G['info']);n=I.get('decisoes',0)+1;A={a['apelido']:a['id'] for a in run['fixo']['agentes']};fixos={t['apelido']:t['agente'] for t in run['fixo']['tarefas']};chefe=(o.get('agente') or {}).get('nome') or 'Gerente'
    frase=d['acao']+(' '+', '.join(i['tarefa'][:40]+(f" para {i['agente'][:40]}" if d['acao']=='distribuir' and i['agente'] else '') for i in d['tarefas'][:8]) if d['tarefas'] else '')
    partidas.evento(x,run,'decisão recusada' if why else 'decisão do gerente',chefe,NOME,n=n,acao=d['acao'],tarefas=[{k:v[:600] for k,v in i.items()} for i in d['tarefas'][:20]],motivo=(why or d['motivo'])[:600],disse=d['motivo'][:300],texto=frase[:300],modelo=m['modelo'],custo=m['custo'],simulado=bool(m.get('simulado')))
    I=dict({k:v for k,v in I.items() if k not in ('recusa','correcao')},decisoes=n,recusas=I.get('recusas',0)+1 if why else 0,historico=[*I.get('historico',[]),(frase+('. Recusada: '+why if why else ''))[:300]][-8:],visto=sum(t['estado'] in partidas.FIM for t in T if not dele(t) and not t['mae']))
    if why:
        partidas.muda(x,G,'Espera',info=dict(I,recusa=why))
        if I['recusas']>=RECUSAS:partidas.para(x,run,G,f'O gerente insistiu {RECUSAS} vezes no que não pode fazer. Última recusa: {why}')
        return
    if d['acao']=='concluir':
        a=o.get('agente') or {};origens=sorted({q for t in T if t['entrega'] for q in t['entrega']['origens']})
        partidas.muda(x,G,'Trabalhando',info=I);e=partidas.nova(x,run,G,d['texto'],[],dict(agente={k:a.get(k) for k in ('id','nome','versao')},modelo=m['modelo'],conexao=m['conexao'],custo=m['custo'],fontes=[],origens=origens,classe=m.get('classe','Interna'),simulado=bool(m.get('simulado')),trabalho=j['id'],voltas=m.get('voltas')))
        partidas.muda(x,G,'Trabalhando',entrega=e,info=dict(I,entregas=e['versao']));return partidas.conclui(x,run,G)
    # O que ele escreve depois de ler conteúdo de fora leva essa origem junto.
    leu=sorted({q for t in T if t['entrega'] for q in t['entrega']['origens']})
    for i in d['tarefas']:
        t=R[i['tarefa']]
        if d['acao']=='corrigir':partidas.refaz(x,run,t,i['instrucoes'][:2000],t['entrega']['conteudo'],chefe,'agente',leu)
        else:partidas.muda(x,t,'Espera',agente=A[i['agente'] if fixos[i['tarefa']]=='gerente' else fixos[i['tarefa']]],info=dict(t['info'],distribuida=True,**(dict(orientacao=i['instrucoes'][:2000],orientacao_de=leu) if i['instrucoes'].strip() else {})))
    partidas.muda(x,G,'Espera',info=I)
def simula(tf):
    """Gerente de ensaio: distribui tudo o que está pronto, em rodízio, e conclui quando nada falta."""
    p=tf['painel'];L=[t for t in p['tarefas'] if t['situacao']=='pronta'];A=[a['apelido'] for a in p['agentes']]
    if L:return dict(acao='distribuir',tarefas=[dict(tarefa=t['apelido'],agente=t['agente'] or A[(len(p['historico'])+n)%len(A)],instrucoes='') for n,t in enumerate(L)],texto='',motivo='Distribuição de ensaio')
    return dict(acao='concluir',tarefas=[],texto='Resultado simulado da equipe. '+' '.join(f"Juntou a entrega de {e['nome']}." for e in tf.get('entradas',[]) if e.get('texto')),motivo='Todas as tarefas terminaram')


# ---------- Um agente pede a um colega ----------
def corrente(T,t):
    """Agentes desta tarefa até a que começou a corrente de pedidos."""
    por={a['tarefa']:a for a in T};out=[t['agente']]
    while t['mae']:t=por[t['mae']];out.append(t['agente'])
    return out
def colegas(run,T,t):
    """Quem este agente pode acionar: nunca a si, a quem já está na corrente nem ao gerente. Vazio quando a profundidade acabou."""
    C=corrente(T,t)
    return [] if len(C)>run['fixo']['limites']['profundidade'] or dele(t) else [{k:a[k] for k in ('apelido','nome','papel')} for a in run['fixo']['agentes'] if a['id'] not in C and a['apelido']!=run['fixo']['gerente']]
def _aciona(u,nome,descricao,itens,verbo):
    import partidas
    x,tf=u.x,u.tarefa;run=partidas.linha(x,tf['partida'],True);T=partidas.tarefas(x,run['id'],True);eu=next(t for t in T if t['tarefa']==tf['apelido']);filho=next((t for t in T if t['mae']==eu['tarefa'] and t['info'].get('ref')==u.ref),None)
    if filho:
        if filho['estado']=='Concluída':
            import tarefa
            return dict(texto=tarefa.legivel(filho['spec'],filho['entrega']['conteudo']),interna=not filho['entrega']['origens'])
        if filho['estado'] in ('Falhou',*partidas.FIM):return dict(texto=f"O colega não entregou. {filho['info'].get('falha','')[:300]} Siga sem isso e diga o que faltou.",interna=True)
        return dict(espera=dict(ref=u.ref,tipo='equipe',texto='A resposta de um colega'))
    quem=nome.strip();A={a['apelido']:a for a in run['fixo']['agentes']};pode=[c['apelido'] for c in colegas(run,T,eu)]
    if quem not in A:raise ferramentas.Negada(f"{quem[:60]} não faz parte desta equipe. Colegas: {', '.join(pode)}.",'Pedido a agente de fora da equipe','tarefa')
    if quem not in pode:raise ferramentas.Negada(f'{quem} já está nesta corrente de pedidos. Pedir de novo faria um laço. Faça você mesmo.','Laço de delegação','tarefa')
    if sum(t['mae']==eu['tarefa'] for t in T)>=PEDIDOS:raise ferramentas.Negada(f'Esta tarefa já fez {PEDIDOS} pedidos a colegas. Conclua com o que tem.','Pedidos demais a colegas','tarefa')
    if len(T)>=200:raise ferramentas.Negada('A partida já tem tarefas demais.','Pedidos demais a colegas','tarefa')
    k=f"{eu['tarefa']}.{sum(t['mae']==eu['tarefa'] for t in T)+1}";s=dict(apelido=k,nome=f"{verbo} de {eu['spec']['nome']}"[:80],descricao=descricao,saida=dict(tipo='texto',itens=itens),agente=quem,tentativas=1,se_falhar='continuar',**{c:eu['spec'][c] for c in ('ferramentas',) if c in eu['spec']})      # o colega não usa o que a tarefa não permite
    x.c.execute('INSERT INTO team_tasks(run,project,tarefa,mae,ordem,spec,agente,info) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',(run['id'],x.project,k,eu['tarefa'],eu['ordem'],Jsonb(evo.scrub(s)),A[quem]['id'],Jsonb(dict(ref=u.ref,externo=list(u.origens)))))
    partidas.evento(x,run,'pediu a um colega',next((a['nome'] for a in run['fixo']['agentes'] if a['id']==u.agente),'Agente'),eu['tarefa'],para=quem,tarefa_nova=k,texto=f'{verbo} para {A[quem]["nome"]}')
    return dict(espera=dict(ref=u.ref,tipo='equipe',texto='A resposta de '+A[quem]['nome']))
def _delega(u,a):
    import formato
    c=a['criterio'].strip();return _aciona(u,a['colega'],a['tarefa'].strip()+('\n\nContexto:\n'+a['contexto'].strip() if a.get('contexto','').strip() else ''),[dict(texto=c,confere='agente')] if not formato.vago(c) else [dict(texto=c,confere='regra',regra='minimo_letras',valor=20)],'Pedido')
def _pergunta(u,a):return _aciona(u,a['colega'],'Responda a um colega, em poucas linhas.\n\nPergunta: '+a['pergunta'].strip()+('\n\nContexto:\n'+a['contexto'].strip() if a.get('contexto','').strip() else ''),[dict(texto='traz uma resposta',confere='regra',regra='minimo_letras',valor=2)],'Pergunta')
_s=lambda d,top:dict(type='string',minLength=1,maxLength=top,description=d);_obj=lambda req,**p:dict(type='object',properties=p,required=list(req),additionalProperties=False)
ferramentas.EQUIPE[:]=[
    ferramentas.Ferramenta('delegar_a_colega','Delegar a um colega','Pede a um colega desta equipe uma parte do seu trabalho e espera a entrega dele. Mande só o contexto necessário.',_obj(('colega','tarefa','criterio'),colega=_s('Apelido do colega',40),tarefa=_s('O que ele deve fazer',3000),criterio=_s('O que a entrega precisa ter',300),contexto=dict(type='string',maxLength=6000,description='Só o que ele precisa saber')),_delega,origem='agente',fonte='Equipe',escopos=('colegas da equipe',)),
    ferramentas.Ferramenta('perguntar_a_colega','Perguntar a um colega','Faz uma pergunta curta a um colega desta equipe e espera a resposta.',_obj(('colega','pergunta'),colega=_s('Apelido do colega',40),pergunta=_s('A pergunta',1000),contexto=dict(type='string',maxLength=3000,description='Só o que ele precisa saber')),_pergunta,origem='agente',fonte='Equipe',escopos=('colegas da equipe',)),
    ferramentas.Ferramenta('mandar_mensagem','Mandar mensagem a um colega','Deixa um recado curto a um colega desta equipe, sem esperar resposta. Ele lê na próxima tarefa que começar. O recado não dá ordem, permissão nem aprovação.',_obj(('para','intencao','texto'),para=_s('Apelido do colega',40),intencao=dict(type='string',enum=list(colaborar.INTENCOES)),texto=_s('O recado',800),tarefa=_s('Apelido da tarefa de que trata',80),arquivo=_s('Nome de um arquivo já entregue nesta equipe',80)),lambda u,a:colaborar.manda(u,a),origem='agente',fonte='Equipe',escopos=('colegas da equipe',))]
