"""Lab-only TLS peer and clients. No user-supplied host, route or recipient."""
import base64,imaplib,json,poplib,smtplib,socket,ssl,tempfile,time,ipaddress
from datetime import datetime,timedelta,timezone
from email.message import EmailMessage
from email import policy
from functools import lru_cache
from http.client import HTTPSConnection
from socketserver import TCPServer,StreamRequestHandler
from threading import Thread
from cryptography import x509
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec
from catalog import require

HOST='127.0.0.1'
SINK='caixa@example.invalid'


@lru_cache(maxsize=1)
def contexts(hour):
    key=ec.generate_private_key(ec.SECP256R1())
    name=x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME,'forgeia.local')])
    now=datetime.now(timezone.utc)
    cert=(x509.CertificateBuilder().subject_name(name).issuer_name(name)
        .public_key(key.public_key()).serial_number(x509.random_serial_number())
        .not_valid_before(now-timedelta(minutes=1)).not_valid_after(now+timedelta(hours=2))
        .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address(HOST))]),False)
        .add_extension(x509.BasicConstraints(ca=True,path_length=None),True)
        .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(key.public_key()),False)
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()),False)
        .sign(key,hashes.SHA256()))
    pem=cert.public_bytes(serialization.Encoding.PEM)
    server=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    with tempfile.NamedTemporaryFile() as file:
        file.write(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,
                                     serialization.NoEncryption())+pem)
        file.flush()
        server.load_cert_chain(file.name)
    return server,ssl.create_default_context(cadata=pem.decode())


def sample():
    m=EmailMessage()
    m['Subject']='Falha sintética'
    m.set_content('Mensagem não confiável')
    m.add_attachment(b'Exemplo',maintype='application',subtype='octet-stream',filename='amostra.bin')
    return m.as_bytes(policy=policy.SMTP)


def received(raw):
    """Mensagem como a caixa local a recebeu (SMTP DATA sem o ponto de escape), só cabeçalhos selecionados e texto."""
    from email.parser import BytesParser
    raw=b'\n'.join(x[1:] if x.startswith(b'..') else x for x in raw.split(b'\n'))
    msg=BytesParser(policy=policy.default).parsebytes(raw)
    part=msg.get_body(('plain',)) if msg.is_multipart() else msg
    keep=('From','To','Subject','List-Unsubscribe','List-Unsubscribe-Post','X-ForgeIA-Contato','X-ForgeIA-Sequencia','X-ForgeIA-Rotulo')
    return dict(headers={k:str(msg[k]) for k in keep if msg[k] is not None},text=(part.get_content() if part else '')[:6000],bytes=len(raw))


def exchange(protocol,account,token,op,mail=None,invalid=False,inspect=False):
    tls,trust=contexts(int(time.time()//3600))
    if invalid:trust=ssl.create_default_context()
    user=account['sender']
    auth=f'user={user}\x01auth=Bearer {token}\x01\x01'
    encoded=base64.b64encode(auth.encode()).decode()
    sample_body=sample()
    captured=[]
    class Peer(StreamRequestHandler):
        def handle(self):
            self.connection.settimeout(2)
            def line(x):self.wfile.write(x.encode()+b'\r\n')
            def read():return self.rfile.readline(32768).decode().rstrip()
            allowed=time.time()<account['expires']
            if protocol=='Gmail':
                method,path,_=read().split()
                headers={}
                while (h:=read()):
                    k,v=h.split(':',1)
                    headers[k.lower()]=v.strip()
                ok=allowed and headers.get('authorization')=='Bearer '+token
                result={}
                if ok and method=='POST' and path=='/gmail/v1/users/me/messages/send':
                    captured.append(base64.urlsafe_b64decode(json.loads(self.rfile.read(int(headers['content-length'])))['raw']))
                    result=dict(id='sent')
                elif ok and path=='/gmail/v1/users/me/messages/local1?format=raw':
                    result=dict(id='local1',raw=base64.urlsafe_b64encode(sample_body).decode())
                elif ok and path=='/gmail/v1/users/me/profile':result=dict(emailAddress=user)
                elif ok and path=='/gmail/v1/users/me/messages?labelIds=INBOX':result=dict(messages=[dict(id='local1')])
                else:ok=False
                line('HTTP/1.0 200 OK' if ok else 'HTTP/1.0 401 Unauthorized')
                line('Content-Type: application/json')
                line('')
                line(json.dumps(result))
                return
            if protocol=='SMTP':line('220 local')
            elif protocol=='IMAP':line('* OK local')
            else:line('+OK local')
            authenticated=False
            while (cmd:=read()):
                if protocol=='SMTP':
                    if cmd.startswith('ehlo'):line('250-local\r\n250 AUTH XOAUTH2')
                    elif cmd.startswith('AUTH'):
                        authenticated=allowed and cmd=='AUTH XOAUTH2 '+encoded
                        line('235 OK' if authenticated else '535 denied')
                    elif cmd.lower()=='quit':line('221 bye');return
                    elif not authenticated:line('530 denied')
                    elif cmd.lower()=='data':
                        line('354 message')
                        body=b''
                        while (part:=self.rfile.readline(32768)) not in (b'.\r\n',b''):body+=part
                        captured.append(body)
                        line('250 OK')
                    else:line('250 OK')
                elif protocol=='IMAP':
                    tag,verb,*_=cmd.split()
                    if verb=='CAPABILITY':line('* CAPABILITY IMAP4rev1 AUTH=XOAUTH2')
                    elif verb=='AUTHENTICATE':
                        line('+ ')
                        authenticated=read()==encoded and allowed
                        if not authenticated:line(tag+' NO denied');continue
                    elif verb=='LOGOUT':line('* BYE bye');return
                    elif not authenticated:line(tag+' NO denied');continue
                    elif verb=='EXAMINE':line('* 1 EXISTS\r\n* OK [UIDVALIDITY 7] active')
                    elif 'SEARCH' in cmd:line('* SEARCH 1')
                    elif 'FETCH' in cmd:
                        line('* 1 FETCH (UID 1 BODY[] {'+str(len(sample_body))+'}')
                        self.wfile.write(sample_body)
                        line(')')
                    line(tag+' OK completed')
                elif cmd=='CAPA':line('+OK\r\nUIDL\r\nSASL XOAUTH2\r\n.')
                elif cmd.startswith('AUTH'):
                    authenticated=allowed and cmd=='AUTH XOAUTH2 '+encoded
                    line('+OK' if authenticated else '-ERR denied')
                elif cmd=='QUIT':line('+OK');return
                elif not authenticated:line('-ERR denied')
                elif cmd=='UIDL':line('+OK\r\n1 local1\r\n.')
                elif cmd=='RETR 1':
                    line('+OK')
                    self.wfile.write(sample_body)
                    line('.')
                else:line('-ERR unsupported')

    def gmail(method,path,data=None):
        conn=HTTPSConnection(HOST,port,timeout=2,context=trust)
        try:
            conn.request(method,'/gmail/v1/users/me/'+path,data,{'Authorization':'Bearer '+token,'Content-Type':'application/json'})
            r=conn.getresponse()
            require(r.status==200,401,'Autenticação recusada')
            return json.loads(r.read(65536))
        finally:conn.close()

    try:
        resolved=socket.getaddrinfo('localhost',0,socket.AF_INET,socket.SOCK_STREAM)
        require(resolved and all(a[4][0]==HOST for a in resolved),403)
        with TCPServer((HOST,0),Peer) as server:
            server.socket=tls.wrap_socket(server.socket,server_side=True)
            port=server.server_address[1]
            thread=Thread(target=server.serve_forever,args=(.02,),daemon=True)
            thread.start()
            try:
                if protocol=='SMTP':
                    with smtplib.SMTP_SSL(HOST,port,local_hostname='localhost',context=trust,timeout=2) as client:
                        client.ehlo()
                        require('XOAUTH2' in client.esmtp_features['auth'])
                        client.auth('XOAUTH2',lambda *args:auth)
                        if op=='deliver':client.send_message(mail,from_addr=user,to_addrs=[SINK])
                elif protocol=='IMAP':
                    with imaplib.IMAP4_SSL(HOST,port,ssl_context=trust,timeout=2) as client:
                        require('AUTH=XOAUTH2' in client.capabilities)
                        client.authenticate('XOAUTH2',lambda _:auth.encode())
                        client.select(account['folder'],readonly=True)
                        if op=='receive':
                            uid=client.uid('SEARCH',None,'ALL')[1][0].split()[0]
                            data=client.uid('FETCH',uid,'(BODY.PEEK[])')[1][0][1]
                            return client.response('UIDVALIDITY')[1][0].decode()+':'+uid.decode(),data
                elif protocol=='POP3':
                    client=poplib.POP3_SSL(HOST,port,context=trust,timeout=2)
                    try:
                        require('UIDL' in client.capa())
                        client._shortcmd('AUTH XOAUTH2 '+encoded)
                        if op=='receive':
                            num,uid=client.uidl()[1][0].split()
                            return uid.decode(),b'\r\n'.join(client.retr(int(num))[1])
                    finally:client.close()
                elif protocol=='Gmail':
                    require(gmail('GET','profile')['emailAddress']==user)
                    if op=='receive':
                        uid=gmail('GET','messages?labelIds=INBOX')['messages'][0]['id']
                        return uid,base64.urlsafe_b64decode(gmail('GET','messages/'+uid+'?format=raw')['raw'])
                    if op=='deliver':
                        gmail('POST','messages/send',json.dumps(dict(raw=base64.urlsafe_b64encode(mail.as_bytes()).decode())))
                else:require(False,422)
                require(len(captured)==int(op=='deliver'),502)
                result=dict(tls=True,auth=True,resolution=HOST,capability=protocol,delivered=len(captured))
                if inspect:result['captured']=[received(x) for x in captured]  # etapa 71: o que a caixa local recebeu
                return result
            finally:
                server.shutdown()
                thread.join(2)
    except ssl.SSLError:require(False,502,'Certificado recusado')
    except (smtplib.SMTPAuthenticationError,poplib.error_proto,imaplib.IMAP4.error):require(False,401,'Autenticação recusada')
    except (OSError,ValueError,KeyError,IndexError):require(False,502,'Falha no transporte local')
