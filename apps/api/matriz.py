"""Matriz única de permissões: perfil, tipo de recurso, ações e alcance. A API confere aqui; menu e botões saem da mesma resposta.
Perfil abre portas. A função no processo decide etapas e continua conferida à parte."""
from contextvars import ContextVar
from dataclasses import dataclass,field

READ=('Ler','Exportar','Ver custo')
WRITE=('Editar','Executar','Usar conexão','Editar skill','Gerenciar modelo','Autorizar ferramenta','Aprovar entrega','Estrutura','Acesso')
ACTIONS=READ+WRITE
# Recurso → como aparece na tela e o que reúne.
RESOURCES={
    'pedidos':('Pedidos','Portal do solicitante: abrir, acompanhar e avaliar pedidos'),
    'demandas':('Demandas e execuções','Fila de demandas, execuções, coordenação, processos e planos'),
    'paineis':('Painéis','Fábrica ao vivo, métricas, relatórios e custos'),
    'agentes':('Agentes','Cadastro de agentes, personas, kits e modelos'),
    'conhecimento':('Conhecimento','Documentos, bases, memórias, skills e biblioteca'),
    'atendimento':('Atendimento','Chamados, incidentes, conversas, avisos e registro de defeito'),
    'ferramentas':('Ferramentas e integrações','Conexões, APIs, canais, estúdios e bases de dados'),
    'entrega':('Qualidade e entrega','Testes, pipelines, versões, ambientes e publicação'),
    'estrutura':('Estrutura','Escritórios, setores, equipes e responsáveis'),
    'registros':('Registros e trilhas','Trilha de tudo o que foi registrado e observabilidade'),
    'parametros':('Parâmetros da fábrica','Governança, segurança, portabilidade, recuperação e catálogo'),
    'acesso':('Usuários e perfis','Cadastro de usuários, perfis e alcance'),
}
_by=dict(
    pedidos=['Portal do solicitante'],
    demandas=['Trabalho dos setores','Coordenação','Designer','Execução durável','Orquestração','Fábrica de Software','Produto e planejamento','Programação'],
    paineis=['Fábrica ao vivo','Métricas e capacidade','Relatórios e painéis','Custos e orçamento'],
    agentes=['Pessoas e agentes','Equipes de agentes','Fluxos','Configuração por escopo','Personalidades e especializações','Personas e kits','Biblioteca de personas','IA · Modelos e perfis','IA · Políticas de seleção','IA · Local',
        'Comparação e roteamento','Avaliações de IA','Agentes externos (A2A)'],
    conhecimento=['Biblioteca','Ferramentas dos agentes','Kits de trabalho','Skills','Avaliação de skills','Biblioteca editorial','Memórias','Conhecimento · RAG','Conhecimento e RAG','Transferência de conhecimento','Biblioteca de arquivos',
        'Documentos locais','Memória e provas','Grafo de conhecimento','Engenharia de prompts'],
    atendimento=['Suporte e logs','Entrada de incidentes','Central de atendimento','Incidentes e problemas','Prazos, serviços e mudanças','Conversas','Notificações'],
    ferramentas=['IA · Conexões','Clientes da API','Sistemas externos','Central de APIs','Integrações · Google Workspace','Central MCP','Central de integrações','Serviços e Git','Bancos de dados','Biblioteca SQL','Analistas e BI',
        'Webhooks de saída','E-mail','Interoperabilidade','Runtimes e formatos','Ferramentas técnicas','Gateway de IA','Produção de mídia','Revisão de texto','Estúdio de imagem','Vídeo local','Áudio local',
        'Kit de Marketing','Kit de Design','Kit de Social & Conteúdo','Kit de Programação','Kit de Vendas','Kit de Dados','Kit de Finanças','Kit de Operações','Kit Jurídico','Kit de Direção'],
    entrega=['QA e evidências','Design e UX','Engenharia e tecnologias','Integração e entrega contínuas','Pipelines','Ambientes temporários','Central de qualidade','Artefatos e versões','Infraestrutura','Publicações','Impacto no ERP'],
    estrutura=['Estrutura','Nova unidade'],
    registros=['Trilha de registros','Observabilidade de IA'],
    parametros=['Governança e emergência','Segurança e operação','Segurança e privacidade','Proteções dos agentes','Portabilidade','Recuperação','Catálogo de recursos'],
    acesso=['Pessoas e acesso'],
)
AREA={a:r for r,areas in _by.items() for a in areas}
# Módulos que pedem mais do que ler para abrir: ações no próprio recurso e funções no processo. O menu e a prévia usam a mesma tabela.
OPENS={
    'Nova unidade':(('Estrutura','Gerenciar modelo'),()),'Portabilidade':(('Estrutura','Exportar'),()),
    'Suporte e logs':(('Usar conexão',),()),'Webhooks de saída':(('Usar conexão',),()),
    'E-mail':(('Usar conexão','Acesso'),()),'Entrada de incidentes':(('Editar',),('Autoria',)),
    'Execução durável':(('Aprovar entrega',),('Operações',)),'Recuperação':(('Aprovar entrega',),('Operações',)),
    'Biblioteca editorial':((),('Autoria','Produto','Engenharia','QA')),
}
# Módulos em que gravar pede uma ação certa, e não qualquer uma de gravação. A porta e os botões usam a mesma tabela.
WRITES={'Estrutura':('Estrutura',),'Configuração por escopo':('Gerenciar modelo',)}
def lacks(area,grants,job=None):
    """O que falta para abrir o módulo, em palavras. Sem `job`, a função não entra na conta."""
    actions,jobs=OPENS.get(area,((),()))
    if job is not None and jobs and job not in jobs:return 'a função '+' ou '.join(filter(None,(', '.join(jobs[:-1]),jobs[-1])))+' no processo'
    gone=[a for a in actions if a not in grants.get('acesso' if a=='Acesso' else AREA[area],())]
    return 'a permissão '+' e '.join('administrar acesso' if a=='Acesso' else a for a in gone) if gone else ''
# Cadastros da fábrica inteira que quem tem alcance limitado ainda precisa ler para trabalhar no seu pedaço.
SHARED=('Designer','Biblioteca','Skills','Personalidades e especializações','Personas e kits','Biblioteca de personas','IA · Modelos e perfis','IA · Políticas de seleção','IA · Local','IA · Conexões','Governança e emergência')

R=('Ler',);RE=('Ler','Exportar');RC=READ
WORK=(*READ,'Editar','Executar','Usar conexão')
ALL=tuple(a for a in ACTIONS if a!='Acesso')


@dataclass(frozen=True)
class Profile:
    id:str
    name:str
    scope:str                                   # instancia, fabrica, escritorios, setores ou agentes
    summary:str
    cannot:str
    grants:dict=field(default_factory=dict)     # recurso → ações
    ready:bool=True
    base:str=''
    version:int=1


SCOPES={'instancia':'Toda a instância','fabrica':'A fábrica inteira','escritorios':'Escritórios escolhidos','setores':'Setores escolhidos','agentes':'Agentes escolhidos'}
LIMITED=('escritorios','setores','agentes')
ADMIN='administrador'
READY={p.id:p for p in (
    Profile(ADMIN,'Administrador','instancia','Cuida de usuários, perfis, fábricas, parâmetros e de todos os cadastros.','Aprovar o que a própria pessoa fez.',
        {**{r:ALL for r in RESOURCES if r!='acesso'},'acesso':('Ler','Acesso')}),
    Profile('operador','Operador','fabrica','Trabalha nas demandas, execuções e filas e usa as ferramentas liberadas.','Cadastrar usuários ou mudar parâmetros.',
        dict(pedidos=('Ler','Editar'),demandas=(*WORK,'Aprovar entrega'),paineis=RC,agentes=R,conhecimento=R,atendimento=('Ler','Editar'),ferramentas=('Ler','Editar','Executar','Usar conexão'),
            entrega=(*WORK,'Aprovar entrega'),estrutura=R,registros=R)),
    Profile('suporte','Suporte','fabrica','Atende chamados, lê os registros técnicos e encaminha o que encontrou.','Corrigir automaticamente ou aprovar entrega.',
        dict(pedidos=('Ler','Editar'),demandas=R,paineis=R,agentes=R,conhecimento=R,atendimento=(*RE,'Editar','Executar','Usar conexão'),ferramentas=R,entrega=R,estrutura=R,registros=RE)),
    Profile('resp-escritorio','Responsável por escritório','escritorios','Cuida dos setores, das pessoas alocadas, das atividades e das decisões dos escritórios escolhidos.','Ver ou mudar outros escritórios.',
        dict(pedidos=('Ler','Editar'),demandas=(*RE,'Editar','Executar','Aprovar entrega'),paineis=RE,agentes=('Ler','Gerenciar modelo'),estrutura=('Ler','Estrutura'))),
    Profile('resp-setor','Responsável por setor','setores','Cuida dos agentes, das atividades e das decisões dos setores escolhidos.','Ver ou mudar outros setores.',
        dict(pedidos=('Ler','Editar'),demandas=(*RE,'Editar','Executar','Aprovar entrega'),paineis=RE,agentes=('Ler','Gerenciar modelo'),estrutura=R)),
    Profile('resp-agentes','Responsável por agentes','agentes','Cadastra, ativa, pausa e avalia os agentes escolhidos.','Ver ou mudar outros agentes.',
        dict(paineis=R,agentes=('Ler','Editar','Executar','Gerenciar modelo'))),
    Profile('curador','Curador de conhecimento','fabrica','Cuida de documentos, bases, memória e skills.','Publicar o que a própria pessoa escreveu.',
        dict(demandas=R,paineis=R,agentes=R,estrutura=R,conhecimento=(*RE,'Editar','Executar','Usar conexão','Editar skill','Gerenciar modelo','Autorizar ferramenta','Aprovar entrega'))),
    Profile('usuario','Usuário','fabrica','Abre pedidos, acompanha os seus e avalia as entregas que recebeu.','Mexer em cadastros.',dict(pedidos=('Ler','Editar'))),
    Profile('monitor-fabrica','Monitor da fábrica','fabrica','Vê painéis, agentes e filas de toda a fábrica.','Gravar qualquer coisa.',dict(demandas=R,paineis=RC,agentes=R,estrutura=R)),
    Profile('monitor-escritorio','Monitor do escritório','escritorios','Vê painéis, agentes e filas dos escritórios escolhidos.','Gravar qualquer coisa.',dict(demandas=R,paineis=R,agentes=R,estrutura=R)),
    Profile('auditor','Auditor','fabrica','Lê os registros da fábrica e exporta trilhas.','Gravar qualquer coisa.',
        {**{r:RC for r in RESOURCES if r not in ('acesso','pedidos')}}),
)}
# Papéis de antes dos perfis, com exatamente as mesmas ações em toda a fábrica. Viram perfis próprios, que o administrador pode trocar ou arquivar.
OLD={'Leitor':{'Ler'},'Auditor':{'Ler','Exportar','Ver custo'},'Operador':{'Ler','Editar','Executar','Usar conexão'},
    'Gestor':{'Ler','Editar','Executar','Usar conexão','Editar skill','Gerenciar modelo','Autorizar ferramenta'},'Aprovador':{'Ler','Aprovar entrega'}}
def old_id(role):return role.lower()+'-anterior'
def old_grants(role):return {r:[a for a in ACTIONS if a in OLD[role]] for r in RESOURCES if r!='acesso'}


def resource(area):return AREA.get(area)
def label(r):return RESOURCES[r][0]
def seed(c,roles=OLD):
    """Perfis equivalentes aos papéis antigos, para bases que já os usavam e para as pessoas de exemplo."""
    from psycopg.types.json import Jsonb
    # Os perfis valem para a instância inteira: já criados, a pessoa desta fábrica não precisa poder criá-los.
    tem={r['id'] for r in c.execute('SELECT id FROM profiles').fetchall()}
    for role in roles:
        if old_id(role) in tem:continue
        c.execute("""INSERT INTO profiles(id,name,summary,scope,grants,created_by,changed_by) VALUES(%s,%s,'Mesmo acesso do papel antigo, em toda a fábrica.','fabrica',%s,'@instalação','@instalação')
            ON CONFLICT DO NOTHING""",(old_id(role),'Acesso anterior · '+role,Jsonb(old_grants(role))))


def custom(row):
    return Profile(row['id'],row['name'],row['scope'],row['summary'],'O que não está marcado na matriz.',{k:tuple(v) for k,v in row['grants'].items()},False,row['base'] or '',row['version'])


def find(c,ids):
    """Perfis pelos identificadores. Os próprios vêm do banco; arquivado ou desconhecido não concede nada."""
    own=[i for i in ids if i not in READY]
    rows={r['id']:custom(r) for r in c.execute('SELECT * FROM profiles WHERE id=ANY(%s) AND NOT archived',(own,))} if own else {}
    return {i:READY.get(i) or rows[i] for i in ids if i in READY or i in rows}


# ---------- Recurso da chamada em curso ----------
_now=ContextVar('forgeia_recurso',default=None)
def current():return _now.get()


class using:
    """Marca o recurso durante a chamada. As conferências internas dos módulos valem para ele, e não para a soma de tudo."""
    def __init__(s,r):s.r=r
    def __enter__(s):s.t=_now.set(s.r);return s.r
    def __exit__(s,*a):_now.reset(s.t)
