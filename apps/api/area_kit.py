"""Fluxo comum de provisionamento e autorização dos kits por área."""
import access, devkit68, gateway61, kits57, skills68, video64
from types import SimpleNamespace
from catalog import require
import ambiente


def tool(name, description, inputs, outputs, external=False):
    def schema(fields):
        return dict(type='object', properties={k:dict(type=v) for k,v in fields.items()},
                    required=list(fields),additionalProperties=False)
    return dict(name=name, risk='efeito externo' if external else 'escrita local',
                executor='API (59)' if external else 'interno',input=schema(inputs),output=schema(outputs),
                scopes=['Usar conexão' if external else 'Executar'],limits=dict(calls_per_minute=10,timeout_s=60),
                cost='não contratado' if external else 'local, sem custo',origin=description,license='ForgeIA')


class Kit:
    def __init__(self,area,name,role,skills,tools,adapters=(),operator=None):
        self.operator=operator
        self.area,self.name,self.role=area,name,role
        self.panel='Kit de '+area
        self.kit=area+' · '+name
        self.agent=name+' agente'
        self.skills,self.tools,self.adapters=skills,tools,adapters

    def manage(self,c,org,project,person,cmd,version,log,workflow):
        access.check(c,project,person,'Ler')
        rows,audit=video64.records(c,project,self.panel)
        op,a=cmd.op,cmd.args
        args=(c,org,project,person)
        me=SimpleNamespace(job=access.job(project,person),holder=lambda function:access.responsible(project,function,person))
        if op=='list':
            operator=skills68.status(c,org,project,self.area,self.kit,self.operator+" agente") if self.operator else None
            return dict(version=version,audit=audit,operator=operator,status=skills68.status(c,org,project,self.area,self.kit,self.agent),
                        adapters=[t['name'] for t in self.adapters],**workflow(rows,person,op,a,me))
        ambiente.gate(self.area if self.area in ambiente.MODULES else 'Kit de '+self.area)
        require(cmd.expected==version,409,'Atualize o módulo')
        if op=='setup':
            access.check(c,project,person,'Editar')
            persona=dict(name=self.name,role=self.role,tone='direto e didático',responsibilities=self.skills[0]['instructions'],
                         limits='Somente dados fictícios, sem efeitos externos',excellence='Resultados verificáveis com evidências',
                         reviewer='Qualidade',human='Autoria')
            seed=skills68.seed(*args,self.area,persona,self.skills,self.tools,self.kit,log)
            if self.operator:
                other=dict(persona,name=self.operator,role="Verificação independente",area=self.area,human='QA',reviewer=self.name)
                seed["operator"]=skills68.upsert(*args,"persona",other,log)["id"]
            for t in self.adapters:
                skills68.upsert(*args,'tool',t,log)
            return seed
        if op=='agents':
            access.check(c,project,person,'Estrutura')
            operator=skills68.ensure_agent(*args,self.operator+" agente","QA",'QA',log) if self.operator else None
            return dict(operator=operator,agent=skills68.ensure_agent(*args,self.agent,'Documentador','Autoria',log))
        if op=='evaluate':
            sk=kits57.state(c,project)['items']['skill'].get(a.get('id'))
            require(sk and sk['area']==self.area,404,'Habilidade não encontrada')
            return skills68.record(*args,sk,log)
        if op=="files":require(a.get("id") in rows,404,"Entrega inexistente")
        for t in self.tools:
            devkit68.authorize(c,org,project,self.agent,t['name'])
        require(access.jobs(project).get(person) in ('Autoria','Produto','QA','Operações'),403,'Perfil sem autorização')
        result=workflow(rows,person,op,a,me)
        if op=='files':return result
        item=dict(result,project=project,env=gateway61.ENV,actor=person)
        log(c,org,person,self.panel,op,item)
        return item
