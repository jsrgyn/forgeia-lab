"""Catálogo de falhas e pausa de provedor.
Toda falha que chega a uma pessoa sai daqui, com a causa, o que a plataforma faz e o que a pessoa pode fazer. Repetição sempre tem limite.
Provedor que falha seguidas vezes é suspenso por um tempo e volta por um pedido de teste."""
import time
from datetime import datetime,timezone
from fastapi import HTTPException
import connections,conversa,evo
from catalog import digest

SEGUIDAS,PAUSA,MAXIMA=5,300,3600   # falhas seguidas; primeira pausa e a maior, em segundos
CONTA=('indisponivel','tempo')     # recusa de chave, saldo e conteúdo não dizem que o provedor caiu
DONO='Quem cadastrou a conexão';PEDIU='Quem pediu o trabalho';SALDO='Quem responde pelo teto'
QUEM=dict(credencial=DONO,permissao=DONO,saldo=DONO,modelo=DONO)
def _provedor(k,v):return dict(causa=v[1],repete='Até 3 vezes, com espera crescente' if v[3] else 'Não',espera='O trabalho espera e volta sozinho' if k in ('limite','indisponivel','tempo','suspenso') else 'O trabalho espera a correção' if k in ('credencial','permissao','saldo','modelo') else 'O trabalho para com o que já produziu',avisa=QUEM.get(k,PEDIU),saida=v[2])
CATALOGO={**{k:_provedor(k,v) for k,v in conversa.ERROS.items()},
    'sem_modelo':dict(causa='Não há modelo liberado que possa atender este trabalho.',repete='Não',espera='O trabalho espera e volta sozinho',avisa=PEDIU,saida='Libere um modelo em IA · Conexões ou mude a política de seleção.'),
    'teto':dict(causa='O teto de gasto do mês foi atingido.',repete='Não',espera='O trabalho espera a correção',avisa=SALDO,saida='Aumente o teto em Custos ou espere o próximo mês.'),
    'ocupado':dict(causa='O modelo deste Mac está atendendo outro pedido.',repete='Sim, quando a vez chegar',espera='O trabalho espera e volta sozinho',avisa=PEDIU,saida='Nada a fazer. Se demorar, confira o programa que serve o modelo.'),
    'limite_trabalho':dict(causa='O trabalho chegou a um dos limites: voltas, ferramentas, tokens, tempo ou gasto.',repete='Não',espera='O trabalho para com o que já produziu',avisa=PEDIU,saida='Leia o que já foi produzido. Divida a demanda ou aumente o limite do agente e use Reprocessar.'),
    'protecao':dict(causa='Uma regra de proteção segurou a entrega.',repete='Uma correção, quando a regra permite',espera='O trabalho para ou espera conferência',avisa=PEDIU,saida='Veja a regra nos Passos do agente. Corrija a fonte ou a demanda e use Reprocessar.'),
    'posse':dict(causa='O executor parou no meio do trabalho.',repete='Até 3 vezes, do ponto em que parou',espera='O trabalho volta à fila',avisa=PEDIU,saida='Se as tentativas acabarem, use Reprocessar.'),
    'alterado':dict(causa='As regras ou a demanda mudaram durante o trabalho.',repete='Até 3 vezes',espera='O trabalho volta à fila',avisa=PEDIU,saida='Abra a versão atual da demanda e peça o trabalho de novo.'),
    'grande':dict(causa='O texto da demanda é maior do que o trabalho aceita.',repete='Não',espera='O trabalho para',avisa=PEDIU,saida='Reduza o objetivo da demanda e peça de novo.'),
    'banco':dict(causa='O banco de dados demorou ou recusou a gravação.',repete='Até 3 vezes, com espera crescente',espera='O trabalho volta à fila',avisa=PEDIU,saida='Se continuar, procure quem administra a instalação.'),
    'interno':dict(causa='A plataforma falhou neste trabalho.',repete='Até 3 vezes, com espera crescente',espera='O trabalho volta à fila',avisa=PEDIU,saida='Se continuar, procure quem administra a instalação e informe o código.')}
def tipo(e):
    """A que falha do catálogo um erro inesperado corresponde."""
    n,t=type(e).__name__,str(e)
    if t=='Pacote alterado':return 'alterado'
    if t=='Contexto excessivo':return 'grande'
    if type(e).__module__.startswith('psycopg'):return 'banco'
    return 'interno'
def frase(k,codigo=''):
    f=CATALOGO[k];return f"{f['causa']} {f['saida']}"+(f' Código: {codigo}.' if codigo else '')
def inesperada(e,onde):
    """Frase para a pessoa. O tipo do erro vai só para o registro do serviço, ligado pelo código. Nunca o texto do erro, que pode ter conteúdo."""
    # Recusa da própria plataforma já traz a frase escrita para a pessoa.
    if isinstance(e,HTTPException) and e.status_code<500 and isinstance(e.detail,str):return e.detail.rstrip('.')+'. Corrija o motivo e use Reprocessar.'
    k=tipo(e);code=digest([onde,type(e).__name__])[:8].upper();print('Falha inesperada:',code,type(e).__name__,flush=True);return frase(k,code if k in ('interno','banco') else '')


# ---------- Pausa do provedor ----------
def estado(x,item):return x.alguns('pausa',[item],connections.AREA).get(item)
def suspensa(x,r,provando=False,comeca=False):
    """Motivo de a conexão estar em pausa, ou vazio. `comeca`: este pedido é o teste que decide se ela volta."""
    s=None if provando or connections.local(r) else estado(x,r['id'])
    if not s or s['n']<SEGUIDAS:return ''
    now=time.time();hora=evo.hora(datetime.fromtimestamp(s['ate'],timezone.utc).isoformat())
    if now<s['ate']:return f"Conexão em pausa até {hora}: o provedor falhou {s['n']} vezes seguidas. Depois disso, um pedido de teste decide se ela volta."
    if s.get('teste') and now-s['teste']<connections.limite(r,'tempo')+30:return 'Conexão em teste depois de uma pausa. Os outros pedidos esperam o resultado.'
    if comeca:x.save('pausa',dict(s,teste=now),'testar depois da pausa',connections.AREA)
    return ''
def anota(project,actor,r,kind=''):
    """Conta falhas seguidas. Resposta boa zera; a quinta falha abre a pausa, e cada teste que falha dobra a espera."""
    if connections.local(r):return
    if kind and kind not in CONTA:return
    def go(x):
        s=estado(x,r['id']) or dict(id=r['id'],n=0,pausa=0,ate=0)
        if not kind:
            if s['n']:x.save('pausa',dict(s,n=0,pausa=0,ate=0,teste=0),'voltar da pausa' if s['n']>=SEGUIDAS else 'provedor respondeu',connections.AREA)
            return
        n=s['n']+1;p=min(MAXIMA,s['pausa']*2 or PAUSA) if n>=SEGUIDAS else 0;x.save('pausa',dict(s,n=n,pausa=p,ate=time.time()+p if p else 0,teste=0),'pausar conexão' if p else 'contar falha',connections.AREA)
    evo.within(project,actor,connections.AREA,go)
