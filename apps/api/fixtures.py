"""Entrada da carga fictícia; os dados ficam em `sementes`."""
from sementes.demandas import *

if __name__=='__main__':
    with connect() as db:
        seed(db.cursor(row_factory=dict_row))
