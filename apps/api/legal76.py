"""Critérios internos para o exercício fictício. Nenhuma decisão jurídica automatizada."""
import uuid
from catalog import require
import area_kit,devkit68,skills68,documents66
AREA='Kit Jurídico'
LABEL='Apoio à revisão · contrato fictício · não constitui aconselhamento jurídico'
CHECK={'LGPD':'Finalidade e retenção conferidas','Publicidade':'Evidências das alegações revisadas','Acessibilidade':'Navegação por teclado conferida'}
RULES=[('ilimitada',4,5,'Exposição sem teto','Delimitar a responsabilidade no piloto.'),
       ('qualquer finalidade',3,5,'Uso de dados sem finalidade delimitada','Usar apenas dados sintéticos no piloto.'),
       ('sem aviso',3,4,'Mudanças imprevisíveis','Exigir aviso prévio de mudanças.')]
CLAUSES=['O objeto é um piloto de treinamento.','A responsabilidade é ilimitada.',
         'Os dados podem ser usados para qualquer finalidade.','O fornecedor pode alterar preços sem aviso.']
NDAS=[dict(id='A',months=6,exclusive=False),dict(id='B',months=36,exclusive=False),dict(id='C',months=12,exclusive=True)]


def review(lines):
    out=[]
    for i,text in enumerate(lines,1):
        rule=next((r for r in RULES if r[0] in text.lower()),None)
        _,prob,impact,why,suggestion=rule or ('',0,0,'Nenhum critério acionado',text)
        out.append(dict(number=i,text=text,probability=prob,impact=impact,score=prob*impact,reason=why,suggestion=suggestion))
    return out


def classify(x,limit):
    return 'vermelho' if x['exclusive'] else 'amarelo' if x['months']>limit else 'verde'


def pending(checked):return [k for k in CHECK if k not in checked]


def register(name,description,fn,examples):
    @skills68.handler(name+'76','Jurídico',description)
    def handler(x,p):return dict(result=fn(x))
    return devkit68.skill(name,name+'76',description,[dict(input=x,expect=dict(result=y)) for x,y in examples])


def revision(lines,field):return ' '.join(str(x['number'])+'. '+x[field] for x in lines)


SKILLS=[
 register('review-contract','Avaliar cláusulas do exercício por critérios versionados.',lambda x:review(x['lines']),
          [(dict(lines=CLAUSES),'#4'),(dict(lines=CLAUSES[:1]),'#1')]),
 register('triage-nda','Triar exclusividade e prazo de sigilo.',lambda x:classify(x,24),list(zip(NDAS,['verde','amarelo','vermelho']))),
 register('legal-risk-assessment','Calcular probabilidade vezes impacto.',lambda x:x['p']*x['i'],[(dict(p=4,i=5),20),(dict(p=3,i=4),12)]),
 register('compliance-check','Bloquear lançamento com qualquer controle pendente.',lambda x:pending(x['checked']),
          [(dict(checked=[]),'#3'),(dict(checked=list(CHECK)),'#0')]),
 register('docx','Preparar texto para revisão rastreada em Documentos locais.',lambda x:revision(review(x['lines']),'suggestion'),
          [(dict(lines=CLAUSES),'~Delimitar'),(dict(lines=CLAUSES[2:]),'~Exigir aviso')]),
 register('pdf','Preparar relatório PDF de apoio em Documentos locais.',lambda x:[LABEL]+x['lines'],
          [(dict(lines=CLAUSES),'#5'),(dict(lines=[]),'#1')])]
kit=area_kit.Kit('Jurídico','Dora','analista jurídica',SKILLS,
 [area_kit.tool('juridico76','Revisão fictícia e documentos 66',dict(limit='integer'),dict(stage='string'))])


kit.panel=AREA
def workflow(rows,actor,op,a,me):
    if op=='list':
        return dict(label=LABEL,controls=CHECK,cases=[{k:v for k,v in r.items() if k!='files'} for r in list(rows.values())[::-1][:500]])
    if op=='files':return rows[a['id']]['files']
    if op=='review':
        require(me.job=='Autoria',403,'Revisão pela autoria')
        limit=a.get('limit',24)
        require(type(limit)==int and 1<=limit<=60,422,'Limite de 1 a 60 meses')
        lines=review(CLAUSES)
        triage=[dict(n,colour=classify(n,limit)) for n in NDAS]
        doc=documents66.generate(dict(format='DOCX',title=LABEL,old=revision(lines,'text'),
            text=revision(lines,'suggestion')+' '+' '.join(f"{x['number']}. {x['reason']} ({x['score']}/25)." for x in lines),author=actor))
        report=[LABEL]+[f"{x['number']}. {x['reason']} ({x['score']}/25). {x['suggestion']}" for x in lines]
        pdf=documents66.generate(dict(format='REPORT_PDF',title='Matriz de riscos',lines=report))
        return dict(id=uuid.uuid4().hex[:12],limit=limit,lines=lines,ndas=triage,files=dict(DOCX=doc,PDF=pdf),version='1.0',
                    pending=pending([]),author=actor,stage='Bloqueado',approved=False,designated=me.holder('Produto'))
    d=rows.get(a.get('id'))
    require(d,404,'Revisão inexistente')
    require(not d['approved'],409,'Registro já aprovado')
    if op=='check':
        require(me.job=='QA',403,'Conferência por Qualidade')
        checked=a.get('checked')
        require(isinstance(checked,list) and all(k in CHECK for k in checked),422,'Controle inválido')
        missing=pending(checked)
        return dict(d,pending=missing,reviewer=actor,stage='Bloqueado' if missing else 'Aguardando aprovação')
    require(op=='approve' and actor==d['designated'],403,'Aprovação humana designada')
    require(not d['pending'] and d.get('reviewer') not in (None,actor),409,'Lançamento bloqueado por pendência')
    return dict(d,approved=True,approver=actor,stage='Aprovado em simulação',hashes={k:v['hash'] for k,v in d['files'].items()})


def manage(*args):return kit.manage(*args,workflow)
