"""Comandos do terminal ligados à entrada de pessoas. O código sai uma vez na tela de quem digitou e não vai para arquivo nem log."""
import json,subprocess,sys
import alvo


def terminal():
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        sys.exit('O código aparece uma única vez, então este comando só roda em um terminal interativo')


def ask(place,*args):
    """Roda dentro da API deste perfil, que confere o destino do banco antes de responder."""
    alvo.exclusive();box=place.project+'-api-1'
    if alvo.docker('inspect',box,'--format','{{index .Config.Labels "com.docker.compose.project"}} {{.State.Running}}',check=False)!=place.project+' true':
        sys.exit(f'O perfil não está no ar. Suba antes: {place.command}sh lab32 up')
    done=subprocess.run(['docker','exec',box,'python','-B',*args],capture_output=True,text=True,timeout=60)
    if done.returncode:sys.exit(done.stderr.strip().splitlines()[-1] if done.stderr.strip() else 'O comando não terminou')
    return json.loads(done.stdout)


def invite(place):
    if place.env=='simulation':sys.exit('A simulação não usa convite. Escolha uma pessoa de exemplo na tela')
    terminal();made=ask(place,'convite.py')
    print(f"""
Endereço: https://127.0.0.1:{place.port}/primeiro-acesso
Convite:  {made['convite']}

Abra o endereço, cole o convite e crie o dono desta instância. Vale {made['horas']} horas, uma única vez.
{'O convite anterior deixou de valer. ' if made['trocou'] else ''}Este código não aparece de novo. Se perder, rode o comando outra vez.""")


def recover(place,login):
    if place.env=='simulation':sys.exit('A simulação não usa senha. Escolha uma pessoa de exemplo na tela')
    terminal();made=ask(place,'conta.py',*login)
    print(f"""
Endereço: https://127.0.0.1:{place.port}/recuperar
Código:   {made['codigo']}
Dono:     {made['nome']}{' · login '+made['login'] if made['login'] else ''}

O código define uma senha nova para esta pessoa e encerra as sessões abertas dela. Vale 1 hora, uma única vez.
Não é convite: não cria usuário. Ele não aparece de novo.""")
