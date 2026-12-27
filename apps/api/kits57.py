"""Personas, skills, ferramentas e kits (etapa 57).

Persona = papel; Skill = instrução declarativa versionada; Ferramenta = contrato tipado com risco e executor;
Kit = conjunto versionado de skills e ferramentas por área. Um agente só usa o que o kit ativo da sua persona concede.
Estado em admin_log por snapshots versionados (sem tabela nova). Humanos aprovam; agentes nunca concedem a si mesmos.
"""
import json
import os
from uuid import uuid4
from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, ValidationError
from catalog import require
import access, roster, library, agents as specialties

AREA = 'Personas e kits'
ENV = os.getenv('FORGEIA_ENV')
KINDS = ('area', 'persona', 'skill', 'tool', 'kit')
STATES = ('Rascunho', 'Em revisão', 'Aprovado', 'Ativo', 'Suspenso', 'Revogado')
RISKS = ('leitura', 'escrita local', 'efeito externo')
EXECUTORS = ('interno', 'runner isolado', 'API (59)', 'MCP (60)', 'gateway (61)')
SCOPES = ('organização', 'setor', 'projeto')
MIGRATION = 'c4-57'
# Áreas e personas sugeridas no CATALOGO.txt do ciclo 4 (nomes fictícios). Persona não é pessoa do laboratório.
CATALOG = [('Programação', 'Téo', 'engenheiro de software'), ('Design', 'Lia', 'designer de produto'),
           ('Marketing', 'Rui', 'estrategista de marketing'), ('Social & Conteúdo', 'Bia', 'editora de conteúdo'),
           ('Vendas', 'Caio', 'executivo de vendas'), ('Dados', 'Vera', 'analista de dados'),
           ('Finanças', 'Otávio', 'analista financeiro'), ('Operações', 'Nina', 'analista de operações'),
           ('Jurídico', 'Dora', 'analista jurídica'), ('Direção', 'Helena', 'diretora executiva virtual')]
FIELDS = {
    'area': {'name'},
    'persona': {'name', 'area', 'role', 'tone', 'responsibilities', 'limits', 'excellence', 'reviewer', 'human'},
    'skill': {'name', 'area', 'instructions', 'inputs', 'outputs', 'examples', 'tests', 'source', 'handler', 'params'},
    'tool': {'name', 'risk', 'executor', 'input', 'output', 'scopes', 'limits', 'cost', 'origin', 'license'},
    'kit': {'name', 'area', 'skills', 'tools', 'verifier'},
}
TRANSITIONS = {'submit': ('Rascunho', 'Em revisão'), 'approve': ('Em revisão', 'Aprovado'),
               'activate': ('Aprovado', 'Ativo'), 'suspend': ('Ativo', 'Suspenso'), 'resume': ('Suspenso', 'Ativo'),
               'revoke': (None, 'Revogado')}


def state(c, project):
    """Última versão de cada item, histórico de versões, vínculos e flag do módulo."""
    out = {k: {} for k in KINDS}
    history, bindings, flag, migration = {}, {}, None, None
    for x in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq', (AREA,)):
        d = x['info']
        if d.get('env') != ENV or d.get('project') != project:
            continue
        if d['kind'] in KINDS:
            out[d['kind']][d['id']] = d
            history.setdefault(d['id'], []).append(d)
        elif d['kind'] == 'binding':
            bindings[d['id']] = d
        elif d['kind'] == 'flag':
            flag = d['enabled']
        elif d['kind'] == 'migration':
            migration = d
    if flag is None:
        flag = True
    return dict(items=out, history=history, bindings=bindings, enabled=flag, migration=migration)


def people(project):
    return [p for p in access.jobs(project) if p != 'Agente']


def approver(c, project, actor):
    """Aprovação e ativação: Gestor (Autorizar ferramenta) ou Aprovador (Aprovar entrega)."""
    from fastapi import HTTPException
    try:
        access.check(c, project, actor, 'Autorizar ferramenta')
    except HTTPException:
        access.check(c, project, actor, 'Aprovar entrega')


def validate_schema(schema):
    require(isinstance(schema, dict) and schema.get('type') == 'object', 422, 'Esquema deve ser objeto JSON')
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError:
        require(False, 422, 'Esquema JSON inválido')


def clean(kind, data, s):
    d = {k: data[k] for k in FIELDS[kind] if k in data}
    require(isinstance(d.get('name'), str) and 2 <= len(d['name'].strip()) <= 60, 422, 'Nome obrigatório')
    d['name'] = d['name'].strip()
    areas = {x['name'] for x in s['items']['area'].values() if x['status'] != 'Revogado'}
    if kind in ('persona', 'skill', 'kit'):
        require(d.get('area') in areas, 422, 'Área inexistente')
    if kind == 'persona':
        for k in ('role', 'tone', 'responsibilities', 'limits', 'excellence', 'reviewer', 'human'):
            require(isinstance(d.get(k), str) and d[k].strip(), 422, 'Campo obrigatório: ' + k)
        require(d['human'] in people(s['project']), 422, 'Responsável humano inexistente')
    if kind == 'skill':
        for k in ('instructions',):
            require(isinstance(d.get(k), str) and 10 <= len(d[k]) <= 4000, 422, 'Instruções obrigatórias')
        d['inputs'] = list(d.get('inputs') or [])
        d['outputs'] = list(d.get('outputs') or [])
        d['examples'] = list(d.get('examples') or [])
        d['tests'] = list(d.get('tests') or [])
        require(d['tests'] and all(isinstance(t, dict) and t.get('input') and t.get('expect') for t in d['tests']),
                422, 'Skill exige ao menos um teste com entrada e resultado esperado')
        # Etapa 68: skill executável por handler local, avaliada por versão antes do envio.
        if d.get('handler') is not None:
            import skills68
            skills68.load()
            require(d['handler'] in skills68.HANDLERS, 422, 'Handler inexistente')
            d['params'] = d.get('params') or {}
            require(isinstance(d['params'], dict) and len(json.dumps(d['params'])) <= 2000, 422, 'Parâmetros inválidos')
        else:
            d.pop('handler', None)
            d.pop('params', None)
    if kind == 'tool':
        require(d.get('risk') in RISKS, 422, 'Classe de risco inválida')
        require(d.get('executor') in EXECUTORS, 422, 'Executor inválido')
        validate_schema(d.get('input'))
        validate_schema(d.get('output'))
        d['scopes'] = sorted(set(d.get('scopes') or []))
        limits = d.get('limits') or {}
        require(isinstance(limits.get('calls_per_minute'), int) and 1 <= limits['calls_per_minute'] <= 600 and
                isinstance(limits.get('timeout_s'), int) and 1 <= limits['timeout_s'] <= 120, 422, 'Limites obrigatórios')
        for k in ('cost', 'origin', 'license'):
            require(isinstance(d.get(k), str) and d[k].strip(), 422, 'Campo obrigatório: ' + k)
    if kind == 'kit':
        d['skills'] = sorted(set(d.get('skills') or []))
        d['tools'] = sorted(set(d.get('tools') or []))
        require(all(x in s['items']['skill'] for x in d['skills']) and all(x in s['items']['tool'] for x in d['tools']),
                422, 'Kit referencia skill ou ferramenta inexistente nesta organização')
        # Verificador automático declarado no kit (etapa 58). Opcional; padrão "não vazio".
        d['verifier'] = d.get('verifier') or 'não vazio'
        require(d['verifier'] in ('não vazio', 'rótulo de IA', 'até 2000 caracteres'), 422, 'Verificador inválido')
    return d


def applicable(binding, sector):
    return binding['scope'] == 'organização' or binding['scope'] == 'projeto' or \
        (binding['scope'] == 'setor' and binding.get('sector') == sector)


def effective(s, agent_id, agents):
    """Permissões efetivas: persona ativa do agente → kits ativos por escopo (organização < setor < projeto).
    Escopo mais específico sobrepõe; negação explícita remove. Ordem estável por (precedência, seq)."""
    agent = agents.get(agent_id)
    if not agent or agent.get('status') != 'Ativo':
        return dict(agent=agent_id, agent_name=(agent or {}).get('name', ''), persona=None, persona_name='', kits=[],
                    tools=[], skills=[], tool_names=[], kit_names=[], skill_names=[], reason='Agente inexistente ou inativo')
    items = s['items']
    persona_binding = next((b for b in sorted(s['bindings'].values(), key=lambda b: b['seq'], reverse=True)
                            if b['type'] == 'agent' and b['agent'] == agent_id and b['active']), None)
    persona = items['persona'].get(persona_binding['persona']) if persona_binding else None
    if not persona or persona['status'] != 'Ativo':
        return dict(agent=agent_id, agent_name=agent['label'], persona=None, persona_name='', kits=[], tools=[],
                    skills=[], tool_names=[], kit_names=[], skill_names=[], reason='Sem persona ativa')
    sector = agent.get('area') or ''
    rank = {k: i for i, k in enumerate(SCOPES)}
    grants = sorted((b for b in s['bindings'].values() if b['type'] == 'kit' and b['persona'] == persona['id']
                     and b['active'] and applicable(b, sector)), key=lambda b: (rank[b['scope']], b['seq']))
    decision = {}
    for b in grants:
        decision[b['kit']] = (b['mode'], b['scope'])
    kits = [items['kit'][k] for k, (mode, _) in decision.items() if mode == 'conceder' and k in items['kit']
            and items['kit'][k]['status'] == 'Ativo']
    tools = sorted({t for k in kits for t in k['tools'] if items['tool'].get(t, {}).get('status') == 'Ativo'})
    skills = sorted({x for k in kits for x in k['skills'] if items['skill'].get(x, {}).get('status') == 'Ativo'})
    return dict(agent=agent_id, agent_name=agent['label'], persona=persona['id'], persona_name=persona['name'],
                kits=sorted(k['id'] for k in kits), tools=tools, skills=skills,
                tool_names=[items['tool'][t]['name'] for t in tools], kit_names=sorted(k['name'] for k in kits),
                skill_names=[items['skill'][x]['name'] for x in skills], reason='')


def authorize(c, org, project, agent_id, tool_id):
    """Ponto único de autorização para outros módulos. Recusa com motivo explícito."""
    s = state(c, project)
    require(s['enabled'], 403, 'Módulo Personas e kits desativado neste ambiente')
    agents = roster.roster(c, org, project)
    require(agent_id in agents, 403, 'Agente fora desta organização')
    tool = s['items']['tool'].get(tool_id)
    require(tool, 403, 'Ferramenta fora desta organização')
    require(tool['status'] == 'Ativo', 403, 'Ferramenta não ativa')
    e = effective(s, agent_id, agents)
    require(e['persona'], 403, e['reason'])
    if tool_id not in e['tools']:
        suspended = [k for k in s['items']['kit'].values() if tool_id in k['tools'] and k['status'] == 'Suspenso']
        require(False, 403, 'Kit suspenso' if suspended else 'Ferramenta fora do kit da persona')
    return dict(tool=tool, effective=e)


def sample(schema):
    """Saída de exemplo a partir do esquema, sem executar nada."""
    out = {}
    for k, v in (schema.get('properties') or {}).items():
        t = v.get('type')
        out[k] = {'string': 'exemplo', 'integer': 0, 'number': 0, 'boolean': False, 'array': [], 'object': {}}.get(t)
    return out


def diff(a, b):
    keys = sorted((set(a) | set(b)) - {'seq', 'at', 'actor', 'status', 'reviewer', 'approver', 'activator'})
    return [dict(field=k, before=a.get(k), after=b.get(k)) for k in keys if a.get(k) != b.get(k)]


def manage(c, org, project, actor, cmd, version, log):
    access.check(c, project, actor, 'Ler')
    s = state(c, project)
    s['project'] = project
    agents = roster.roster(c, org, project)
    op, a = cmd.op, cmd.args
    items = s['items']
    seq = [version]

    def save(kind, d):
        seq[0] += 1
        d.update(kind=kind, env=ENV, project=project, seq=seq[0], actor=actor)
        log(c, org, actor, AREA, op, d)
        return d

    if op == 'list':
        # A tela recebe só parte de cada lista: os nomes ligados vão junto de cada registro, e as opções já filtradas.
        def called(kind, ids):
            return [items[kind][i]['name'] for i in ids if i in items[kind]]

        def option(kind, keep, extra=''):
            return [dict(id=x['id'], name=x['name'] + (' · ' + x[extra] if extra else '')) for x in items[kind].values() if keep(x)]
        on = lambda x: x['status'] == 'Ativo'
        choices = dict(agente=[dict(id=k, name=v['label']) for k, v in agents.items() if v['status'] == 'Ativo'],
                       persona=option('persona', on, 'area'), kit=option('kit', on), skill=option('skill', on), tool=option('tool', on),
                       ferramenta=option('tool', lambda x: x['status'] != 'Revogado', 'status'),
                       area=[dict(id=x['name'], name=x['name']) for x in items['area'].values() if x['status'] != 'Revogado'],
                       versoes=[dict(id=x['id'], name=f"{x['name']} · v{x['version']}") for v in items.values() for x in v.values()
                                if x.get('version', 1) > 1])
        shown = {k: list(v.values()) for k, v in items.items()}
        shown['kit'] = [dict(x, skill_names=called('skill', x['skills']), tool_names=called('tool', x['tools'])) for x in shown['kit']]
        links = [dict(b, agent_name=agents.get(b.get('agent'), {}).get('name', ''), persona_name=''.join(called('persona', [b['persona']])),
                      kit_name=''.join(called('kit', [b.get('kit')]))) for b in s['bindings'].values() if b['active']]
        return dict(version=version, enabled=s['enabled'], migration=s['migration'], states=STATES, risks=RISKS,
                    executors=EXECUTORS, scopes=SCOPES, items=shown, bindings=links, choices=choices,
                    agents={k: dict(name=v['label'], status=v['status']) for k, v in agents.items()},
                    people=people(project),
                    effective={k: effective(s, k, agents) for k in agents},
                    audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',
                                    (AREA,)).fetchall())
    if op == 'compare':
        h = s['history'].get(a.get('id'), [])
        require(len(h) >= 1, 404)
        n = {x['version']: x for x in h}
        require(a.get('a') in n and a.get('b') in n, 422, 'Versões inexistentes')
        return dict(id=a['id'], a=a['a'], b=a['b'], changes=diff(n[a['a']], n[a['b']]))
    if op == 'simulate':
        r = authorize(c, org, project, a.get('agent'), a.get('tool'))
        try:
            Draft202012Validator(r['tool']['input']).validate(a.get('input'))
        except ValidationError as e:
            require(False, 422, 'Entrada fora do esquema: ' + e.message[:120])
        return dict(permitted=True, effect='nenhum', risk=r['tool']['risk'], executor=r['tool']['executor'],
                    confirmation=r['tool']['risk'] != 'leitura', output=sample(r['tool']['output']))
    require(cmd.expected == version, 409, 'Atualize a tela')
    if op == 'flag':
        access.check(c, project, actor, 'Acesso')
        require(isinstance(a.get('enabled'), bool), 422)
        save('flag', dict(id='flag', enabled=a['enabled']))
        return dict(enabled=a['enabled'])
    require(s['enabled'], 403, 'Módulo Personas e kits desativado neste ambiente')
    if op == 'migrate':
        access.check(c, project, actor, 'Estrutura')
        require(not s['migration'] or s['migration']['state'] == 'revertida', 409, 'Migração já aplicada')
        created = []
        human = people(project)[0]
        for area, name, role in CATALOG:
            if not any(x['name'] == area and x['status'] != 'Revogado' for x in items['area'].values()):
                created.append(save('area', dict(id=str(uuid4()), name=area, version=1, status='Ativo', author=actor,
                                                 origin=MIGRATION))['id'])
            created.append(save('persona', dict(id=str(uuid4()), name=name, area=area, role=role, tone='cordial e objetivo',
                responsibilities='Executar a área ' + area + ' conforme o kit aprovado', limits='Não aprova a própria entrega; usa só o kit ativo',
                excellence='Entrega revisada por outra persona e aprovada por humano', reviewer='Outra persona da área',
                human=human, version=1, status='Rascunho', author=actor, origin=MIGRATION))['id'])
        reused = 0
        for x in library.items(c).values():
            if x['tab'] == 'Ferramentas' and x['status'] == 'Publicado' and not any(
                    t.get('library') == x['id'] for t in items['tool'].values()):
                created.append(save('tool', dict(id=str(uuid4()), name=x['name'][:60], risk='leitura', executor='interno',
                    input={'type': 'object'}, output={'type': 'object'}, scopes=['read'],
                    limits={'calls_per_minute': 30, 'timeout_s': 10}, cost='sem custo', origin='Biblioteca',
                    license='interna', library=x['id'], version=1, status='Rascunho', author=actor, origin_migration=MIGRATION))['id'])
                reused += 1
        save('migration', dict(id=MIGRATION, state='aplicada', created=created))
        return dict(created=len(created), reused_tools=reused)
    if op == 'rollback':
        access.check(c, project, actor, 'Estrutura')
        m = s['migration']
        require(m and m['state'] == 'aplicada', 409, 'Nada a reverter')
        touched = [k for k in KINDS for x in items[k].values() if x['id'] in m['created']]
        require(all(items[k][i]['status'] in ('Rascunho', 'Revogado') or k == 'area'
                    for k in KINDS for i in m['created'] if i in items[k]), 409,
                'Itens da migração já avançaram no ciclo de vida. Revogue-os manualmente antes de reverter.')
        for k in KINDS:
            for i in m['created']:
                if i in items[k] and items[k][i]['status'] != 'Revogado':
                    save(k, {**items[k][i], 'status': 'Revogado', 'reason': 'Reversão da migração ' + MIGRATION})
        save('migration', dict(id=MIGRATION, state='revertida', created=m['created']))
        return dict(reverted=len(touched))
    if op == 'create':
        kind = a.get('type')
        require(kind in KINDS, 422)
        access.check(c, project, actor, 'Estrutura' if kind == 'area' else 'Editar')
        d = clean(kind, a.get('data') or {}, s)
        require(not any(x['name'] == d['name'] and x.get('area') == d.get('area') and x['status'] != 'Revogado'
                        for x in items[kind].values()), 409, 'Nome já usado')
        return save(kind, dict(**d, id=str(uuid4()), version=1, status='Ativo' if kind == 'area' else 'Rascunho',
                               author=actor))
    if op == 'edit':
        kind = a.get('type')
        require(kind in KINDS and kind != 'area', 422)
        access.check(c, project, actor, 'Editar')
        cur = items[kind].get(a.get('id'))
        require(cur, 404)
        require(cur['status'] in ('Rascunho', 'Aprovado', 'Ativo', 'Suspenso'), 409, 'Item revogado')
        d = clean(kind, {**{k: cur.get(k) for k in FIELDS[kind]}, **(a.get('data') or {})}, s)
        # Nova versão volta a rascunho: aprovação anterior não vale para conteúdo novo.
        new = {k: v for k, v in cur.items() if k not in FIELDS[kind]}
        new.update(d, version=cur['version'] + 1, status='Rascunho', author=actor, approver=None, activator=None)
        return save(kind, new)
    if op in TRANSITIONS:
        kind = a.get('type')
        require(kind in KINDS and kind != 'area', 422)
        cur = items[kind].get(a.get('id'))
        require(cur, 404)
        source, target = TRANSITIONS[op]
        require(source is None and cur['status'] != 'Revogado' or cur['status'] == source, 409,
                'Transição inválida a partir de ' + cur['status'])
        extra = {}
        if op == 'submit':
            access.check(c, project, actor, 'Editar')
            require(actor == cur['author'], 403, 'Somente o autor envia para revisão')
            if kind == 'kit':
                require(cur['skills'] or cur['tools'], 422, 'Kit vazio')
            if kind == 'skill' and cur.get('handler'):
                import skills68
                ev = skills68.latest(c, project, cur['id'], cur['version'])
                require(ev, 409, 'Avalie a skill antes de enviar')
                require(ev['passed'], 422, f'Skill reprovada na avaliação ({ev["score"]:.0%})')
                extra['evaluation'] = {k: ev[k] for k in ('id', 'score', 'tests', 'params_sha256')}
            elif kind == 'skill':
                extra['test_results'] = [dict(input=t['input'], expect=t['expect'],
                                              passed=any(t['expect'] in str(e.get('output', '')) for e in cur['examples']
                                                         if str(e.get('input')) == str(t['input'])))
                                         for t in cur['tests']]
                require(all(x['passed'] for x in extra['test_results']), 422, 'Testes da skill falharam')
        elif op == 'approve':
            require(actor != cur['author'], 403, 'Autoaprovação recusada')
            approver(c, project, actor)
            extra['approver'] = actor
        elif op == 'activate':
            require(actor != cur['author'], 403, 'Autor não ativa o próprio item')
            approver(c, project, actor)
            if kind == 'kit':
                require(all(items['skill'][x]['status'] == 'Ativo' for x in cur['skills']) and
                        all(items['tool'][x]['status'] == 'Ativo' for x in cur['tools']), 409,
                        'Kit depende de skill ou ferramenta não ativa')
            extra['activator'] = actor
        else:
            access.check(c, project, actor, 'Autorizar ferramenta')
            if op in ('suspend', 'revoke'):
                require(isinstance(a.get('reason'), str) and a['reason'].strip(), 422, 'Motivo obrigatório')
                extra['reason'] = a['reason'].strip()
        return save(kind, {**cur, **extra, 'status': target})
    if op == 'assign':
        access.check(c, project, actor, 'Autorizar ferramenta')
        if a.get('type') == 'agent':
            require(a.get('agent') in agents and agents[a['agent']]['status'] == 'Ativo', 422, 'Agente fora desta organização')
            p = items['persona'].get(a.get('persona'))
            require(p and p['status'] == 'Ativo', 409, 'Persona não ativa')
            for b in s['bindings'].values():
                if b['type'] == 'agent' and b['agent'] == a['agent'] and b['active']:
                    save('binding', {**b, 'active': False})
            return save('binding', dict(id=str(uuid4()), type='agent', agent=a['agent'], persona=p['id'], active=True))
        require(a.get('type') == 'kit', 422)
        p, k = items['persona'].get(a.get('persona')), items['kit'].get(a.get('kit'))
        require(p and p['status'] == 'Ativo', 409, 'Persona não ativa')
        require(k and k['status'] == 'Ativo', 409, 'Kit não ativo')
        require(a.get('scope') in SCOPES and a.get('mode') in ('conceder', 'negar'), 422)
        require(a['scope'] != 'setor' or a.get('sector') in set(specialties.SPECIALTIES.values()), 422, 'Setor inválido')
        return save('binding', dict(id=str(uuid4()), type='kit', persona=p['id'], kit=k['id'], scope=a['scope'],
                                    sector=a.get('sector', ''), mode=a['mode'], active=True))
    if op == 'unassign':
        access.check(c, project, actor, 'Autorizar ferramenta')
        b = s['bindings'].get(a.get('id'))
        require(b and b['active'], 404)
        return save('binding', {**b, 'active': False})
    require(False, 422, 'Operação desconhecida')
