import {App} from './App'
import {confere, monta, teste} from './apoio/teste'
import {servicoEmMemoria} from './servico'

teste('Lista mostra as mudas cadastradas', async () => {
  const tela = await monta(<App servico={servicoEmMemoria()} />)
  await tela.espera('Ipê-amarelo')
  confere(tela.raiz.querySelectorAll('.lista li').length === 3, 'Esperava três mudas')
})

teste('Lista vazia convida a cadastrar', async () => {
  const tela = await monta(<App servico={servicoEmMemoria([])} />)
  await tela.espera('Ainda não há mudas')
})

teste('Falha ao carregar permite tentar de novo', async () => {
  let vezes = 0
  const bom = servicoEmMemoria()
  const servico = {...bom, listar: () => (vezes++ ? bom.listar() : Promise.reject(new Error('fora do ar')))}
  const tela = await monta(<App servico={servico} />)
  await tela.espera('Não deu para carregar')
  await tela.clica('Tentar de novo')
  await tela.espera('Pitangueira')
})

teste('Detalhe abre pelo nome e volta para a lista', async () => {
  const tela = await monta(<App servico={servicoEmMemoria()} />)
  await tela.espera('Jabuticabeira')
  await tela.clica('Jabuticabeira')
  await tela.espera('Reservada')
  await tela.clica('Voltar para a lista')
  await tela.espera('Mudas cadastradas')
})

teste('Formulário recusa campo errado e não salva', async () => {
  let salvou = false
  const servico = {...servicoEmMemoria(), salvar: async () => ((salvou = true), Promise.reject(new Error()))}
  const tela = await monta(<App servico={servico} />)
  await tela.espera('Mudas cadastradas')
  await tela.clica('Cadastrar muda')
  await tela.espera('Quantidade')
  await tela.escreve('Quantidade', '0')
  await tela.clica('Salvar muda')
  await tela.espera('Escreva o nome')
  await tela.espera('número inteiro a partir de 1')
  confere(tela.campo('Quantidade').getAttribute('aria-invalid') === 'true', 'O campo errado precisa avisar')
  confere(!salvou, 'Não podia salvar')
})

teste('Formulário salva e abre a muda nova', async () => {
  const tela = await monta(<App servico={servicoEmMemoria([])} />)
  await tela.espera('Ainda não há mudas')
  await tela.clica('Cadastrar muda')
  await tela.espera('Quantidade')
  await tela.escreve('Nome', 'Araucária')
  await tela.escreve('Quantidade', '7')
  await tela.clica('Salvar muda')
  await tela.espera('Voltar para a lista')
  confere(tela.texto().includes('Araucária'), 'Esperava o detalhe da muda nova')
})

teste('Falha ao salvar mantém o que foi escrito', async () => {
  const servico = {...servicoEmMemoria(), salvar: () => Promise.reject(new Error('fora do ar'))}
  const tela = await monta(<App servico={servico} />)
  await tela.espera('Mudas cadastradas')
  await tela.clica('Cadastrar muda')
  await tela.espera('Quantidade')
  await tela.escreve('Nome', 'Cedro')
  await tela.escreve('Quantidade', '2')
  await tela.clica('Salvar muda')
  await tela.espera('Não deu para salvar')
  confere(tela.campo('Nome').value === 'Cedro', 'O texto digitado sumiu')
})
