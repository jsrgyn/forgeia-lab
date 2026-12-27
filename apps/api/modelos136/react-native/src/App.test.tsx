import {fireEvent, render, screen} from '@testing-library/react-native'
import {App} from './App'
import {servicoEmMemoria} from './servico'

test('Lista mostra as mudas cadastradas', async () => {
  await render(<App servico={servicoEmMemoria()} />)
  expect(await screen.findByText('Ipê-amarelo')).toBeOnTheScreen()
})

test('Lista vazia convida a cadastrar', async () => {
  await render(<App servico={servicoEmMemoria([])} />)
  expect(await screen.findByText(/Ainda não há mudas/)).toBeOnTheScreen()
})

test('Falha ao carregar permite tentar de novo', async () => {
  let vezes = 0
  const bom = servicoEmMemoria()
  const servico = {...bom, listar: () => (vezes++ ? bom.listar() : Promise.reject(new Error('fora do ar')))}
  await render(<App servico={servico} />)
  await fireEvent.press(await screen.findByRole('button', {name: 'Tentar de novo'}))
  expect(await screen.findByText('Pitangueira')).toBeOnTheScreen()
})

test('Formulário recusa campo errado', async () => {
  await render(<App servico={servicoEmMemoria()} />)
  await fireEvent.press(await screen.findByRole('button', {name: 'Cadastrar muda'}))
  await fireEvent.changeText(screen.getByLabelText('Quantidade'), '0')
  await fireEvent.press(screen.getByRole('button', {name: 'Salvar muda'}))
  expect(await screen.findByText(/Escreva o nome/)).toBeOnTheScreen()
  expect(screen.getByText(/a partir de 1/)).toBeOnTheScreen()
})

test('Formulário salva e abre a muda nova', async () => {
  await render(<App servico={servicoEmMemoria([])} />)
  await fireEvent.press(await screen.findByRole('button', {name: 'Cadastrar muda'}))
  await fireEvent.changeText(screen.getByLabelText('Nome'), 'Araucária')
  await fireEvent.changeText(screen.getByLabelText('Quantidade'), '7')
  await fireEvent.press(screen.getByRole('button', {name: 'Salvar muda'}))
  expect(await screen.findByText('Quantidade: 7')).toBeOnTheScreen()
})
