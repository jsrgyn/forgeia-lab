"""Ambiente em execução e o que cada módulo oferece nele."""
import os

ENV=os.getenv('FORGEIA_ENV','simulation')
# Kits que são um exercício pronto: briefing, marca, contatos e páginas inventadas. Fora da simulação não têm o que mostrar.
EXERCISES={'Kit de Marketing','Kit de Design','Kit de Social & Conteúdo'}


def closed(area):
    """Motivo de o módulo não estar disponível neste ambiente, ou vazio."""
    if area in EXERCISES and ENV!='simulation':
        return 'Este kit é um exercício com marca e dados inventados e só existe na simulação. Para trabalho real, cadastre agentes e habilidades próprios.'
    return ''
