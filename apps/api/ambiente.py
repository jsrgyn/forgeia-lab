"""Ambiente em execução e o que cada módulo oferece nele. Única tabela lida pela API, pelo menu e pelo worker.
Nenhum outro arquivo compara o nome do ambiente: pergunta aqui se o módulo está aberto ou se é ensaio."""
import os,socket,time
from dataclasses import dataclass

ENV=os.getenv('FORGEIA_ENV','simulation')
SIM,HOM,PROD='simulation','staging','production'
NAMES={SIM:'Simulação',HOM:'Homologação',PROD:'Produção'}
ALL=(SIM,HOM,PROD)
# Serviços à parte, alcançados só por este arquivo de canal. Só o de saída tem rede externa, e ele não existe na simulação.
SERVICES={
    'documentos':('/office/service.sock','O serviço de documentos não está no ar neste ambiente.','Prepare a imagem com sh prepare66 e suba o ambiente de novo com sh lab32 up.'),
    'ferramentas':('/tools/service.sock','O serviço de ferramentas técnicas não está no ar neste ambiente.','Prepare a imagem com sh prepare67 e suba o ambiente de novo com sh lab32 up.'),
    'navegador':('/navegador/service.sock','O navegador dos agentes não está no ar neste ambiente.','Prepare a imagem com sh prepare67 e suba o ambiente de novo com sh lab32 up. Ele precisa de 450 MB livres.'),
    'montagem':('/montagem/service.sock','O serviço de montagem de mídia não está no ar.','Suba o ambiente de novo com sh lab32 up.'),
    'saida':('/saida/service.sock','O serviço de saída não está no ar. Nenhum pedido sai para provedores.','Suba o ambiente de novo com sh lab32 up. O restante da plataforma continua funcionando.'),
}


@dataclass(frozen=True)
class Module:
    envs:tuple=ALL
    service:str=''
    reason:str=''
    needs:str=''


def _exercise(what):
    return Module((SIM,),'',f'Este kit é um exercício com {what} e só existe na simulação.','Cadastre agentes, habilidades e bases de conhecimento próprios para o trabalho real.')
def _generator(what):
    return Module((SIM,),'',f'{what} usa um gerador simulado, que não produz resultado real.','É preciso conectar um modelo autorizado, com controle de saída de rede.')
def _contract(what,needs):return Module((SIM,),'',what+' conversa só com um servidor de contrato local, que existe para ensaio.',needs)
def _channel(what):
    return Module((SIM,HOM),'',what+' usa um canal interceptado local, que não entrega nada fora do laboratório.','É preciso autorizar um canal real, com controle de saída de rede.')


FREE=Module()
MODULES={
    # Essenciais: funcionam nos três ambientes.
    **{k:FREE for k in ('Estrutura','Pessoas e acesso','Pessoas e agentes','Configuração por escopo','Biblioteca','Skills','Avaliação de skills','Biblioteca editorial','Memórias',
        'Conhecimento · RAG','Conhecimento e RAG','Transferência de conhecimento','Biblioteca de arquivos','Personalidades e especializações',
        'Personas e kits','Biblioteca de personas','Orquestração','Designer','Execução durável','Coordenação','Fábrica de Software','Fábrica ao vivo','Nova unidade',
        'IA · Conexões','IA · Modelos e perfis','IA · Políticas de seleção','IA · Local','Portabilidade','Recuperação','Runtimes e formatos',
        'QA e evidências','Design e UX','Suporte e logs','Entrada de incidentes','Clientes da API','Notificações',
        'Biblioteca SQL','Central de atendimento','Segurança e operação','Engenharia e tecnologias','Produto e planejamento','Integração e entrega contínuas','Pipelines',
        'Ambientes temporários','Central de qualidade','Segurança e privacidade','Proteções dos agentes','Artefatos e versões','Infraestrutura','Publicações','Incidentes e problemas',
        'Prazos, serviços e mudanças','Observabilidade de IA','Avaliações de IA','Engenharia de prompts','Comparação e roteamento','Memória e provas','Grafo de conhecimento',
        'Impacto no ERP','Conversas','Agentes externos (A2A)','Custos e orçamento','Métricas e capacidade','Relatórios e painéis','Portal do solicitante','Catálogo de recursos',
        'Governança e emergência','Trilha de registros','Produção de mídia','Equipes de agentes','Fluxos','Trabalho dos setores','Ferramentas dos agentes','Kits de trabalho','Sistemas externos')},
    # Cadastro e revisão funcionam; a chamada externa continua barrada pela rede sem saída.
    'Integrações · Google Workspace':FREE,
    # Dependem de um serviço à parte.
    'Documentos locais':Module(service='documentos'),
    'Ferramentas técnicas':Module(service='ferramentas'),
    # Exercícios prontos.
    'Kit de Marketing':_exercise('marca e contatos inventados'),'Kit de Design':_exercise('marca e páginas inventadas'),
    'Kit de Social & Conteúdo':_exercise('publicações e métricas inventadas'),'Kit de Programação':_exercise('um pedido e um projeto inventados'),
    'Kit de Vendas':_exercise('clientes e propostas inventados'),'Kit de Dados':_exercise('tabelas inventadas'),'Kit de Finanças':_exercise('lançamentos inventados'),
    'Kit de Operações':_exercise('ocorrências inventadas'),'Kit Jurídico':_exercise('contratos inventados'),'Kit de Direção':_exercise('indicadores inventados'),
    # Geradores simulados.
    'Gateway de IA':_generator('O gateway'),'Revisão de texto':_generator('A revisão de texto'),'Estúdio de imagem':_generator('O estúdio de imagem'),
    'Vídeo local':_generator('O vídeo local'),'Áudio local':_generator('O áudio local'),
    # Servidores de contrato e base de exemplo.
    'Central de APIs':_contract('O ensaio de APIs','Cadastre a API em Sistemas externos.'),
    'Central MCP':_contract('A Central MCP','Cadastre o servidor em Sistemas externos.'),
    'Central de integrações':_contract('A Central de integrações','Cadastre o sistema em Sistemas externos.'),
    'Serviços e Git':_contract('Serviços e Git','É preciso autorizar o serviço de origem e o controle de saída de rede.'),
    'Bancos de dados':Module((SIM,),'','Este módulo consulta uma base de exemplo, que só existe na simulação.','Cadastre o banco em Sistemas externos, com uma conta que só lê.'),
    'Analistas e BI':Module((SIM,),'','Este módulo analisa uma base de exemplo, que só existe na simulação.','Use Relatórios e painéis para os dados desta fábrica. Uma base própria exige réplica somente leitura.'),
    'Programação':Module((SIM,),'','Este módulo mostra a evidência do agente de código sobre um repositório de exemplo, que só existe na simulação.','É preciso autorizar um repositório e um executor isolado.'),
    # Canais interceptados e troca entre simulação e homologação.
    'Webhooks de saída':_channel('O envio de webhooks'),'E-mail':_channel('O e-mail'),
    'Interoperabilidade':Module((SIM,HOM),'','A troca de pacotes de ensaio vai da simulação para a homologação e não chega à produção.','Use Portabilidade para levar configuração aprovada.'),
}
# Operações de ensaio dos módulos abertos: fora da simulação não aparecem nem respondem.
TRIALS={('Ambientes temporários','expire'),('Publicações','traffic'),('Integração e entrega contínuas','fixture'),
    ('Integração e entrega contínuas','sign'),('Comparação e roteamento','outage'),('Observabilidade de IA','collector'),('Sistemas externos','ensaio'),('Incidentes e problemas','sign_event'),
    ('Incidentes e problemas','simulate'),('Suporte e logs','inject'),('Suporte e logs','otlp'),('IA · Conexões','ensaio'),('Conhecimento · RAG','provider'),
    ('Personalidades e especializações','evaluate'),('IA · Modelos e perfis','compare'),('IA · Modelos e perfis','check')}
# Campos de ensaio: relógio adiantado, falha provocada e afins.
FIELDS={'ahead','clock','fault','simulate','interrupt'}
# Endereços dos servidores de contrato: fora da simulação o formulário vem com o campo vazio.
CONTRACTS=('contrato local','coletor local')
ONLY_TRIAL='Operação de ensaio: só existe na simulação'


def trial():
    """Verdadeiro só onde valem exemplo, falha provocada, relógio controlado e servidor de contrato."""
    return ENV==SIM
def receiving():
    """Homologação: destino dos pacotes de ensaio vindos da simulação."""
    return ENV==HOM
def scheme():return 'http' if trial() else 'https'


def up(service,seen={}):
    """O arquivo de canal pode sobrar depois que o serviço para: só vale se alguém atende. Resposta guardada por 10 s."""
    at,ok=seen.get(service,(0,False))
    if time.monotonic()<at:return ok
    ok=False
    try:
        with socket.socket(socket.AF_UNIX) as sock:
            sock.settimeout(.5);sock.connect(SERVICES[service][0]);ok=True
            sock.sendall(b'{}\n')
            try:sock.recv(4096)
            except TimeoutError:pass   # ocupado com outro pedido, mas no ar
    except OSError:pass
    seen[service]=(time.monotonic()+10,ok)
    return ok


def describe(area):
    """Situação de um módulo: aberto ou não, motivo e o que falta."""
    m=MODULES.get(area)
    if m is None:return dict(open=False,reason='Módulo inexistente',needs='')
    if ENV not in m.envs:return dict(open=False,reason=m.reason,needs=m.needs)
    if m.service and not up(m.service):
        _,reason,needs=SERVICES[m.service]
        return dict(open=False,reason=reason,needs=needs)
    return dict(open=True,reason='',needs='')


def closed(area):
    """Motivo e pré-requisito em uma frase, ou vazio quando o módulo está aberto."""
    d=describe(area) if area in MODULES else None
    return '' if d is None or d['open'] else f"{d['reason']} {d['needs']}".strip()


def gate(area):
    """Recusa a operação do módulo fechado com o motivo. Vale também para chamadas entre módulos."""
    from catalog import require
    why=closed(area)
    require(not why,409,why)


def only_trial(message=ONLY_TRIAL):
    from catalog import require
    require(trial(),403,message)


def screen(area,op,args):
    """Recusa operação ou campo de ensaio fora da simulação, antes de o módulo receber o pedido."""
    if trial():return
    if (area,op) in TRIALS or FIELDS&{k for k,v in args.items() if v not in ('',None,0,False)}:only_trial()


def clean(area,view):
    """Tira da tela descrita pelo servidor os botões e campos de ensaio."""
    if trial():return view
    def walk(v):
        if isinstance(v,list):return [walk(x) for x in v if not hidden(x)]
        if isinstance(v,dict):return {k:'' if k=='value' and isinstance(x,str) and x.startswith(CONTRACTS) else walk(x) for k,x in v.items()}
        return v
    def hidden(v):return isinstance(v,dict) and ('op' in v and (area,v['op']) in TRIALS or 'type' in v and v.get('name') in FIELDS)
    return walk(view)


def modules():
    """Tabela para o menu: só o que está fechado aqui, com motivo e pré-requisito."""
    found={k:describe(k) for k in MODULES}
    return {k:dict(reason=d['reason'],needs=d['needs']) for k,d in found.items() if not d['open']}
