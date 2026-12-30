"""Situação dos serviços. Sem perfil de operação, só diz se a plataforma está no ar."""
import platform,socket
from datetime import datetime,timezone
from importlib.metadata import version
from zoneinfo import ZoneInfo
from fastapi import HTTPException,Request
import access,ambiente,catalog,people,sessao
from catalog import router,connect,dict_row
from db import psycopg

# Segundos sem batida para considerar o worker parado.
LATE=30
UP='Suba o ambiente de novo com sh lab32 up. Os cadastros são mantidos.'


def now():return datetime.now(timezone.utc).isoformat()
def item(key,name,about,ok,version='',main=True,fix='',when=None):
    return dict(chave=key,nome=name,sobre=about,principal=main,situacao='Operacional' if ok else 'Indisponível',versao=version,quando=when or now(),fazer='' if ok else fix)


def core(c):
    """Banco e worker, com a hora da última batida."""
    row=c.execute("SELECT beat,beat>now()-make_interval(secs=>%s) ok,current_setting('server_version') v,(SELECT version_num FROM alembic_version) scheme FROM heartbeat WHERE singleton",(LATE,)).fetchone()
    return row or dict(beat=None,ok=False,v='',scheme='')


def reaches(host,port):
    try:
        with socket.create_connection((host,port),.5):return True
    except OSError:return False


def allowed(c,request):
    """O detalhe técnico é de quem cuida: administrador, operador e suporte. Lido sem a trava da fábrica, para não esperar por ninguém."""
    row=sessao.find(c,request.cookies.get(catalog.cookie_name),False)
    if not row or not row['project'] or row['must_change']:return False
    try:people.enter(c,row['project'],row['person'])
    except HTTPException:return False
    who=c.execute("""SELECT a.person,a.roles,a.scopes,a.blocked,a.generation,(u.owner OR u.admin) AND u.status='Ativo' admin
        FROM principals a JOIN people u ON u.person=a.person WHERE a.person=%s""",(row['person'],)).fetchone()
    if not who or who['blocked'] or who['generation']!=row['generation']:return False
    who.update(unit='Unidade padrão',sector='',project=row['project'])
    return bool(who['admin'] or 'Editar' in access.effective(c,who,resource='atendimento'))


def optional():
    """Serviços à parte que este ambiente deveria ter."""
    out=[]
    for key,(_,reason,needs) in ambiente.SERVICES.items():
        if key=='saida' and ambiente.trial():continue
        name={'documentos':'Documentos','ferramentas':'Ferramentas técnicas','saida':'Saída de rede','montagem':'Montagem de mídia','navegador':'Navegador dos agentes'}[key]
        out.append(item(key,name,{'documentos':'Gera e confere documentos, planilhas e apresentações.','ferramentas':'Verifica código em ambiente isolado.','montagem':'Confere e junta imagens, áudios e vídeos.','navegador':'Abre páginas permitidas para os agentes, sem guardar perfil.','saida':'Leva pedidos só aos destinos cadastrados em Conexões e guarda as chaves cifradas.'}[key],ambiente.up(key),main=False,fix=reason+' '+needs))
    if ambiente.trial():
        out.append(item('exemplo','Base de exemplo','Banco de leitura usado nas consultas de demonstração.',reaches('data48',5432),main=False,fix=UP))
    return out


@router.post('/status/ver')
def status(request:Request):
    catalog.guard(request);detail=False;row=None
    try:
        with connect() as db:
            c=db.cursor(row_factory=dict_row);row=core(c)
        with connect() as db:detail=allowed(db.cursor(row_factory=dict_row),request)
    except (psycopg.Error,ValueError,OSError):pass
    good=bool(row and row['ok']);out=dict(situacao='operacional' if good else 'indisponivel',quando=now())
    if not detail:return out
    beat=row['beat'].isoformat() if row['beat'] else None
    services=[item('api','Servidor da plataforma','Recebe os pedidos das telas e das integrações.',True,f"FastAPI {version('fastapi')} · Python {platform.python_version()}"),
        item('banco','Banco de dados','Guarda cadastros, decisões e registros.',True,f"PostgreSQL {row['v'].split()[0]} · esquema {row['scheme']}"),
        item('worker','Executor de trabalhos','Executa o trabalho dos agentes e as rotinas automáticas.',row['ok'],'Mesma versão do servidor da plataforma',
            fix='Os agentes ficam parados e a fila espera. '+UP+(' Última batida: '+row['beat'].astimezone(ZoneInfo('America/Sao_Paulo')).strftime('%d/%m/%Y %H:%M:%S')+'.' if beat else ' O executor nunca respondeu.')),
        *optional()]
    return dict(out,servicos=services,avisos=sum(s['situacao']!='Operacional' and not s['principal'] for s in services))
