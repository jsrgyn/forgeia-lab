"""Catálogo de profissões. A profissão diz quem o agente é; o tipo de execução diz que trabalho a fila entrega a ele.
As da plataforma vêm daqui; o administrador acrescenta as da casa. Uma profissão sugere, nunca concede."""
from uuid import uuid4
from catalog import require
from agents import SPECIALTIES
import listas

AREA='Profissões'
# id → nome, tipo de execução, nível comum, o que faz.
BASE={k:dict(id=k,nome=n,funcao=f,nivel=l,sobre=s,origem='Plataforma',ativa=True,persona='',habilidades=[],ferramentas=[]) for k,n,f,l,s in (
    ('analista-requisitos','Analista de requisitos','Analista','Executor','Entende o pedido, pergunta o que falta e escreve regras com exemplo de aceite.'),
    ('arquiteto-software','Arquiteto de software','Arquiteto','Executor','Compara alternativas e recomenda a que menos muda o que já existe.'),
    ('lider-tecnico','Líder técnico','Líder técnico','Líder','Divide o trabalho em tarefas e confere o que a equipe entrega.'),
    ('orquestrador','Orquestrador de equipe','Líder técnico','Orquestrador','Distribui o trabalho entre os agentes do setor e recebe o que eles entregam.'),
    ('programador','Programador','Programador','Executor','Propõe a mudança de código e os testes que a comprovam.'),
    ('testador','Testador de software','QA','Executor','Prepara casos de teste independentes de quem programou.'),
    ('redator-tecnico','Redator técnico','Documentador','Executor','Escreve manuais, treinamentos e notas de versão.'),
    ('analista-implantacao','Analista de implantação','Implantação','Executor','Prepara o roteiro de implantação e confere o pacote.'),
    ('atendente-suporte','Atendente de suporte','Suporte','Executor','Organiza o sintoma e indica o que comparar.'),
    ('curador-conhecimento','Curador de conhecimento','Conhecimento','Executor','Propõe mudanças nas regras a partir do que foi aprendido.'),
    ('designer','Designer','Designer','Executor','Prepara peças e protótipos.'),
    ('pesquisador-ux','Pesquisador de experiência','Pesquisa UX','Executor','Investiga como as pessoas usam o produto.'),
    ('designer-interface','Designer de interface','UI','Executor','Desenha telas e componentes.'),
    ('especialista-acessibilidade','Especialista em acessibilidade','Acessibilidade','Executor','Confere se todas as pessoas conseguem usar o produto.'),
    ('analista-dados','Analista de dados','Analista de dados','Executor','Responde perguntas com números e mostra a fonte.'),
    ('revisor-dados','Revisor de dados','Revisor de dados','Executor','Confere os números de outra pessoa.'),
    ('dba','Administrador de banco de dados','DBA','Executor','Revisa consultas, índices e modelos, somente para leitura.'),
    ('desenvolvedor-react','Desenvolvedor React','Programador','Executor','Faz páginas em React, com testes e verificação antes de entregar. Não aprova o próprio trabalho nem publica.'),
    ('desenvolvedor-react-native','Desenvolvedor React Native','Programador','Executor','Faz aplicativos em React Native, só com componentes nativos. Não gera instalador nem publica em loja.'),
    ('revisor-interface-web','Revisor de interface web','QA','Executor','Confere código, acesso, testes e evidência de páginas React. A decisão continua com uma pessoa.'),
    ('revisor-aplicativo-movel','Revisor de aplicativo móvel','QA','Executor','Confere aplicativos React Native e registra o que ainda depende de aparelho, SDK ou conta.'),
    ('ilustrador','Ilustrador','Designer','Executor','Gera e edita imagens com o modelo conectado, dentro das regras de direito e de pessoa real.'),
    ('diretor-video','Diretor de vídeo','Designer','Executor','Gera cenas em movimento com o modelo conectado. Todo vídeo pede confirmação de custo.'),
    ('locutor','Locutor','Designer','Executor','Gera a narração com uma voz do catálogo do provedor. Não clona voz.'),
    ('editor-video','Editor de vídeo','Designer','Executor','Junta cenas, narração e legenda neste computador, com o selo de conteúdo gerado por IA.'),
    ('revisor-marca','Revisor de marca','QA','Executor','Confere a peça pronta contra as regras da marca. A decisão continua com uma pessoa.'))}
# Profissão de mídia → o que a conexão dela precisa saber fazer. Sem isso, o agente não ativa.
MIDIA={'ilustrador':'imagem','diretor-video':'video','locutor':'fala'}


def all_(c):
    out=dict(BASE)
    for r in c.execute("SELECT info->'item' i FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY seq",(AREA,)):out[r['i']['id']]=r['i']
    return out
def default(function,level='Executor'):
    """Profissão de um cadastro antigo, que só dizia o tipo de execução."""
    same=[p for p in BASE.values() if p['funcao']==function];return (next((p for p in same if p['nivel']==level),None) or (same or [dict(id='')])[0])['id']


def manage(c,org,project,actor,op,a,log):
    import access,library,profiles83,skills
    row=access.row(c,project,actor);all_ones=all_(c)
    if op=='profissoes':
        used={}
        import roster
        for r in roster.roster(c,org,project).values():used[r['profession']]=used.get(r['profession'],0)+1
        rows=[dict(p,situacao='Em uso' if p['ativa'] else 'Fora de uso',agentes=used.get(p['id'],0)) for p in all_ones.values()]
        p=listas.Pedido(a,dict(nome='nome',funcao='funcao',agentes='agentes'),dict(origem=('Plataforma','Desta fábrica'),funcao=tuple(SPECIALTIES),situacao=('Em uso','Fora de uso'),id=None),'nome');same=lambda k:lambda x,v:x[k]==v
        return dict(listas.recorte(p,rows,'id',dict(nome='nome',funcao='funcao',agentes='agentes'),('nome','sobre','funcao'),{k:same(k) for k in ('origem','funcao','situacao','id')}),administra=bool(row['admin']))
    require(row['admin'],403,'Só um administrador muda o catálogo de profissões')
    if op=='profissao-situacao':
        x=all_ones.get(str(a.get('id')));require(x and x['origem']!='Plataforma',409,'As profissões da plataforma não mudam. Crie uma da casa');x=dict(x,ativa=a.get('ativa') is True)
    else:
        require(set(a)<={'id','nome','funcao','nivel','sobre','persona','habilidades','ferramentas'} and all(isinstance(a.get(k,''),str) for k in ('id','nome','funcao','nivel','sobre','persona')) and all(isinstance(a.get(k,[]),list) and len(a.get(k,[]))<=20 for k in ('habilidades','ferramentas')),422,'Verifique os campos')
        bad={};key=a.get('id') or '';name=' '.join(a.get('nome','').split());old=all_ones.get(key)
        require(not key or old and old['origem']!='Plataforma',409,'As profissões da plataforma não mudam. Crie uma da casa')
        if not 2<=len(name)<=60:bad['nome']='Use de 2 a 60 caracteres'
        elif any(p['nome'].casefold()==name.casefold() and p['id']!=key for p in all_ones.values()):bad['nome']='Já existe uma profissão com este nome'
        if a.get('funcao') not in SPECIALTIES:bad['funcao']='Escolha um tipo de execução'
        if a.get('nivel') not in ('Executor','Líder','Orquestrador'):bad['nivel']='Escolha um nível'
        if not 10<=len(a.get('sobre','').strip())<=300:bad['sobre']='Escreva de 10 a 300 caracteres'
        S={r['info']['item']['id'] for r in c.execute("SELECT info FROM admin_log WHERE area=%s AND info ? 'item'",(skills.AREA,))};T=library.items(c);P=profiles83.state(c,project)['profile']
        if set(a.get('habilidades',[]))-S:bad['habilidades']='Escolha habilidades da lista'
        if set(a.get('ferramentas',[]))-set(T):bad['ferramentas']='Escolha ferramentas da lista'
        if a.get('persona') and a['persona'] not in P:bad['persona']='Escolha uma persona da lista'
        if bad:listas.wrong(**bad)
        x=dict(id=key or 'casa-'+uuid4().hex[:10],nome=name,funcao=a['funcao'],nivel=a['nivel'],sobre=a['sobre'].strip(),origem='Desta fábrica',ativa=old['ativa'] if old else True,persona=a.get('persona',''),habilidades=a.get('habilidades',[]),ferramentas=a.get('ferramentas',[]))
    log(c,org,actor,AREA,op,dict(item=x));return dict(id=x['id'])
