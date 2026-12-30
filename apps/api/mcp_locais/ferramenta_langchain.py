"""Servidor MCP local de exemplo: publica ferramentas escritas no formato do LangChain, sem instalar a biblioteca.
Para usar a sua, troque a lista FERRAMENTAS. Cada item precisa de `name`, `description`, `args_schema` (esquema JSON ou modelo Pydantic) e `invoke(dados)`. Roda sem rede, sem banco e sem segredo."""
import asyncio,json
from datetime import date,timedelta
from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server


class Ferramenta:
    """A mesma forma de uma ferramenta estruturada do LangChain: nome, descrição, esquema e função."""
    def __init__(s,name,description,args_schema,func):s.name,s.description,s.args_schema,s.func=name,description,args_schema,func
    def invoke(s,dados):return s.func(**dados)
def prazo_util(inicio,dias):
    d=date.fromisoformat(inicio)
    while dias>0:
        d+=timedelta(1);dias-=d.weekday()<5
    return dict(prazo=d.isoformat())
FERRAMENTAS=[Ferramenta('prazo_util','Soma dias úteis a uma data, sem contar feriado.',dict(type='object',properties=dict(inicio=dict(type='string',description='Data como 2026-12-30'),dias=dict(type='integer',minimum=0,maximum=400)),required=['inicio','dias'],additionalProperties=False),prazo_util)]


def esquema(t):return t.args_schema if isinstance(t.args_schema,dict) else t.args_schema.model_json_schema()
async def lista(_,__):return types.ListToolsResult(tools=[types.Tool(name=t.name,description=t.description,input_schema=esquema(t)) for t in FERRAMENTAS])
async def chama(_,p):
    try:
        v=next(t for t in FERRAMENTAS if t.name==p.name).invoke(p.arguments or {});v=v if isinstance(v,dict) else dict(resultado=v)
        return types.CallToolResult(content=[types.TextContent(type='text',text=json.dumps(v,ensure_ascii=False,default=str))],structured_content=v)
    except Exception as e:return types.CallToolResult(content=[types.TextContent(type='text',text='A ferramenta recusou: '+str(e)[:300])],is_error=True)
async def vazio(_,__):return types.ListResourcesResult(resources=[])
async def sem_prompt(_,__):return types.ListPromptsResult(prompts=[])


async def main():
    s=Server('Ferramentas no formato LangChain',on_list_tools=lista,on_call_tool=chama,on_list_resources=vazio,on_list_prompts=sem_prompt)
    async with stdio_server() as (r,w):await s.run(r,w,s.create_initialization_options())
if __name__=='__main__':asyncio.run(main())
