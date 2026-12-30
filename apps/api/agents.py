from typing import Literal
from pydantic import BaseModel, Field, ConfigDict
from backlog import Ticket
import ambiente

# Setor → agente líder e função humana responsável. A pessoa sai do cadastro da fábrica.
TEAMS={
    'Produto': ('Íris','Produto'),
    'Engenharia': ('Atlas','Engenharia'),
    'Qualidade': ('Lume','QA'),
    'Operações': ('Nexo','Operações'),
    'Suporte': ('Eco','Operações')
}
SPECIALTIES={'Analista':'Produto','Arquiteto':'Engenharia','Líder técnico':'Engenharia',
             'Programador':'Engenharia','QA':'Qualidade','Documentador':'Produto',
             'Implantação':'Operações','Suporte':'Suporte','Conhecimento':'Engenharia',
             'Designer':'Produto','Pesquisa UX':'Produto','UI':'Produto','Acessibilidade':'Qualidade',
             'Analista de dados':'Produto','Revisor de dados':'Qualidade','DBA':'Engenharia'}

class Strict(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)

class Source(Strict):
    id:int
    version:int
    hash:str=Field(pattern='^[a-f0-9]{64}$')
    approval:int
    body:dict

class Frozen(Strict):
    documentos:dict[str,Source]=Field(min_length=6)
    regras:dict
    revisao_humana:int|None

class Demand(Strict):
    projeto:str
    codigo:str
    versao:int
    hash:str=Field(pattern='^[a-f0-9]{64}$')

class Contract(Strict):
    demanda:Demand
    entrada:Ticket
    contexto:Frozen
    especialidade:str
    setor:str
    lider:str
    responsavel:str
    saida:dict
    incertezas:list[str]
    evidencias:list[str]=Field(min_length=1)
    duracao_ms:int=Field(ge=0)
    erro:str|None
    # Só no trabalho que nasce de uma tarefa de equipe: o que entregar e como conferir.
    tarefa:dict|None=Field(default=None,exclude_if=lambda v:v is None)

def simulate(payload):
    job=Contract.model_validate(payload)
    kind=job.especialidade
    if SPECIALTIES[kind]!=job.setor or TEAMS[job.setor][0]!=job.lider or not job.responsavel:
        raise ValueError('Setor inconsistente')
    t=job.entrada
    if kind=='Analista':
        if not t.regras.strip():
            question=f'Qual regra define o resultado de “{t.objetivo}”? Informe os campos e um exemplo de aceite.'
            job.incertezas=[question]
            job.saida={'pergunta':question}
        else:
            job.saida={'entrevista':{'Quem usa?':t.perfis,'Qual problema?':t.problema,
                        'Qual fluxo?':t.fluxo,'Como validar?':t.regras},'objetivo':t.objetivo}
    elif kind=='Arquiteto':
        metadata=job.contexto.documentos['metamodelo'].body
        exists=any(a['nome']=='situacao' for e in metadata['entidades'] for a in e['atributos'])
        job.saida={'alternativas':['Configuração · conferir domínio e atributos existentes',
            'Extensão · adicionar atributo e filtro ao Help','Código próprio · somente se a extensão não cobrir o aceite'],
            'recomendação':'Configuração' if exists else 'Extensão', 'objetivo':t.objetivo}
        job.incertezas=['Confirmar suporte de configuração no metamodelo simulado.']
    elif kind=='Líder técnico':
        job.saida={'tarefas':[f'Mapear {t.fluxo}',f'Implementar {t.objetivo}',f'Testar {t.regras}']}
    elif kind=='Programador':
        job.saida={'proposta':f'Ajustar {t.fluxo} para respeitar {t.regras}', 'aplicada':False}
    elif kind=='QA':
        # Oráculo independente dos resultados do programador.
        examples=[('C001','Ativo'),('C002','Inativo')]
        if ambiente.trial() and job.demanda.codigo in ('D01','D02'):
            cases=[]
            for value in ['Ativo','Inativo','Todos'] if job.demanda.codigo=='D01' else ['Ativo']:
                expected={'Ativo':['C001'],'Inativo':['C002'],'Todos':['C001','C002']}[value]
                actual=[i for i,status in examples if job.demanda.codigo=='D02' or value in (status,'Todos')]
                cases.append(dict(filtro=value,esperado=expected,obtido=actual,passou=expected==actual))
            job.saida={'casos':cases,'criterio':t.regras}
        else:
            job.saida={'criterio':t.regras,'casos':[]}
            job.incertezas=['Falta exemplo independente de entrada e saída.']
    elif kind=='Documentador':
        job.saida={'manual':t.fluxo,'treinamento':f'Com {t.perfis}, reproduza o fluxo e valide {t.regras}',
                   'notas':f'{job.demanda.codigo} · {t.objetivo}'}
    elif kind=='Implantação':
        job.saida={'manifesto':job.demanda.model_dump(),'passos':['Conferir hash','Solicitar validação final',
                    'Aguardar autorização humana semanal'],'implantado':False}
    elif kind=='Suporte':
        job.saida={'sintoma':t.problema,'diagnostico':f'Comparar {t.fluxo} com {t.regras}',
                   'correcao_automatica':False}
    elif kind=='Conhecimento':
        if not job.contexto.revisao_humana:
            raise ValueError('Sem revisão humana')
        job.saida={'proposta_DNA':t.regras,'situacao':'Exige revisão e aprovação separada no catálogo'}
    return job
