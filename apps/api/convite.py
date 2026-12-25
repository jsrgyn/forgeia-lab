"""Convite único da instância. O comando `sh lab32 convite` chama este arquivo dentro da API; a tela só consome."""
import hashlib,json,secrets,sys
from catalog import connect,dict_row,require
from db import target
import people

HOURS,TRIES=24,10
# Errado, vencido, trocado, esgotado ou já usado: a mesma frase, para não revelar qual foi.
REFUSED='Convite inválido ou vencido. Confira o código ou peça outro a quem instalou a plataforma.'


def digest(code):
    """O destino entra no resumo: o convite de uma instância não vale em outra, nem em cópia restaurada fora dela."""
    return hashlib.sha256(f'convite/{target}/{code}'.encode()).hexdigest()


def owned(c):
    """Contexto da instância. Verdadeiro quando já existe dono."""
    people.system(c)
    return bool(c.execute('SELECT 1 FROM people WHERE owner LIMIT 1').fetchone())


def create(c):
    c.execute("SELECT pg_advisory_xact_lock(hashtext('convite'))")
    require(not owned(c),409,'Esta base já tem dono. Não há segundo convite')
    old=c.execute("UPDATE invites SET state='trocado' WHERE state='vigente'").rowcount
    code='-'.join(secrets.token_hex(4) for _ in range(6))
    row=c.execute("INSERT INTO invites(digest,expires) VALUES(%s,now()+make_interval(hours=>%s)) RETURNING id,expires",(digest(code),HOURS)).fetchone()
    log(c,'@instalação','convite',None,dict(convite=row['id'],trocou=bool(old)))
    return dict(convite=code,trocou=bool(old),horas=HOURS)


def valid(c,code):
    """Confere sem consumir. Erro conta na tentativa do convite vigente; quem chama confirma a transação."""
    people.system(c)
    code=code.strip().lower() if isinstance(code,str) else ''
    row=c.execute("SELECT id,digest,expires>clock_timestamp() live FROM invites WHERE state='vigente' FOR UPDATE").fetchone()
    if row and row['live'] and len(code)<200 and secrets.compare_digest(row['digest'],digest(code)):return row['id']
    if row:c.execute("UPDATE invites SET tries=tries+1,state=CASE WHEN tries+1>=%s THEN 'esgotado' ELSE state END WHERE id=%s",(TRIES,row['id']))
    return None


def log(c,actor,action,subject=None,info=None):
    from psycopg.types.json import Jsonb
    c.execute('INSERT INTO instance_log(actor,subject,action,info) VALUES(%s,%s,%s,%s)',(actor,subject,action,Jsonb(info or {})))


if __name__=='__main__':
    import os
    from fastapi import HTTPException
    if os.getenv('FORGEIA_ENV') not in ('staging','production'):sys.exit('A simulação não usa convite')
    try:
        with connect() as db:made=create(db.cursor(row_factory=dict_row))
    except HTTPException as error:sys.exit(error.detail)
    print(json.dumps(made))
