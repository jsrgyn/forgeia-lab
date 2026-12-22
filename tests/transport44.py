
from fastapi import HTTPException
import secrets
token=secrets.token_urlsafe(32)
for protocol in ('SMTP','IMAP','POP3','Gmail'):
    account=dict(sender='qa@example.invalid',expires=time.time()+60,folder='INBOX')
    assert exchange(protocol,account,token,'test')['delivered']==0
    if protocol in ('SMTP','Gmail'):
        mail=EmailMessage()
        mail['From']=account['sender']
        mail['To']=SINK
        mail.set_content('teste')
        assert exchange(protocol,account,token,'deliver',mail)['delivered']==1
    if protocol!='SMTP':
        ident,raw=exchange(protocol,account,token,'receive')
        assert ident and b'amostra.bin' in raw
    for invalid in [True,False]:
        if not invalid:account['expires']=0
        try:exchange(protocol,account,token,'test',invalid=invalid)
        except HTTPException as e:
            assert e.status_code==(502 if invalid else 401) and token not in str(e)
        else:raise AssertionError(protocol)
    print(protocol,'TLS, operações, certificado recusado, expiração e erros sanitizados OK')
