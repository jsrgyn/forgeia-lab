"""Cria em Aurora um processo de QA ativo para a tela da etapa 115. Dados inventados."""
import os,designer
go,no=caller(designer.AREA);name='Fluxo de QA '+os.environ['TAG'];r=go('simulate',name=name,nodes=[dict(id='a',kind='Triagem',owner='Carla',event='Receber entrega'),dict(id='b',kind='Decisão',owner='Carla',after=['a'],event='Conferir evidência')]);go('publish',id=r['id']);go('activate',id=r['id']);print(name)
