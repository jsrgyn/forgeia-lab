"""Segue o manual de instalação como está escrito, em instância descartável: tira os comandos dos blocos `sh` e os roda, trocando só a porta e a pasta.
Uso: . ./engine.sh; python3 -B tests/manual142.py homologacao|producao <instância vazia criada com sh instancia criar>
     . ./engine.sh; python3 -B tests/manual142.py simulacao      (usa a simulação de testes; não apaga nada)"""
import json,os,re,signal,ssl,subprocess,sys,time,urllib.request
from apoio123 import *
modo=sys.argv[1];ok=lambda t:print('·',t,flush=True);inicio=time.time();GUIAS={'simulacao.md':'SUBIR-SIMULADO.md','homologacao.md':'SUBIR-HOMOLOGACAO.md','producao.md':'SUBIR-PRODUCAO.md'}
def blocos(arquivo,titulo):
    """Comandos de uma seção, do título até o próximo do mesmo nível ou acima."""
    texto=(ROOT/GUIAS.get(arquivo,'docs/instalacao/'+arquivo)).read_text();m=re.search(r'^(#+) '+re.escape(titulo)+r'$',texto,re.M);assert m,(arquivo,titulo)
    resto=texto[m.end():];fim=re.search(r'^#{1,%d} '%len(m[1]),resto,re.M);parte=resto[:fim.start()] if fim else resto
    achou=[re.sub(r'^ {3}','',b,flags=re.M) for b in re.findall(r'^ *```sh\n(.*?)^ *```',parte,re.S|re.M)];assert achou,(arquivo,titulo,'sem comando');return achou
if modo=='simulacao':
    t=None;env={k:v for k,v in os.environ.items() if not k.startswith('FORGEIA_')};porta='4232';troca=lambda b:b
else:
    t=Instance(sys.argv[2]);assert t.env==dict(homologacao='staging',producao='production')[modo] and t.sql('select count(*) from people')=='0','use uma instância vazia do ambiente certo'
    porta=(ROOT/'.local/share/33/instancias'/t.name/'porta').read_text();env=dict(t.clean_env(),FORGEIA_INSTANCIA=t.name)
    # A instância usa os mesmos programas do ambiente; mudam a porta, a pasta e o nome.
    def troca(b):return b.replace('4233' if modo=='homologacao' else '4234',porta).replace('.local/share/33/'+t.env,'.local/share/33/instancias/'+t.name).replace('REF',ref or 'REF')
ref=None;portal=None
def roda(b,resposta=None,pergunta='',erro=False):
    """Um terminal de verdade, limpo, na raiz."""
    b=troca(b);code,out=typed(env,['-ec',b],resposta,pergunta);assert erro or not code,(b,out[-900:]);return out
def abre(b):
    global portal
    if portal:os.killpg(portal.pid,signal.SIGTERM);portal.wait()
    portal=subprocess.Popen(['sh','-ec',troca(b)],env=env,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True);time.sleep(2)
def saudavel(out,*nomes):
    for n in nomes:assert re.search(rf'-{n}-1\b.*\(healthy\)',out),(n,out[-900:])
def pagina(caminho):
    c=ssl.create_default_context();c.check_hostname=False;c.verify_mode=ssl.CERT_NONE;esquema='http' if modo=='simulacao' else 'https'
    with urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=c)).open(f'{esquema}://127.0.0.1:{porta}{caminho}',timeout=20) as r:return r.status,r.read().decode()
def convida(b):
    out=roda(b);m=re.search(r'Convite:\s+(\S+)',out);assert m and f':{porta}/primeiro-acesso' in out,out[-500:];return m[1]
def dono(convite,login):
    r=t.post('account/primeiro',dict(convite=convite,nome='Marta Reis',email=login+'@example.invalid',login=login,senha='Barco azul no cais',confirma='Barco azul no cais'));return r
try:
    if modo=='simulacao':
        b=blocos('simulacao.md','Subir pela primeira vez')[0].replace('sh lab32 prepare\n','');saudavel(roda(b),'db','api','worker','web','data48','mcp60','office66','tools67');ok('validate, up e health: oito serviços saudáveis')
        abrir=blocos('simulacao.md','Abrir')
        if subprocess.run(['curl','--noproxy','*','-fsS',f'http://127.0.0.1:{porta}/api/readiness'],capture_output=True).returncode:abre(abrir[0])
        assert '"ready":true' in roda(abrir[1]);assert 'ForgeIA' in pagina('/')[1];ok('Portal aberto e readiness certo')
        roda(blocos('simulacao.md','Atualizar')[0]);ok('Atualizar, como escrito')
    else:
        doc=modo+'.md';subir=blocos(doc,'2. Subir' if modo=='homologacao' else '4. Subir')
        saudavel(roda(f'export FORGEIA_ENV={t.env}\n'+subir[0]),'db','api','worker','web');ok('validate, up e health')
        ab=blocos(doc,'3. Abrir o portal') if modo=='homologacao' else subir[1:];abre(ab[0]);assert '"ready":true' in roda(ab[1]);ok('Portal aberto e conferido com o certificado')
        k=convida(blocos(doc,'5. Gerar o convite' if modo=='homologacao' else '5. Primeiro acesso')[0]);r=dono(k,'marta');assert r[0]==200,r;assert dono(k,'outra')[0]==403;ok('Convite único criou o dono; o segundo uso foi recusado')
        assert 'já tem dono' in roda(blocos(doc,'5. Gerar o convite' if modo=='homologacao' else '5. Primeiro acesso')[0],erro=True)
        antes=t.sql("select login||email from people")
        if modo=='producao':
            c=blocos(doc,'3. Copiar antes de alterar')[0];linhas=c.splitlines();out=roda('\n'.join(linhas[:2]));ref=re.search(r'"ref": "(\d{19})"',out)[1];out=roda('\n'.join([linhas[0],*linhas[2:]]));assert 'Restauração verificada' in out;ok('Cópia feita, conferida e restaurada')
            roda('FORGEIA_ENV=production sh lab32 up && FORGEIA_ENV=production sh lab32 health');abre(ab[0]);assert t.sql("select login||email from people")==antes;ok('Atualização manteve o dono')
            code,out=typed(dict(env,FORGEIA_ENV='production'),['-ec','sh lab32 up --zerar']);assert code and 'nunca é apagada' in out;ok('--zerar recusado em produção')
        else:
            out=roda(blocos(doc,'Atualizar mantendo os cadastros')[0]);ref=re.search(r'"ref": "(\d{19})"',out)[1];saudavel(out,'db','api','worker','web');roda('export FORGEIA_ENV=staging\nsh recovery38 test REF')
            abre(ab[0]);assert t.sql("select login||email from people")==antes and t.post('account/entrar',dict(quem='marta',senha='Barco azul no cais'))[0]==200;ok('Manter: atualizada com os comandos do manual, com a mesma conta e a mesma senha')
            z=blocos('manter-ou-zerar.md','Zerar, passo a passo')[0];assert 'Nada foi apagado' in roda(z,'não','digite ZERAR HOMOLOGACAO:',erro=True) and t.sql("select login||email from people")==antes;ok('Zerar sem confirmar: nada mudou')
            out=roda(z,'ZERAR HOMOLOGACAO','digite ZERAR HOMOLOGACAO:');ref=re.search(r'Cópia da base anterior: (\d{19})',out)[1]
            assert t.sql('select (select count(*) from people)+(select count(*) from projects)')=='0';abre(ab[0]);assert t.post('account/entrar',dict(quem='marta',senha='Barco azul no cais'))[0]!=200
            k2=convida('FORGEIA_ENV=staging sh lab32 convite');assert k2!=k and dono(k,'marta')[0]==403 and dono(k2,'marta')[0]==200;ok('Zerar: base vazia, convite antigo e senha antiga sem valor, convite novo criou outro dono')
            assert 'Restauração verificada' in roda(blocos('manter-ou-zerar.md','Recuperar o que foi apagado')[0]);ok('A cópia da base apagada foi restaurada em separado')
        roda(f'FORGEIA_ENV={t.env} sh lab32 stop');roda(f'FORGEIA_ENV={t.env} sh lab32 up');assert t.sql('select count(*) from people')=='1';ok('Parar e subir de novo mantém os dados')
finally:
    if portal:os.killpg(portal.pid,signal.SIGTERM)
print(f'manual142 {modo} OK · {round(time.time()-inicio)} s')
