"""Números da Visão geral no servidor: fuso da fábrica, janela, semana, médias, QA distinto, amostra vazia, responsável e defeitos."""
from datetime import datetime,timedelta,timezone
import painel
from backlog import Z

UTC0=datetime(2026,12,14,2,30,tzinfo=timezone.utc);FUSO=timezone(timedelta(hours=-3))
def quando(h):
    d=UTC0+timedelta(hours=h);return dict(t=d.timestamp(),dia=d.astimezone(FUSO).date().isoformat())
def seq(code,acoes):
    v=[dict(code=code,version=i+1,acao=a,papel='QA',estado=Z if a=='Publicar' else 'QA',origem=None,**quando(i)) for i,a in enumerate(acoes)]
    v[-1].update(regras='teste',dependencias=[]);return v
itens=dict(D11=seq('D11',['Criar','Devolver','Integrar','Devolver','Integrar','Aprovar','Publicar']),D12=seq('D12',['Criar','Aprovar']))
defeitos=[dict(code='D11',**quando(h)) for h in (7,8)]+[dict(code='OUTRA',**quando(7))]
def cartao(rotulo,itens=itens,**k):return next(c for c in painel.resumo(itens,defeitos,**k)[1] if c['rotulo']==rotulo)
assert itens['D11'][0]['dia']=='2026-12-13'
r=cartao('Retrabalho de QA');assert (r['valor'],r['n'],r['tipo'])==(.5,2,'parte'),r
assert cartao('Retrabalho de QA',ate='2026-12-13')['valor'] is None
assert cartao('Retrabalho de QA',de='2026-12-14',ate='2026-12-14')['valor']==.5
assert cartao('Criação até publicação')['valor']==6*3600 and cartao('Espera por aprovação')['valor']==2*3600
assert cartao('Semana de 14/12/2026')['valor']==1
r=cartao('Defeitos pós-versão');assert (r['valor'],r['n'])==(2,1),r
assert cartao('Com atividade')['valor']==2 and cartao('Na minha fila',minhas={'D12'})['valor']==1 and cartao('Com alertas')['valor']==1
assert cartao('Com atividade',itens={})['valor']==0 and cartao('Concluídas por semana',itens={})['valor'] is None
print('Fuso, janela, semana, médias, QA distinto, amostra vazia e defeitos OK')
