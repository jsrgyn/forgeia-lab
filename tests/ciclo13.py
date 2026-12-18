from ciclo import Client,tag
a,b=Client("Ana"),Client("Bia")
name="Setor "+tag()
def node(client,seed):
    return next(x["id"] for x in client.read()["nodes"] if x['seed']==seed)
def create(client,name,kind,parent,status=200):
    return client.do("create",status,name=name,kind=kind,parent=parent,owner="Ana" if client==a else "Bia").get("id")
one=create(a,name,"Setor",node(a,"default"))
two=create(b,name,"Setor",node(b,"default"))
assert one!=two
create(a,"Cruzado","Área",two,404)
a.do("move",404,id=one,parent=two)
a.do("preview",404,id=two)
a.post("admin/Boreal",{},403)
child=create(a,"Equipe técnica","Setor",one)
a.do("move",409,id=one,parent=child)
a.do("move",id=child,parent=node(a,"Técnico"))
a.do("edit",id=child,name="Revisão",owner="Rui")
for person in ("Lia","Rui"):
    for duty in ("Líder","Orquestrador"):
        a.do("link",id=child,owner=person,duty=duty,since="2026-01-01",scope="Leitura")
x,y=[create(a,n,"Equipe",child) for n in ("A","B")]
a.do("link",id=x,target=y,duty="Delegação",since="2026-01-01",scope="Triagem")
project=node(a,"legacy")
assert "D03" in a.do("preview",id=project)["pendências"]
a.do("archive",409,id=project)
a.do("archive",id=one)
Client("Lia").do("archive",403,id=x)
print("Setores homônimos, escopo, ciclos, mover, editar, vínculos, delegação, arquivo e pendências OK")
