"""Entrada da carga fictícia; os dados ficam em `sementes`. Recusa qualquer perfil que não seja a simulação."""
from sementes import only_simulation

if __name__=='__main__':only_simulation()
from sementes.demandas import *

if __name__=='__main__':
    with connect() as db:
        seed(db.cursor(row_factory=dict_row))
