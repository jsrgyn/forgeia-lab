// Apoio dos testes de componente. Monta a tela de verdade no navegador e procura como uma pessoa: pelo nome e pelo texto.
import {act, type ReactNode} from 'react'
import {createRoot} from 'react-dom/client'

type Caso = {nome: string; roda: () => Promise<void> | void}
const casos: Caso[] = []
const ambiente = globalThis as unknown as {IS_REACT_ACT_ENVIRONMENT: boolean; __rodaTestes: () => Promise<object[]>}
ambiente.IS_REACT_ACT_ENVIRONMENT = true

export function teste(nome: string, roda: Caso['roda']): void {
  casos.push({nome, roda})
}

export function confere(condicao: unknown, mensagem: string): asserts condicao {
  if (!condicao) throw new Error(mensagem)
}

export async function monta(elemento: ReactNode) {
  document.body.replaceChildren()
  const raiz = document.createElement('div')
  document.body.append(raiz)
  const app = createRoot(raiz)
  await act(async () => app.render(elemento))
  const texto = () => raiz.textContent ?? ''
  const rotulo = (e: Element) => e.getAttribute('aria-label') ?? e.textContent?.trim() ?? ''
  const acha = (seletor: string, nome: string): HTMLElement => {
    const e = [...raiz.querySelectorAll<HTMLElement>(seletor)].find((x) => rotulo(x) === nome)
    if (!e) throw new Error(`Não encontrei “${nome}”. Na tela: ${texto().slice(0, 160)}`)
    return e
  }
  const campo = (nome: string): HTMLInputElement | HTMLSelectElement => {
    const l = acha('label', nome) as HTMLLabelElement
    if (!l.control) throw new Error(`O rótulo “${nome}” não está ligado a um campo`)
    return l.control as HTMLInputElement | HTMLSelectElement
  }
  return {
    raiz,
    texto,
    campo,
    clica: (nome: string) => act(async () => acha('button,a', nome).click()),
    escreve: (nome: string, valor: string) =>
      act(async () => {
        const e = campo(nome)
        const tipo = e instanceof HTMLSelectElement ? HTMLSelectElement : HTMLInputElement
        // Escreve como o navegador escreve, para o React perceber a mudança.
        Object.getOwnPropertyDescriptor(tipo.prototype, 'value')?.set?.call(e, valor)
        e.dispatchEvent(new Event(e instanceof HTMLSelectElement ? 'change' : 'input', {bubbles: true}))
      }),
    espera: async (procurado: string) => {
      for (let i = 0; i < 40; i++) {
        if (texto().includes(procurado)) return
        await act(async () => new Promise((r) => setTimeout(r, 25)))
      }
      throw new Error(`Esperava “${procurado}”. Na tela: ${texto().slice(0, 160)}`)
    },
  }
}

ambiente.__rodaTestes = async () => {
  const saida = []
  for (const c of casos) {
    location.hash = ''
    try {
      await c.roda()
      saida.push({name: c.nome, status: 'passou'})
    } catch (e) {
      saida.push({name: c.nome, status: 'falhou', detail: e instanceof Error ? e.message : String(e)})
    }
  }
  return saida
}
