"""Fábricas e pessoas fictícias. As migrações iniciais leem daqui a carga de exemplo."""
import json
from pathlib import Path

FACTORIES=['Aurora','Boreal']
MODULE='Clientes'
# fábrica, autor do catálogo, revisor do catálogo, nome do cliente de exemplo
CATALOG=[('Aurora','Ana','Carla','Lua Azul'),('Boreal','Eva','Bruno','Sol Verde')]
MEMBERS=[('Aurora','Ana','Produto'),('Aurora','Lia','Autoria'),('Aurora','Rui','Engenharia'),('Aurora','Carla','QA'),('Aurora','Davi','Operações'),
    ('Boreal','Eva','Autoria'),('Boreal','Bruno','Engenharia'),('Boreal','Bia','Produto'),('Boreal','Ivo','QA'),('Boreal','Teo','Operações')]
# Endereços de entrada antigos começavam por uma letra. Continuam válidos para quem já os cadastrou.
INBOX={'a':('Aurora','Lia'),'b':('Boreal','Eva')}
# Agentes fictícios presentes desde o início: nome, função, prioridade e nível, quando não é executor.
PROGRAMMER='João'
AGENTS=[(PROGRAMMER,'Programador',10),('Maria','Analista',10),('Rosa','Programador',1),('Caio','Analista',1),('Olga','Líder técnico',1,'Orquestrador')]
# Processo de exemplo já ativo, com a pessoa que responde por cada etapa.
PROCESS='Entrega de exemplo'
AGENT_OWNER={'Aurora':'Ana','Boreal':'Bia'}


def documents(project,name):
    return {
        'global': {'formato':'JSON','nivel':'obrigatória'},
        'sistema': {'formato':'XML','nivel':'preferência','sistema':project},
        'modulo': {'limite':120,'nivel':'obrigatória'},
        'metamodelo': {**json.loads((Path(__file__).parent/'mysql.json').read_text()),'exemplo':{'C001':name}},
        'fisico': {'relacoes':['cliente.id → endereco.cliente_id']},
        'codigo': {'regras':['Validar o código antes de consultar']}
    }
