"""Servidor MCP local de exemplo: converte medidas. Roda sem rede, sem banco e sem segredo, aberto e fechado a cada chamada."""
from mcp.server import MCPServer

servidor=MCPServer('Medidas')
FATOR=dict(cm=.01,m=1,km=1000,polegada=.0254,pe=.3048,milha=1609.344)


@servidor.tool(description='Converte um comprimento entre cm, m, km, polegada, pe e milha.')
def converter(valor:float,de:str,para:str)->dict:
    if de not in FATOR or para not in FATOR:raise ValueError('Use '+', '.join(FATOR))
    return dict(valor=round(valor*FATOR[de]/FATOR[para],6),unidade=para)


if __name__=='__main__':servidor.run(transport='stdio')
