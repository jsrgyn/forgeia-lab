import {useState} from 'react'
import {ScrollView, StyleSheet, Text, TextInput} from 'react-native'
import {Botao} from '../Botao'
import type {NovaMuda} from '../tipos'

type Erros = {nome?: string; quantidade?: string; envio?: string}
type Props = {salvar: (nova: NovaMuda) => Promise<void>; cancelar: () => void}

export function Formulario({salvar, cancelar}: Props) {
  const [nome, setNome] = useState('')
  const [quantidade, setQuantidade] = useState('')
  const [erros, setErros] = useState<Erros>({})
  const [enviando, setEnviando] = useState(false)

  async function envia() {
    const numero = Number(quantidade)
    const achados: Erros = {}
    if (nome.trim().length < 2) achados.nome = 'Escreva o nome com 2 letras ou mais.'
    if (!/^\d+$/.test(quantidade.trim()) || numero < 1) achados.quantidade = 'Use um número inteiro a partir de 1.'
    setErros(achados)
    if (achados.nome || achados.quantidade || enviando) return
    setEnviando(true)
    try {
      await salvar({nome: nome.trim(), quantidade: numero, situacao: 'Disponível'})
    } catch {
      setErros({envio: 'Não deu para salvar. O que você escreveu continua aqui.'})
      setEnviando(false)
    }
  }

  return (
    <ScrollView keyboardShouldPersistTaps="handled">
      <Text style={estilos.rotulo}>Nome</Text>
      <TextInput accessibilityLabel="Nome" value={nome} onChangeText={setNome} style={estilos.campo} />
      {erros.nome && <Aviso texto={erros.nome} />}
      <Text style={estilos.rotulo}>Quantidade</Text>
      <TextInput
        accessibilityLabel="Quantidade"
        inputMode="numeric"
        value={quantidade}
        onChangeText={setQuantidade}
        style={estilos.campo}
      />
      {erros.quantidade && <Aviso texto={erros.quantidade} />}
      {erros.envio && <Aviso texto={erros.envio} />}
      <Botao titulo={enviando ? 'Salvando…' : 'Salvar muda'} aoTocar={envia} parado={enviando} />
      <Botao titulo="Cancelar" aoTocar={cancelar} claro />
    </ScrollView>
  )
}

function Aviso({texto}: {texto: string}) {
  return (
    <Text accessibilityLiveRegion="polite" style={estilos.erro}>
      {texto}
    </Text>
  )
}

const estilos = StyleSheet.create({
  rotulo: {marginTop: 12, fontSize: 16, fontWeight: '600', color: '#1c2b22'},
  campo: {minHeight: 48, paddingHorizontal: 12, borderWidth: 1, borderColor: '#5b6b60', borderRadius: 8, fontSize: 16},
  erro: {marginTop: 4, fontSize: 15, color: '#991b1b'},
})
