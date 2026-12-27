"""Orquestradores, plano e revisão separada (etapa 58).

Um orquestrador geral divide o pedido entre orquestradores de área, que montam o plano: tarefas, dependências,
persona responsável, agente, kit, ferramenta, verificador automático, revisor de persona diferente, critérios de
aceite e testes previstos. Nada executa antes da aprovação humana do plano (Engenharia, docs/decisoes.md).
A execução reaproveita o diário durável (admin_log imutável, versão otimista) com a política da fila existente:
três tentativas com espera de 2 e 4 s, falhas para reprocessamento manual por Operações e efeito imutável por
chave (tarefa, ciclo) como ponto de retomada. Executor simulado e determinístico: não há modelo nem chamada externa.
Conteúdo de pedido e de ferramentas é dado, nunca instrução; saídas são rotuladas como geradas por IA.
"""
import os
import re
import time
from uuid import uuid4
from fastapi import HTTPException
from catalog import require, digest
import access, roster, kits57, providers
import ambiente, fatos

AREA = 'Orquestração'
ENV = os.getenv('FORGEIA_ENV')
GENERAL = 'Orquestrador geral'
VERIFIERS = ('não vazio', 'rótulo de IA', 'até 2000 caracteres')
LIMITS = dict(steps=(1, 200, 40), depth=(1, 5, 3), credits=(1, 500, 60), seconds=(10, 86400, 3600), parallel=(1, 5, 2))
ATTEMPTS = 3
MAX_REWORK = 3
DONE = ('aprovada', 'cancelada')
LABEL = '[Gerado por IA · simulação · revisão humana obrigatória]'


def orchestrator(area):
    return 'Orquestrador ' + area


def sanitize(value, limit=400):
    """Entradas e saídas auditadas como dado: sem controle, sem segredos aparentes, tamanho limitado."""
    text = re.sub(r'[\x00-\x1f\x7f]+', ' ', str(value)[:limit * 2])
    text = re.sub(r'[\w.+-]+@[\w-]+\.[\w.]+', '[e-mail removido]', text)
    text = re.sub(r'(?i)(bearer|token|senha|password|secret)\s*[:=]?\s*\S+', r'\1 [removido]', text)
    return text[:limit]


def verify(kind, output):
    text = output.get('texto', '')
    return {'não vazio': bool(text.strip()), 'rótulo de IA': text.startswith(LABEL),
            'até 2000 caracteres': 0 < len(text) <= 2000}[kind]


def state(c, project):
    plans, flag = {}, None
    for x in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq', (AREA,)):
        d = x['info']
        if d.get('env') != ENV or d.get('project') != project:
            continue
        if d['kind'] == 'plan':
            plans[d['id']] = d
        elif d['kind'] == 'flag':
            flag = d['enabled']
    return dict(plans=plans, enabled=True if flag is None else flag)


def job(project, actor):
    return access.jobs(project).get(actor)


def admin(c, project, actor):
    return access.row(c, project, actor)['admin']


def candidates(c, org, project):
    """Por área: persona ativa com agente ativo atribuído e ao menos uma ferramenta efetiva no kit."""
    s = kits57.state(c, project)
    agents = roster.roster(c, org, project)
    out = {}
    for agent in sorted(agents):
        e = kits57.effective(s, agent, agents)
        if not e['persona'] or not e['tools']:
            continue
        p = s['items']['persona'][e['persona']]
        kit = s['items']['kit'][e['kits'][0]]
        out.setdefault(p['area'], []).append(dict(
            persona=p['id'], persona_name=p['name'], human=p['human'], area=p['area'], agent=agent, agent_name=e['agent_name'],
            kit=kit['id'], kit_name=kit['name'], verifier=kit.get('verifier') or 'não vazio',
            tool=e['tools'][0], tool_name=e['tool_names'][0], seq=p.get('seq', 0)))
    # Determinístico: persona ativada mais recentemente primeiro; empate pelo id do agente.
    return {k: sorted(v, key=lambda y: (-y['seq'], y['agent'])) for k, v in out.items()}


def limits(raw):
    out = {}
    for k, (low, high, default) in LIMITS.items():
        v = (raw or {}).get(k, default)
        require(isinstance(v, int) and low <= v <= high, 422, f'Limite {k} fora de {low}–{high}')
        out[k] = v
    return out


def build(c, org, project, actor, a):
    """Orquestrador geral → orquestradores de área → tarefas. Determinístico; não executa nada."""
    title = a.get('title')
    request = a.get('request')
    areas = a.get('areas')
    require(isinstance(title, str) and 3 <= len(title.strip()) <= 80, 422, 'Título obrigatório')
    require(isinstance(request, str) and 10 <= len(request) <= 2000, 422, 'Descreva o pedido (10 a 2000 caracteres)')
    require(isinstance(areas, list) and 1 <= len(areas) <= 6 and len(set(areas)) == len(areas), 422, 'Informe de 1 a 6 áreas')
    pool = candidates(c, org, project)
    missing = [x for x in areas if x not in pool]
    require(not missing, 409, 'Sem persona ativa com kit nas áreas: ' + ', '.join(missing))
    chosen = {x: pool[x][0] for x in areas}
    every = [y for x in pool.values() for y in x]
    fixture = a.get('simulate') or {}
    if fixture:
        ambiente.only_trial()
    fail = fixture.get('fail') or {}
    require(isinstance(fail, dict) and all(k in areas and isinstance(v, int) and 0 <= v <= 6 for k, v in fail.items()),
            422, 'Falhas simuladas inválidas')
    tasks = []
    first = None
    for i, area in enumerate(areas):
        who = chosen[area]
        # Revisão cruzada: persona da próxima área do pedido; senão, qualquer outra persona ativa.
        reviewer = next((chosen[x] for x in areas[i + 1:] + areas[:i] if chosen[x]['persona'] != who['persona']), None) \
            or next((y for y in every if y['persona'] != who['persona']), None)
        require(reviewer, 409, 'Revisão exige outra persona ativa diferente da autora')
        t = dict(id=str(uuid4()), title=f'{area}: produzir parte do pedido', area=area, orchestrator=orchestrator(area),
                 author=who['persona'], **{k: who[k] for k in ('persona', 'persona_name', 'agent', 'agent_name', 'kit',
                 'kit_name', 'verifier', 'tool', 'tool_name')},
                 reviewer=reviewer['persona'], reviewer_name=reviewer['persona_name'], reviewer_human=reviewer['human'],
                 depends=[first] if first else [],
                 criteria=[f'Verificador automático do kit: {who["verifier"]}', 'Saída rotulada como gerada por IA',
                           f'Revisão aprovada por {reviewer["persona_name"]} (persona diferente da autora)'],
                 tests=[f'verificador:{who["verifier"]}', f'autorização:{who["tool_name"]} no kit {who["kit_name"]}'],
                 fail=fail.get(area, 0))
        tasks.append(t)
        first = first or t['id']
    final_reviewer = chosen[areas[0]]
    tasks.append(dict(id=str(uuid4()), title='Consolidar entrega das áreas', area='Geral', orchestrator=GENERAL,
                      author=GENERAL, persona=None, persona_name=GENERAL, agent=None, agent_name=GENERAL, kit=None,
                      kit_name='—', verifier='rótulo de IA', tool=None, tool_name='consolidação interna',
                      reviewer=final_reviewer['persona'], reviewer_name=final_reviewer['persona_name'],
                      reviewer_human=final_reviewer['human'], depends=[t['id'] for t in tasks],
                      criteria=['Todas as partes aprovadas pelos revisores', 'Rótulo de IA preservado',
                                'Aprovação final humana por Operações'],
                      tests=['verificador:rótulo de IA', 'dependências aprovadas'], fail=0))
    for t in tasks:
        t.update(status='planejada', attempts=0, cycle=1, rework=0, reprocess=0, available=0, chain=[t['author']],
                 feedback='', output=None, runs=[])
    return dict(id=str(uuid4()), title=title.strip(), request=sanitize(request, 2000), areas=areas, requester=actor,
                status='Aguardando aprovação', plan_version=1, limits=limits(a.get('limits')),
                used=dict(steps=0, credits=0, ms=0), deadline=None, tasks=tasks, effects={}, detections=[],
                approvals=[], tree=dict(root=GENERAL, children=[dict(orchestrator=orchestrator(x),
                                        tasks=[t['id'] for t in tasks if t['area'] == x]) for x in areas]))


def execute(c, org, project, p, t, now):
    """Uma tentativa. Retorna o efeito (novo ou já existente) ou levanta falha simulada."""
    key = f'{t["id"]}:{t["cycle"]}'
    tell = lambda *a, **k: fatos.de_tarefa(c, org, p, t, *a, **k)
    if t.get('agent') and key not in p['effects']:
        import bindings82
        proof=bindings82.invoke(c,org,project,p['requester'],t['agent'],sanitize(p['request'],400),key,
            dict(process='Orquestração',workflow=p['id'],stage=t['area'],orchestrator=t['orchestrator'],event='execução'))
        if proof:
            t['retrieval']=proof
            tell('busca','Pesquisando',texto='Consultou as fontes ligadas',info=dict(trechos=len(proof.get('refs') or [])))
            tell('motor','Pensando',texto='Chamou o motor de IA')
    if key in p['effects']:
        return p['effects'][key], False
    if t['tool']:
        kits57.authorize(c, org, project, t['agent'], t['tool'])
        tell('ferramenta', 'Revisando' if t['feedback'] else 'Trabalhando', texto='Usou ' + t['tool_name'])
    if t['fail'] > 0:
        t['fail'] -= 1
        raise RuntimeError('Falha simulada do executor')
    if t['persona']:
        text = f'{LABEL} {t["area"]}: proposta para "{sanitize(p["request"], 120)}"' + \
               (f' · ajustada conforme devolução: {t["feedback"]}' if t['feedback'] else '')
    else:
        parts = [x for x in p['tasks'] if x['id'] in t['depends']]
        text = LABEL + ' Consolidação: ' + ' | '.join(f'{x["area"]} v{x["cycle"]}' for x in parts)
    effect = dict(key=key, task=t['id'], cycle=t['cycle'], at=now, output=dict(texto=text), hash=digest([key, text]))
    p['effects'][key] = effect
    return effect, True


def tick(c, org, project, p, now, interrupt):
    lim, used = p['limits'], p['used']
    events = []
    by = {t['id']: t for t in p['tasks']}
    # Retomada: tarefa interrompida com efeito já gravado conclui sem novo efeito.
    for t in p['tasks']:
        if t['status'] == 'executando':
            t['status'] = 'fila'
            t['available'] = 0
            events.append(f'Retomada de {t["title"]} a partir do ponto de verificação')
            fatos.de_tarefa(c, org, p, t, 'retomada', 'Recebendo', texto='Voltou do ponto gravado depois de uma interrupção')
    ready = [t for t in p['tasks'] if t['status'] == 'fila' and t['available'] <= now
             and all(by[d]['status'] == 'aprovada' for d in t['depends'])]
    for t in ready[:lim['parallel']]:
        if used['steps'] >= lim['steps'] or used['credits'] >= lim['credits'] or now >= p['deadline']:
            p['status'] = 'Limite atingido'
            p['detections'].append(dict(kind='limite', at=now, detail=f'passos {used["steps"]}/{lim["steps"]} · '
                                        f'créditos {used["credits"]}/{lim["credits"]} · prazo'))
            events.append('Limite atingido: execução parada')
            break
        start = time.monotonic()
        used['steps'] += 1
        used['credits'] += 1
        t['attempts'] += 1
        tell = lambda *a, **k: fatos.de_tarefa(c, org, p, t, *a, **k)
        tell('iniciada', 'Lendo', marca='início', texto='Abriu a entrada', info=dict(entrada=fatos.pediu(p, t)))
        run = dict(attempt=t['attempts'], cycle=t['cycle'], at=now, tools=[t['tool_name']],
                   reasoning=f'Plano "{p["title"]}": {t["title"]} com {t["tool_name"]} do kit {t["kit_name"]}; '
                             f'critério: {t["criteria"][0]}', input=sanitize(p['request'] + (' · ' + t['feedback'] if t['feedback'] else '')),
                   cost=1)
        try:
            effect, new = execute(c, org, project, p, t, now)
        except HTTPException as e:
            t['status'] = 'bloqueada'
            run.update(result='recusada', output=sanitize(e.detail))
            p['detections'].append(dict(kind='fora do kit', at=now, task=t['id'], detail=sanitize(e.detail)))
            p['status'] = 'Intervenção humana'
            events.append(f'Chamada fora do kit recusada em {t["title"]}: {e.detail}')
            tell('bloqueada', 'Bloqueado', marca='início', nivel='Erro', texto='Recusada fora do kit: ' + str(e.detail))
        except RuntimeError as e:
            run.update(result='falhou', output=str(e))
            if t['attempts'] >= ATTEMPTS:
                t['status'] = 'falhas'
                events.append(f'{t["title"]} esgotou {ATTEMPTS} tentativas; aguarda reprocessamento por Operações')
                tell('esgotada', 'Falha', nivel='Erro', texto=str(e))
            else:
                t['status'] = 'fila'
                t['available'] = now + 2 * 2 ** (t['attempts'] - 1)
                events.append(f'{t["title"]} falhou; nova tentativa em {2 * 2 ** (t["attempts"] - 1)} s')
                tell('falhou', 'Falha', nivel='Erro', texto=str(e))
        else:
            run.update(result='efeito gravado' if new else 'efeito reaproveitado', effect=effect['key'],
                       output=sanitize(effect['output']['texto']))
            t['output'] = effect['output']
            if interrupt and new:
                t['status'] = 'executando'
                run['result'] = 'interrompida após gravar efeito'
                events.append(f'Interrupção simulada em {t["title"]} após o ponto de verificação')
                tell('falhou', 'Falha', nivel='Aviso', texto='Interrompida depois de gravar o resultado')
            elif not verify(t['verifier'], effect['output']):
                devolve(p, t, 'Verificador automático: ' + t['verifier'], 'verificador', now)
                voltou(c, org, p, t, 'verificador')
                events.append(f'Verificador {t["verifier"]} devolveu {t["title"]}')
            else:
                t['status'] = 'revisão'
                events.append(f'{t["title"]} aguarda revisão de {t["reviewer_name"]}')
                tell('entregue', 'Passando', de=t['agent'], para=t['reviewer_human'], texto='Entregou o resultado', info=dict(entrada=fatos.pediu(p, t), resultado=digest(effect['output'])[:32]))
                tell('aguarda decisão', 'Aguardando aprovação', marca='início', de=t['agent'], para=t['reviewer_human'], texto='Espera a revisão de uma pessoa')
        run['ms'] = int((time.monotonic() - start) * 1000)
        used['ms'] += run['ms']
        t['runs'].append(run)
    return events


def voltou(c, org, p, t, quem):
    """A entrega não passou: o agente corrige, ou o laço é interrompido."""
    fatos.de_tarefa(c, org, p, t, 'devolvida', 'Revisando', nivel='Aviso', de=quem, para=t['agent'], texto='A entrega voltou para correção')
    if t['status'] == 'laço detectado':
        fatos.de_tarefa(c, org, p, t, 'laço', 'Bloqueado', marca='início', nivel='Erro', texto=f'{t["rework"]} devoluções seguidas; o limite é {MAX_REWORK}', info=dict(regra='devoluções', vezes=t['rework'], limite=MAX_REWORK))


def todas(c, org, p, *a, **k):
    for t in p['tasks']:
        if t['status'] not in (*DONE, 'planejada'):
            fatos.de_tarefa(c, org, p, t, *a, **k)


def devolve(p, t, reason, by, now):
    t['rework'] += 1
    t['feedback'] = sanitize(reason, 200)
    if t['rework'] > MAX_REWORK:
        t['status'] = 'laço detectado'
        p['status'] = 'Intervenção humana'
        p['detections'].append(dict(kind='laço', at=now, task=t['id'], detail=f'{t["rework"]} devoluções seguidas'))
        return
    t['cycle'] += 1
    t['attempts'] = 0
    t['status'] = 'fila'
    t['available'] = 0
    t['returned_by'] = by


def manage(c, org, project, actor, cmd, version, log):
    access.check(c, project, actor, 'Ler')
    s = state(c, project)
    op, a = cmd.op, cmd.args
    now = time.time()

    def save(p, action):
        p.update(kind='plan', env=ENV, project=project, actor=actor, at=now)
        log(c, org, actor, AREA, action, p)
        return p

    if op == 'list':
        plans = sorted(s['plans'].values(), key=lambda x: x.get('created', 0), reverse=True)[:500]
        return dict(version=version, enabled=s['enabled'], plans=plans, limits={k: v[2] for k, v in LIMITS.items()},
                    candidates=candidates(c, org, project) if s['enabled'] else {}, verifiers=VERIFIERS,
                    job=job(project, actor), now=now, simulation=ambiente.trial(), engine=providers.engine('Orquestração'),
                    audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',
                                    (AREA,)).fetchall())
    require(cmd.expected == version, 409, 'Atualize a tela')
    if op == 'flag':
        access.check(c, project, actor, 'Acesso')
        require(isinstance(a.get('enabled'), bool), 422)
        log(c, org, actor, AREA, 'flag', dict(kind='flag', env=ENV, project=project, enabled=a['enabled']))
        return dict(enabled=a['enabled'])
    require(s['enabled'], 403, 'Módulo Orquestração desativado neste ambiente')
    require(not actor.startswith('Orquestrador'), 403, 'Orquestrador não decide: só pessoas aprovam')
    if op == 'request':
        access.check(c, project, actor, 'Editar')
        p = build(c, org, project, actor, a)
        p['created'] = now
        p['events'] = [dict(at=now, text=f'{GENERAL} dividiu o pedido entre {len(p["areas"])} áreas')]
        return save(p, 'request')
    p = s['plans'].get(a.get('plan'))
    require(p, 404, 'Plano inexistente')
    by = {t['id']: t for t in p['tasks']}
    ops_role = job(project, actor) == 'Operações' or admin(c, project, actor)

    def event(text):
        p['events'] = (p.get('events') or [])[-60:] + [dict(at=now, text=text)]

    def stands(owner):
        """A própria pessoa ou quem a substitui em um afastamento em curso."""
        import ausencias
        return actor == owner or owner in ausencias.replaced(c, actor)

    if op == 'revise':
        access.check(c, project, actor, 'Editar')
        require(p['status'] == 'Devolvido', 409, 'Só um plano devolvido volta para aprovação')
        require(stands(p['requester']), 403, 'Quem pediu o plano faz a correção')
        text = a.get('request', p['request'])
        require(isinstance(text, str) and 10 <= len(text) <= 2000, 422, 'Descreva o pedido (10 a 2000 caracteres)')
        if actor != p['requester']:
            p['editors'] = sorted({*p.get('editors', []), actor})
        p.update(request=sanitize(text, 2000), plan_version=p['plan_version'] + 1, status='Aguardando aprovação')
        event(f'Plano corrigido por {actor}: versão {p["plan_version"]} aguarda nova aprovação')
        return save(p, op)
    if op in ('approve_plan', 'return_plan', 'reject_plan'):
        require(p['status'] == 'Aguardando aprovação', 409, 'Plano não aguarda aprovação')
        require(job(project, actor) == 'Engenharia', 403, 'Plano é aprovado por Engenharia')
        require(actor not in (p['requester'], *p.get('editors', [])), 403, 'Quem pediu não aprova o próprio plano')
        if op == 'reject_plan':
            require(isinstance(a.get('reason'), str) and a['reason'].strip(), 422, 'Motivo obrigatório')
            p['status'] = 'Cancelado'
            p['approvals'].append(dict(actor=actor, decision='reprovado', reason=sanitize(a['reason'], 200), plan_version=p['plan_version'], at=now))
            for t in p['tasks']:
                t['status'] = 'cancelada'
            event(f'Plano reprovado por {actor}: {sanitize(a["reason"], 120)}')
            return save(p, op)
        if op == 'return_plan':
            require(isinstance(a.get('reason'), str) and a['reason'].strip(), 422, 'Motivo obrigatório')
            p['status'] = 'Devolvido'
            p['approvals'].append(dict(actor=actor, decision='devolvido', reason=sanitize(a['reason'], 200), at=now))
            event(f'Plano devolvido por {actor}')
        else:
            p['status'] = 'Aprovado'
            p['deadline'] = now + p['limits']['seconds']
            p['approvals'].append(dict(actor=actor, decision='aprovado', plan_version=p['plan_version'], at=now))
            for t in p['tasks']:
                t['status'] = 'fila'
                fatos.de_tarefa(c, org, p, t, 'atribuída', 'Recebendo', de='orquestrador', para=t['agent'], texto='Recebeu do orquestrador: ' + t['area'])
            event(f'Plano v{p["plan_version"]} aprovado por {actor}')
        return save(p, op)
    if op in ('tick', 'pause', 'resume', 'cancel', 'reprocess'):
        access.check(c, project, actor, 'Executar')
        require(ops_role or (op == 'cancel' and actor == p['requester']), 403, 'Execução é operada por Operações')
    if op == 'tick':
        require(p['status'] in ('Aprovado', 'Executando'), 409, 'Plano não está em execução: ' + p['status'])
        motor = providers.engine('Orquestração')
        if not motor['apt']:
            # O plano continua aprovado e na fila. Ninguém conclui tarefa com texto de exemplo.
            p['waits'] = motor['reason']
            event('Aguardando provedor: ' + motor['reason'])
            return save(p, 'tick')
        p.pop('waits', None)
        p['status'] = 'Executando'
        interrupt = a.get('interrupt') is True
        if interrupt:
            ambiente.only_trial()
        for text in tick(c, org, project, p, now, interrupt):
            event(text)
        if p['status'] == 'Executando' and all(t['status'] == 'aprovada' for t in p['tasks']):
            p['status'] = 'Aguardando aprovação final'
            event('Todas as tarefas revisadas; aguarda aprovação final humana')
        return save(p, 'tick')
    if op == 'pause':
        require(p['status'] in ('Aprovado', 'Executando'), 409)
        p['status'] = 'Pausado'
        todas(c, org, p, 'pausada', 'Pausado', marca='início', nivel='Aviso', de=actor, texto='Plano pausado por uma pessoa')
        event(f'Pausado por {actor}' + (': ' + sanitize(a['reason'], 120) if isinstance(a.get('reason'), str) and a['reason'].strip() else ''))
        return save(p, op)
    if op == 'resume':
        require(p['status'] in ('Pausado', 'Intervenção humana', 'Limite atingido'), 409)
        if p['status'] == 'Limite atingido':
            require(now < p['deadline'] and p['used']['steps'] < p['limits']['steps'] and
                    p['used']['credits'] < p['limits']['credits'], 409, 'Limite esgotado: replaneje com novo pedido')
        require(not any(t['status'] in ('bloqueada', 'laço detectado') for t in p['tasks']), 409,
                'Resolva tarefas bloqueadas antes de retomar')
        p['status'] = 'Executando'
        for t in p['tasks']:
            if t['status'] == 'fila':
                fatos.de_tarefa(c, org, p, t, 'retomada', 'Recebendo', de=actor, para=t['agent'], texto='Plano retomado')
            elif t['status'] == 'revisão':
                fatos.de_tarefa(c, org, p, t, 'aguarda decisão', 'Aguardando aprovação', marca='início', de=t['agent'], para=t['reviewer_human'], texto='Espera a revisão de uma pessoa')
        event(f'Retomado por {actor}')
        return save(p, op)
    if op == 'cancel':
        require(p['status'] not in ('Entregue', 'Cancelado'), 409)
        require(isinstance(a.get('reason'), str) and a['reason'].strip(), 422, 'Motivo obrigatório')
        p['status'] = 'Cancelado'
        todas(c, org, p, 'cancelada', 'Ocioso', nivel='Aviso', de=actor, texto='Plano cancelado por uma pessoa')
        for t in p['tasks']:
            if t['status'] not in DONE:
                t['status'] = 'cancelada'
        event(f'Cancelado por {actor}: {sanitize(a["reason"], 120)}')
        return save(p, op)
    if op == 'final':
        require(p['status'] == 'Aguardando aprovação final', 409)
        access.check(c, project, actor, 'Aprovar entrega')
        require(actor not in (p['requester'], *p.get('editors', [])), 403, 'Quem pediu não aprova a entrega final')
        p['status'] = 'Entregue'
        p['approvals'].append(dict(actor=actor, decision='entrega aprovada', at=now))
        event(f'Entrega aprovada por {actor}; uso externo segue proibido sem nova decisão')
        return save(p, op)
    t = by.get(a.get('task'))
    require(t, 404, 'Tarefa inexistente')
    if op == 'reprocess':
        require(t['status'] in ('falhas', 'bloqueada'), 409, 'Só tarefas em falhas ou bloqueadas')
        t.update(status='fila', attempts=0, available=0, reprocess=t['reprocess'] + 1)
        if p['status'] in ('Intervenção humana',) and not any(x['status'] in ('bloqueada', 'laço detectado') for x in p['tasks']):
            p['status'] = 'Executando'
        event(f'{t["title"]} reprocessada por {actor} (novo ciclo de tentativas)')
        fatos.de_tarefa(c, org, p, t, 'retomada', 'Recebendo', de=actor, para=t['agent'], texto='Voltou para a fila')
        return save(p, op)
    if op == 'review':
        require(t['status'] == 'revisão', 409, 'Tarefa não aguarda revisão')
        reviewer = a.get('reviewer')
        require(reviewer != t['author'], 403, 'Autor não revisa a própria entrega')
        require(not str(reviewer).startswith('Orquestrador'), 403, 'Orquestrador não aprova a própria entrega')
        require(reviewer == t['reviewer'], 403, 'Revisor diferente do designado no plano')
        require(stands(t['reviewer_human']) or admin(c, project, actor), 403, 'Só o responsável humano do revisor decide')
        decision = a.get('decision')
        require(decision in ('aprovar', 'devolver'), 422)
        if decision == 'aprovar':
            t['status'] = 'aprovada'
            t['approved'] = dict(reviewer=reviewer, actor=actor, at=now, cycle=t['cycle'])
            event(f'{t["title"]} aprovada por {t["reviewer_name"]} ({actor})')
            fatos.de_tarefa(c, org, p, t, 'aceita', 'Concluindo', de=actor, para=t['agent'], texto='A entrega foi aceita')
        else:
            require(isinstance(a.get('reason'), str) and a['reason'].strip(), 422, 'Motivo obrigatório')
            devolve(p, t, a['reason'], 'revisor', now)
            voltou(c, org, p, t, actor)
            event(f'{t["title"]} devolvida por {t["reviewer_name"]}: {sanitize(a["reason"], 120)}')
        if p['status'] == 'Executando' and all(x['status'] == 'aprovada' for x in p['tasks']):
            p['status'] = 'Aguardando aprovação final'
        return save(p, op)
    if op == 'delegate':
        access.check(c, project, actor, 'Executar')
        require(ops_role, 403, 'Delegação é operada por Operações')
        require(t['persona'] and t['status'] in ('fila', 'falhas'), 409, 'Só tarefas de persona na fila')
        target = a.get('target')
        pool = {y['persona']: y for x in candidates(c, org, project).values() for y in x}
        if target in t['chain']:
            p['detections'].append(dict(kind='delegação circular', at=now, task=t['id'], detail=' → '.join(
                [by_name(pool, x) for x in t['chain'] + [target]])))
            event('Delegação circular detectada e recusada em ' + t['title'])
            fatos.de_tarefa(c, org, p, t, 'laço', nivel='Erro', texto='Delegação circular recusada: ' + p['detections'][-1]['detail'], info=dict(regra='delegação circular', vezes=len(t['chain']) + 1, limite=0))
            # Recusa registrada: devolve o plano com o motivo em vez de exceção, para a detecção ficar no diário.
            return dict(save(p, 'detect'), refused='Delegação circular detectada')
        require(len(t['chain']) < p['limits']['depth'], 409, f'Profundidade máxima {p["limits"]["depth"]} atingida')
        require(target in pool, 404, 'Persona alvo sem kit ativo')
        y = pool[target]
        if y['area'] != t['area']:
            p['detections'].append(dict(kind='escalonamento indevido', at=now, task=t['id'],
                                        detail=f'{t["area"]} → {y["area"]} sem passar pelo {GENERAL}'))
            event('Escalonamento indevido recusado em ' + t['title'])
            return dict(save(p, 'detect'), refused='Escalonamento indevido: delegação fora da área')
        require(y['persona'] != t['reviewer'], 409, 'Revisor não pode virar autor')
        old = t['agent']
        t.update(persona=y['persona'], persona_name=y['persona_name'], agent=y['agent'], agent_name=y['agent_name'],
                 author=y['persona'], kit=y['kit'], kit_name=y['kit_name'], tool=y['tool'], tool_name=y['tool_name'],
                 chain=t['chain'] + [y['persona']])
        event(f'{t["title"]} delegada a {y["persona_name"]}')
        if old != y['agent']:
            fatos.de_tarefa(c, org, p, dict(t, agent=old), 'transferida', 'Passando', de=old, para=y['agent'], texto='Passou a tarefa para outro agente')
            fatos.de_tarefa(c, org, p, t, 'atribuída', 'Recebendo', de=old, para=y['agent'], texto='Recebeu a tarefa por delegação')
        return save(p, op)
    require(False, 422, 'Operação inválida')


def by_name(pool, key):
    return pool[key]['persona_name'] if key in pool else str(key)


def summary(c, project):
    """Árvore e progresso para o escritório virtual."""
    s = state(c, project)
    if not s['enabled']:
        return []
    out = []
    for p in sorted(s['plans'].values(), key=lambda x: x.get('created', 0), reverse=True)[:5]:
        out.append(dict(id=p['id'], title=p['title'], status=p['status'],
                        done=sum(t['status'] == 'aprovada' for t in p['tasks']), total=len(p['tasks']),
                        tree=[dict(orchestrator=n['orchestrator'], tasks=[dict(title=t['title'], persona=t['persona_name'],
                              agent=t['agent_name'], status=t['status']) for t in p['tasks'] if t['id'] in n['tasks']])
                              for n in p['tree']['children']] +
                             [dict(orchestrator=GENERAL, tasks=[dict(title=t['title'], persona=t['persona_name'],
                                   agent=t['agent_name'], status=t['status']) for t in p['tasks'] if t['area'] == 'Geral'])]))
    return out
