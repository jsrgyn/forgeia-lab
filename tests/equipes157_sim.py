"""Etapa 157 · formato do arquivo, referência com linha, CrewAI e ida e volta entre fábricas, na simulação."""
import json,uuid
import evo,formato,equipes,roster,motor,escopos,profiles83
from catalog import connect,dict_row
import backlog
S=uuid.uuid4().hex[:4];go,no=caller(equipes.AREA);ag=lambda op,p='Aurora',who=None,**k:go(op,who or ('Ana' if p=='Aurora' else 'Bia'),p,'Pessoas e agentes',**k)
ok=lambda t:print('·',t,flush=True)
BOM=f"""versao: 1
nome: eq-{S}
titulo: Cadastro {S}
objetivo: Descrever e propor o cadastro
entradas:
  - nome: tema
    tipo: texto
agentes:
  - apelido: ana-{S}
    nome: Analista {S}
    profissao: Analista de requisitos
    papel: Analista de cadastro
    objetivo: Entender o pedido
    historia: |-
      Trabalha com cadastro há dez anos.
      Prefere regra curta, com exemplo.
    temperatura: 0.3
    voltas: 6
    ferramentas: []
  - apelido: caio-{S}
    nome: Programador {S}
    profissao: Programador
    delega: true
tarefas:
  - apelido: regras
    nome: Escrever regras
    descricao: Escreva as regras de {{tema}}
    agente: ana-{S}
    saida:
      tipo: json
      campos:
        - nome: regra
          tipo: texto
      itens:
        - texto: Traz a regra
          confere: regra
          regra: preenchido
          campo: regra
  - apelido: proposta
    nome: Propor mudança
    descricao: Proponha a mudança
    agente: caio-{S}
    contexto:
      - regras
    saida:
      itens:
        - texto: Cita a regra que atende
"""
# 1 · Conferir não grava; importar cria rascunho.
minha=lambda:[c for c in go()['sections'][0]['cards'] if S in c['title']];r=go('conferir',yaml=BOM);assert [d['campo'] for d in r['diferencas']].count('Agente novo')==2 and not r['igual'],r;assert not minha()
r=go('importar',yaml=BOM);E=r['id'];assert r['agentes_novos']==2 and r['situacao'].startswith('Rascunho')
P={x['name']:x for x in ag('list')['records']};A=P['Analista '+S];C=P['Programador '+S];assert A['status']==C['status']=='Rascunho' and A['goal']=='Entender o pedido' and A['settings']==dict(temperatura=.3,voltas=6) and '\n' in A['backstory'] and C['delegates'] and not A['delegates'];ok('Conferir não grava; importar cria dois agentes e a equipe como rascunho')
import base64
texto=lambda i,p='Aurora',who='Ana':base64.b64decode(go('exportar',who,p,id=i)['content']).decode()
t1=texto(E);assert go('conferir',yaml=t1,id=E)['igual'];no(409,'igual ao que já está gravado','importar',yaml=t1,id=E)
# 2 · A tela muda o arquivo e o arquivo muda a tela.
ag('edit',id=A['id'],goal='Escrever a regra certa');t2=texto(E);assert 'Escrever a regra certa' in t2 and t1!=t2
t3=t2.replace('voltas: 6','voltas: 8').replace('papel: Analista de cadastro','papel: Analista de clientes # troquei');r=go('conferir',yaml=t3,id=E);assert {(d['campo'],d['antes'],d['depois']) for d in r['diferencas']}=={('voltas','6','8'),('papel','Analista de cadastro','Analista de clientes')} and r['comentarios']==1 and 'não são guardados' in r['aviso'],r
r=go('importar',yaml=t3,id=E,base=1);assert r['versao']==2 and r['comentarios_perdidos']==1;x=next(x for x in ag('list')['records'] if x['id']==A['id']);assert x['role']=='Analista de clientes' and x['settings']==dict(temperatura=.3,voltas=8);no(409,'está na versão 2','importar',yaml=t2,id=E,base=1)
assert '-    voltas: 6' in go('comparar',id=E,de=1,ate=2)['diferenca'] or '+    voltas: 8' in go('comparar',id=E,de=1,ate=2)['diferenca'];ok('Tela e arquivo são o mesmo registro; comentário é avisado; versão antiga dá conflito')
# 3 · Outra fábrica: exportar, importar e exportar de novo dá o mesmo texto.
t=texto(E);r=go('importar','Bia','Boreal',yaml=t);assert texto(r['id'],'Boreal','Bia')==t
um=base64.b64decode(go('agente',id=A['id'])['content']).decode();r=go('importar','Bia','Boreal',yaml=um.replace('Analista '+S,'Outro '+S));z=texto(r['id'],'Boreal','Bia');assert z==um.replace('Analista '+S,'Outro '+S),(z,um);ok('Ida e volta entre fábricas gera o mesmo arquivo')
no(404,'','exportar','Bia','Boreal',id=E)
# 4 · Recusas, sempre com linha e motivo.
def ruim(text,linha,motivo):
    e=no(422,motivo,'conferir',yaml=text);assert f'Linha {linha}:' in e,(linha,e)
L=BOM.splitlines();at=lambda s:next(i for i,l in enumerate(L,1) if s in l)
ruim(BOM.replace('objetivo: Descrever','cor_da_casa: azul\nobjetivo: Descrever'),4,'não existe no formato')
ruim(BOM.replace(f'nome: Analista {S}',f'nome: !!python/object/apply:os.system [ls]'),at(f'nome: Analista {S}'),'etiqueta')
ruim('a: &a [x,x,x,x,x,x,x,x,x]\nb: &b [*a,*a,*a,*a,*a,*a,*a,*a,*a]\nc: &c [*b,*b,*b,*b,*b,*b,*b,*b,*b]\nd: [*c,*c,*c,*c,*c,*c,*c,*c]\n',1,'âncora')
ruim(BOM.replace('Entender o pedido','senha: laranja-falsa-123'),at('Entender o pedido'),'senha ou chave');ruim(BOM.replace('Entender o pedido','Use ${API_KEY}'),at('Entender o pedido'),'variável de ambiente')
ruim(BOM.replace('ferramentas: []','ferramentas:\n      - Martelo'),at('ferramentas: []'),'Martelo');ruim(BOM.replace('profissao: Programador','profissao: Mago'),at('profissao: Programador'),'Mago');ruim(BOM.replace('temperatura: 0.3','modelo: nada-1'),at('temperatura: 0.3'),'não está liberado')
ruim(BOM.replace(f'agente: caio-{S}','agente: joana'),at(f'agente: caio-{S}'),'não está na equipe');ruim(BOM.replace('      - regras','      - nada'),at('    contexto:'),'não existe nesta equipe');ruim(BOM.replace('versao: 1','versao: 1\nversao: 1'),2,'repetido');ruim(BOM.replace('{tema}','{outra}'),at('Escreva as regras'),'não está em “entradas”')
ruim(BOM.replace('Cita a regra que atende','Um bom relatório'),at('Cita a regra que atende'),'não dá para conferir');ruim(BOM.replace(f'    agente: ana-{S}',f'    agente: ana-{S}\n    depende:\n      - proposta'),at('apelido: regras'),'em círculo');ruim(BOM.replace('temperatura: 0.3','temperatura: 9'),at('temperatura: 0.3'),'de 0 a 2');ruim('nome: [a',1,'não é um YAML válido')
ruim(BOM.replace(f'    agente: ana-{S}','    agente: gerente'),at(f'    agente: ana-{S}'),'modo hierárquico');ruim(BOM.replace('titulo: Cadastro','processo: hierarquico\ntitulo: Cadastro'),3,'quem é o gerente');ok('Vinte arquivos recusados com linha e motivo')
# 5 · Projeto no formato do CrewAI, escrito para este teste.
CA=f"""researcher_{S}:
  role: >
    {{topic}} Senior Researcher
  goal: >
    Find recent facts about {{topic}}
  backstory: >
    You are a careful researcher who always checks the source.
  llm: openai/gpt-4o
  max_iter: 12
  max_execution_time: 90
  allow_delegation: false
  verbose: true
  reasoning: true
writer_{S}:
  role: Writer
  goal: Write the report
  backstory: You write short texts.
  tools:
    - SerperDevTool
"""
CT=f"""research_task:
  description: >
    Research {{topic}} thoroughly
  expected_output: >
    A list with 10 bullet points about {{topic}}.
  agent: researcher_{S}
report_task:
  description: Expand each topic into a section
  expected_output: A nice report
  agent: writer_{S}
  context:
    - research_task
  output_file: output/report.md
  human_input: true
  callback: my_module.notify
"""
r=go('crewai',agentes=CA,tarefas=CT,nome='Pesquisa '+S);F={f['campo'] for f in r['nao_traduzido']};assert {f'researcher_{S}.llm',f'researcher_{S}.reasoning',f'researcher_{S}.max_execution_time',f'writer_{S}.tools','report_task.callback','report_task.output_file','report_task.expected_output'}<=F and all(f['linha']>0 for f in r['nao_traduzido']),F
y=r['texto'];assert all(k in y for k in ('voltas: 12','minutos: 2','verboso: true','tipo: arquivo','arquivo: report.md','- nome: topic','faz: aprovar')),y
i=go('importar',yaml=y);assert i['agentes_novos']==2 and texto(i['id'])==y;no(422,'não está em agents.yaml','crewai',agentes=CA,tarefas=CT.replace('agent: writer','agent: ghost'));ok(f'Projeto CrewAI importado, com {len(F)} pontos não traduzidos na lista')
# 6 · Quem só consulta não grava; agente de exemplo continua no cadastro.
no(403,'','importar','Davi',yaml=BOM.replace('eq-'+S,'eq2-'+S));L=ag('list')['records'];from_=__import__('sementes').base;assert {a[0] for a in from_.AGENTS}<={x['name'] for x in L} and len([x for x in L if x['status']=='Ativo'])>=20 and all(x['delegates'] is False for x in L if x['name'] in {a[0] for a in from_.AGENTS})
# 7 · Persona e papel não se repetem no pedido; a tela mostra parte e origem.
def dentro(fn):
    with connect() as db:c=db.cursor(row_factory=dict_row);backlog.context(c,'Aurora','Ana');return fn(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'])
def persona(c,org):
    s=profiles83.state(c,'Aurora');p=next(k for k,x in s['profile'].items() if x['type']=='Personalidade' and x['state']=='Ativo' and profiles83.effective(s,k)['methodology']);return p,profiles83.effective(s,p)['methodology']
pid,obj=dentro(persona);ag('edit',id=A['id'],persona=pid,goal='',role='',backstory='');v=ag('instrucao',id=A['id']);T='\n'.join(p['texto'] for p in v['partes']);assert obj in T and 'Persona: ' in T
ag('edit',id=A['id'],goal='Objetivo próprio '+S,role='Papel próprio '+S,backstory='História própria');v=ag('instrucao',id=A['id']);T='\n'.join(p['texto'] for p in v['partes']);assert obj not in T and T.count('Objetivo próprio')==1 and 'Persona: ' not in T and {p['parte'] for p in v['partes']}>={'Regras da plataforma','Regras da fábrica','Papel e persona','Tarefa','Memória'};d=ag('ver',id=A['id'])['origem_persona'];assert [k['campo'] for k in d if k['mudou']]==['Papel','Objetivo','História'],d;ok('Papel e persona sem repetição; diferença e instrução final visíveis')
# 8 · O que pede novo exercício: papel e temperatura sim; apresentação não.
r0=dict(roster.DEFAULTS,name='x',function='QA',level='Executor',intro='');base=roster.material(r0);assert roster.material(dict(r0,intro='oi'))==base and all(roster.material(dict(r0,**k))!=base for k in (dict(role='a'),dict(goal='a'),dict(engine='m'),dict(tools=['t']),dict(settings=dict(temperatura=1)),dict(delegates=True)));ok('Papel, objetivo, modelo, ferramenta e temperatura mudam a versão; apresentação não')
print('equipes157_sim OK')
