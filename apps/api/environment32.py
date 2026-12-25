"""Startup contract for dedicated, offline lab deployments."""
import re

PORTS = {"simulation": 4232, "staging": 4233, "production": 4234}
# Instância descartável: outro nome e outra porta, só para homologação e produção de teste.
INSTANCE = r"[a-z][a-z0-9]{3,15}"
INSTANCE_PORTS = range(4300, 4400)


def address(name, port, instance):
    """A porta fixa pertence ao perfil. A instância descartável usa só a faixa própria."""
    if not instance:
        return name in PORTS and port == str(PORTS[name])
    return (name in ("staging", "production") and re.fullmatch(INSTANCE, instance) is not None
            and port.isdecimal() and int(port) in INSTANCE_PORTS)


def validate(env):
    name = env.get("FORGEIA_ENV")
    if name not in PORTS or not address(name, env.get("FORGEIA_PORT") or "", env.get("FORGEIA_INSTANCIA", "")):
        raise ValueError("Ambiente ausente ou endereço divergente")
    if env.get("FORGEIA_ENSAIO") != "ciclo" or env.get("FORGEIA_NETWORK") != "internal":
        raise ValueError("Perfil fora do laboratório")
    if env.get("FORGEIA_SIMULATION", "") != ("local" if name == "simulation" else ""):
        raise ValueError("Login incompatível")
    if any(env.get(k) for k in ("DEBUG", "FORGEIA_DEBUG", "FORGEIA_CALLBACK", "FORGEIA_FIXTURE_29")):
        raise ValueError("Opção não autorizada")
    target = env.get("FORGEIA_TARGET", "")
    if not re.fullmatch(name + r"-[0-9a-f]{32}", target):
        raise ValueError("Destino inválido")
    return target


def verify(connection, expected):
    with connection.cursor() as cursor:
        cursor.execute("SELECT target FROM forgeia_guard.destination")
        if cursor.fetchall() != [(expected,)]:
            raise ValueError("Destino divergente")
    connection.rollback()
