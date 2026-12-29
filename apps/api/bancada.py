"""Bancada: uma pergunta a um modelo liberado, com a resposta em partes na tela. Usa a mesma chamada dos agentes, com teto, termos, alcance e registro.
Fechar a tela ou escolher Parar encerra o pedido no provedor."""
import asyncio,json,threading
from fastapi import Request
from fastapi.responses import StreamingResponse
from typing import Literal
from pydantic import BaseModel,Field
import access,chamada,connections,conversa,evo,matriz,pessoal
from catalog import authorize,connect,dict_row,identity,require,router

VAGAS=threading.BoundedSemaphore(6)
SINAL=8   # segundos sem novidade até mandar um sinal de vida


class Pergunta(BaseModel,extra='forbid'):
    id:str=Field(max_length=40)
    modelo:str=Field(max_length=120)
    texto:str=Field(min_length=1,max_length=4000)
    instrucao:str=Field(default='',max_length=2000)
    esquema:str=Field(default='',max_length=1500)
    teto:int=Field(default=500,ge=16,le=4000)
    temperatura:float|None=Field(default=None,ge=0,le=2)
    chave:str=Field(pattern=r'^[A-Za-z0-9-]{8,40}$')
    classe:Literal['Pública','Interna','Pessoal','Sensível']='Interna'


def pedido(q):
    schema=None
    if q.esquema.strip():
        from jsonschema import Draft202012Validator
        from jsonschema.exceptions import SchemaError
        try:schema=json.loads(q.esquema);require(isinstance(schema,dict) and schema.get('type')=='object',422,'O formato precisa ser um esquema JSON do tipo object');Draft202012Validator.check_schema(schema)
        except (ValueError,SchemaError):require(False,422,'O formato não é um esquema JSON válido')
    return conversa.Pedido(q.modelo,q.instrucao,[dict(papel='pessoa',texto=q.texto)],esquema=schema,teto=q.teto,temperatura=q.temperatura,chave='bancada:'+q.chave)
def libera(project,q,request):
    """Sessão, permissão e modelo liberado. Teto, termos e alcance são conferidos na própria chamada."""
    require(access.extras(project),404);person=identity(request,project)
    with connect() as db:
        c=db.cursor(row_factory=dict_row);authorize(c,request,project,person,'Usar conexão',matriz.resource(connections.AREA))
        if q.id==pessoal.ID:return person,pedido(q)
        r=connections.get(c,q.id);require(any(m['model']==q.modelo for m in connections.models(c,r['id'])),404,'Libere o modelo antes de testar');require(connections.ficha(r)['capacidades']['texto'],409,'Este provedor não conversa por texto')
    return person,pedido(q)
@router.post('/bancada/{project}')
async def bancada(project:str,q:Pergunta,request:Request):
    person,p=await asyncio.to_thread(libera,project,q,request);require(VAGAS.acquire(blocking=False),429,'Há muitos testes ao mesmo tempo. Tente de novo em instantes')
    # A fila é do laço assíncrono: quando a pessoa sai, a espera termina na hora, mesmo com o provedor em silêncio.
    fila=asyncio.Queue();laco=asyncio.get_running_loop();parada=chamada.Parada();poe=lambda v:laco.call_soon_threadsafe(fila.put_nowait,v)
    def trabalha():
        try:
            a=chamada.chamar(project,person,q.id,p,dict(origem='tela') if q.id==pessoal.ID else {},q.classe,'bancada',mostra=lambda t:poe(dict(parte=t)),parada=parada);u=a['consumo']
            poe(dict(fim=True,texto=a['texto'],estruturado=a['estruturado'],parada=a['parada'],segundos=a['segundos'],tentativas=a['tentativas'],correcoes=a['correcoes'],consumo=u,custo=a['custo'],economia=a['economia'],avisos=a['avisos'],simulado=a['simulado']))
        except chamada.Cancelado:poe(dict(falha='Parado. O que já tinha sido usado foi lançado como estimado.'))
        except (chamada.Recusa,chamada.Ocupado) as e:poe(dict(falha=str(e)))
        except conversa.Falha as e:poe(dict(falha=e.texto,fazer=e.fazer,tentativas=e.tentativas,parcial=bool(e.parcial)))
        except Exception:
            poe(dict(falha='A plataforma não conseguiu concluir este teste. Tente de novo.'));raise
        finally:poe(None);VAGAS.release()
    threading.Thread(target=trabalha,daemon=True).start()
    async def corre():
        fechou=False
        try:
            while True:
                try:v=await asyncio.wait_for(fila.get(),SINAL)
                except TimeoutError:v=''
                if v is None:fechou=True;return
                yield ': espera\n\n' if v=='' else f'data: {json.dumps(v,ensure_ascii=False)}\n\n'
        finally:
            # Quem pediu foi embora: encerra no provedor, sem prender o servidor enquanto isso.
            if not fechou:threading.Thread(target=parada,daemon=True).start()
    return StreamingResponse(corre(),media_type='text/event-stream',headers={'Cache-Control':'no-store'})
