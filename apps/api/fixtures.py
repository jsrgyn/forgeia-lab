from backlog import Command,Ticket,execute,context,history,connect,dict_row

def ticket(problem,goal,rule,deps=None):
    return Ticket(problema=problem,objetivo=goal,perfis='Atendimento',fluxo='Abrir Clientes → '+goal,
                  regras=rule,referencias='Aurora / Clientes / C001 · Lua Azul',prioridade='Alta',
                  responsavel='Lia',dependencias=deps or [])

def seed(c):
    context(c,'Aurora','Lia')
    c.execute("SELECT pg_advisory_xact_lock(hashtext('fila:Aurora'))")
    existing=history(c)
    def create(code,content,steps):
        if code in existing:
            return
        actions=[('Lia','Cadastrar',content.problema)]+steps
        for i,(actor,action,evidence) in enumerate(actions):
            cmd=Command(action=action,code=code,expected=i,key=f'fixture-{code}-{i}',
                        content=None if i else content,reason=evidence,evidence='Simulação · '+evidence)
            execute(c,'Aurora',actor,cmd)
    create('D01',ticket('Help lista clientes inativos','Filtrar o Help por situação','Ativo exclui inativos. Todos preserva ambos.'),
        [('Lia','Especificar','C001 ativo aparece em Ativo. C002 inativo aparece apenas em Inativo ou Todos.')])
    create('D02',ticket('Exportação ignora filtro','Exportar CSV de clientes ativos','Somente registros ativos no CSV.'),
        [('Lia','Especificar','CSV deve conter C001 ativo e excluir C002 inativo.'),
         ('Ana','Aprovar','Critério de exclusão de C002 aceito.'),
         ('Lia','Planejar','Viável. Reusar filtro da lista e comparar CSV com a seleção.'),
         ('Rui','Aprovar','Plano cobre filtro e teste de comparação.'),
         ('Lia','Programar','Patch fictício EXP-02. Teste com C001 isolado passou.'),
         ('Rui','Aprovar','Revisão EXP-02 sem falha aparente. Enviar para integração.'),
         ('Lia','Integrar','Build LAB-02 gerou CSV com cabeçalho válido.'),
         ('Carla','Devolver','QA-02 reprovado. Esperado C001. CSV trouxe C001 e C002. Corrigir filtro.')])
    create('D03',ticket('Relatório sem origem validada','Gerar relatório do CSV','Usar somente CSV aprovado.',['D02']),[])
    create('D04',ticket('Critério de duplicidade indefinido','Identificar duplicatas',''),[])

if __name__=='__main__':
    with connect() as db:
        seed(db.cursor(row_factory=dict_row))
