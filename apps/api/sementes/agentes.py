"""Agentes de exemplo no cadastro atual: ganham setor, chefia e profissão. Identificador, histórico e trabalhos continuam os mesmos."""
from sementes import base,only_simulation

# Área do agente → setor de exemplo onde ele trabalha.
PLACE={'Produto':'Requisitos','Engenharia':'Técnico','Qualidade':'QA','Operações':'Implantação','Suporte':'Suporte'}


def seed(c,org,project,person):
    """Só completa o que falta em quem está em trabalho. Repetir não grava nada."""
    only_simulation()
    import admin,roster
    if project not in base.FACTORIES:return 0
    nodes={r['name']:str(r['id']) for r in c.execute("SELECT id,name FROM nodes WHERE kind='Setor' AND NOT archived ORDER BY id DESC")}
    pool=roster.roster(c,org,project);where=roster.places(c);n=0
    lead=next((r for r in sorted(pool.values(),key=lambda r:r['id']) if r['level']==roster.LEVELS[2] and r['status']=='Ativo' and r['name'] in [a[0] for a in base.AGENTS]),None)
    for r in sorted(pool.values(),key=lambda r:r['level']!=roster.LEVELS[2]):
        if r['status'] not in roster.LIVE:continue
        node='' if r['id'] in where else nodes.get(PLACE.get(r['area'],''),'')
        boss=lead['id'] if lead and not r['superior'] and roster.above(lead['level'],r['level']) and r['id']!=lead['id'] and r['level']!=lead['level'] else ''
        if not node and not boss:continue
        if node:roster.locate(c,org,r,node)
        admin.log(c,org,person,roster.AREA,'migrar',dict(item=roster.stored(dict(r,superior=boss or r['superior'])),target=node or where.get(r['id'])));n+=1
    return n
