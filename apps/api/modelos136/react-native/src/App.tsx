import {useCallback, useEffect, useState} from 'react'
import {BackHandler, KeyboardAvoidingView, Platform, StatusBar, StyleSheet, Text, View} from 'react-native'
import {Botao} from './Botao'
import {Detalhe} from './telas/Detalhe'
import {Formulario} from './telas/Formulario'
import {Lista} from './telas/Lista'
import type {Muda, NovaMuda, Servico} from './tipos'

type Estado = {fase: 'carregando'} | {fase: 'erro'} | {fase: 'pronto'; mudas: Muda[]}
type Tela = {nome: 'lista'} | {nome: 'nova'} | {nome: 'detalhe'; id: string}

export function App({servico}: {servico: Servico}) {
  const [estado, setEstado] = useState<Estado>({fase: 'carregando'})
  const [tentativa, setTentativa] = useState(0)
  const [tela, setTela] = useState<Tela>({nome: 'lista'})
  const voltar = useCallback(() => setTela({nome: 'lista'}), [])

  useEffect(() => {
    let vale = true
    servico.listar().then(
      (mudas) => vale && setEstado({fase: 'pronto', mudas}),
      () => vale && setEstado({fase: 'erro'}),
    )
    return () => {
      vale = false
    }
  }, [servico, tentativa])

  // Botão voltar do Android: sai do detalhe antes de sair do aplicativo.
  useEffect(() => {
    const assinatura = BackHandler.addEventListener('hardwareBackPress', () => {
      if (tela.nome === 'lista') return false
      voltar()
      return true
    })
    return () => assinatura.remove()
  }, [tela.nome, voltar])

  async function salvar(nova: NovaMuda) {
    const muda = await servico.salvar(nova)
    setEstado((e) => (e.fase === 'pronto' ? {...e, mudas: [...e.mudas, muda]} : e))
    setTela({nome: 'detalhe', id: muda.id})
  }

  return (
    <KeyboardAvoidingView style={estilos.fundo} behavior={Platform.OS === 'ios' ? 'padding' : 'height'}>
      <Text accessibilityRole="header" style={estilos.titulo}>
        Viveiro de mudas
      </Text>
      {estado.fase === 'carregando' && <Text accessibilityLiveRegion="polite">Carregando as mudas…</Text>}
      {estado.fase === 'erro' && (
        <View accessibilityLiveRegion="assertive">
          <Text style={estilos.erro}>Não deu para carregar as mudas. Confira a conexão.</Text>
          <Botao
            titulo="Tentar de novo"
            aoTocar={() => {
              setEstado({fase: 'carregando'})
              setTentativa((n) => n + 1)
            }}
          />
        </View>
      )}
      {estado.fase === 'pronto' && tela.nome === 'lista' && (
        <Lista
          mudas={estado.mudas}
          abrir={(id) => setTela({nome: 'detalhe', id})}
          cadastrar={() => setTela({nome: 'nova'})}
        />
      )}
      {estado.fase === 'pronto' && tela.nome === 'nova' && <Formulario salvar={salvar} cancelar={voltar} />}
      {estado.fase === 'pronto' && tela.nome === 'detalhe' && (
        <Detalhe muda={estado.mudas.find((m) => m.id === tela.id)} voltar={voltar} />
      )}
    </KeyboardAvoidingView>
  )
}

const estilos = StyleSheet.create({
  fundo: {flex: 1, padding: 16, paddingTop: (StatusBar.currentHeight ?? 44) + 16, backgroundColor: '#f6f8f5'},
  titulo: {fontSize: 24, fontWeight: '700', color: '#1c2b22', marginBottom: 12},
  erro: {fontSize: 16, color: '#991b1b'},
})
