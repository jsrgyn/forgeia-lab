import {useSyncExternalStore} from 'react'

// A rota mora no endereço: voltar, avançar e copiar o endereço funcionam sem código extra.
const assina = (avisa: () => void) => {
  addEventListener('hashchange', avisa)
  return () => removeEventListener('hashchange', avisa)
}

export function useRota(): string {
  return useSyncExternalStore(assina, () => location.hash.replace(/^#\/?/, ''))
}
