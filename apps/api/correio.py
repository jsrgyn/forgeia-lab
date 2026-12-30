"""E-mail pelo serviço de saída: envio por SMTP e leitura por IMAP, sempre com TLS e certificado conferido pelo nome. Roda só no serviço de saída.
Devolve a situação como um código de HTTP, para quem chama tratar todo canal do mesmo jeito."""
import base64,imaplib,smtplib,ssl,time

CAIXA=20;CORPO=256*1024   # mensagens por leitura e tamanho de cada uma


def contexto():
    c=ssl.create_default_context();c.minimum_version=ssl.TLSVersion.TLSv1_2;return c
def abre(link,d,call,tls):return link(dict(d,esquema='https' if tls else 'http'),call)


class Smtp(smtplib.SMTP):
    """Usa a conexão já aberta no endereço conferido. A 465 já nasce cifrada; a 587 cifra antes de qualquer conta."""
    def __init__(s,link,d,call):s.link,s.d,s.call=link,d,call;super().__init__(d['nome'],d['porta'],local_hostname='forgeia.invalid',timeout=60)
    def _get_socket(s,host,port,timeout):k=abre(s.link,s.d,s.call,s.d['porta']==465);k.settimeout(timeout);return k
class Imap(imaplib.IMAP4):
    def __init__(s,link,d,call):s.link,s.d,s.call=link,d,call;super().__init__(d['nome'],d['porta'])
    def _create_socket(s,timeout):k=abre(s.link,s.d,s.call,True);k.settimeout(60);return k


def codigo(n):return 401 if n in (530,534,535) else 429 if n in (421,450,451,452) else 422 if 500<=n<600 else 502
def envia(link,d,conta,senha,m,call,saiu):
    """Todos os destinatários ou nenhum: um recusado cancela antes de o texto sair."""
    if any(not isinstance(e,str) or any(c in e for c in '\r\n<> ') for e in (m['de'],*m['para'])):return 422,dict(motivo='endereço inválido')
    try:c=Smtp(link,d,call)
    except smtplib.SMTPResponseException as e:return codigo(e.smtp_code),dict(etapa='começo')
    try:
        try:
            if d['porta']!=465:
                c.ehlo()
                if not c.has_extn('starttls'):return 502,dict(etapa='sem TLS')
                c.starttls(context=contexto());call.hold(c.sock)
            c.ehlo();c.login(conta,senha)
        except smtplib.SMTPAuthenticationError as e:return codigo(e.smtp_code),dict(etapa='conta')
        if m.get('so_conferir'):return 200,dict(conta=True)
        n,_=c.mail(m['de'])
        if n!=250:return codigo(n),dict(etapa='remetente')
        ruins=[]
        for p in m['para']:
            n,_=c.rcpt(p)
            if n not in (250,251):ruins.append((p,n))
        if ruins:c.rset();return codigo(ruins[0][1]),dict(etapa='destinatário',recusados=[p for p,_ in ruins])
        saiu();n,_=c.data(m['mensagem'].encode())
        return (200,dict(aceito=True)) if n==250 else (codigo(n),dict(etapa='texto'))
    except smtplib.SMTPResponseException as e:return codigo(e.smtp_code),dict(etapa='conversa')
    except smtplib.SMTPServerDisconnected:raise OSError from None
    except smtplib.SMTPException:return 502,dict(etapa='conversa')
    finally:
        try:c.sock and c.quit()
        except (OSError,smtplib.SMTPException):pass
def le(link,d,conta,senha,m,call):
    """Só leitura: a caixa é aberta sem marcar nada como lido. Traz o que chegou depois da última mensagem vista."""
    try:
        c=Imap(link,d,call)
        try:
            try:c.login(conta,senha)
            except imaplib.IMAP4.error:return 401,dict(etapa='conta')
            if c.select('INBOX',readonly=True)[0]!='OK':return 502,dict(etapa='caixa')
            val=(c.response('UIDVALIDITY')[1] or [b'0'])[0];val=int(val or 0);prox=(c.response('UIDNEXT')[1] or [None])[0];desde=m.get('desde')
            if m.get('validade')!=val or desde is None:
                # Primeira leitura, ou caixa recriada: começa daqui. O que já estava lá não entra.
                T=[int(u) for u in (c.uid('SEARCH',None,'ALL')[1][0] or b'').split()];return 200,dict(validade=val,ultimo=max([*T,int(prox or 1)-1,0]),mensagens=[])
            T=sorted(u for u in (int(u) for u in (c.uid('SEARCH',None,f'UID {desde+1}:*')[1][0] or b'').split()) if u>desde)[:CAIXA];out=[]
            for u in T:
                call.alive();r=c.uid('FETCH',str(u),f'(BODY.PEEK[]<0.{CORPO}>)')[1];raw=next((p[1] for p in r if isinstance(p,tuple)),None)
                if raw is not None:out.append(dict(uid=u,bruto=base64.b64encode(raw).decode(),cortada=len(raw)>=CORPO))
            return 200,dict(validade=val,ultimo=max(T,default=desde),mensagens=out)
        finally:
            try:c.logout()
            except (OSError,imaplib.IMAP4.error):pass
    except imaplib.IMAP4.abort:raise OSError from None
    except imaplib.IMAP4.error:return 502,dict(etapa='conversa')
def pelo_servico(link,d,caminho,key,m,call,saiu):
    conta,_,senha=key.partition(':')
    if caminho=='/enviar':return envia(link,d,conta,senha,m,call,saiu)
    if caminho=='/ler':return le(link,dict(d,**d['imap']),conta,senha,m,call)
    # Conferir prova as duas pontas sem mandar nada.
    n,v=envia(link,d,conta,senha,dict(de=conta,para=[],so_conferir=True),call,saiu)
    if n!=200:return n,dict(v,ponta='envio')
    n,v=le(link,dict(d,**d['imap']),conta,senha,{},call);return n,dict(v,ponta='leitura')
