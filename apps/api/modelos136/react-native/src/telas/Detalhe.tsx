import {StyleSheet, Text, View} from 'react-native'
import {Botao} from '../Botao'
import type {Muda} from '../tipos'

export function Detalhe({muda, voltar}: {muda: Muda | undefined; voltar: () => void}) {
  return (
    <View>
      <Text accessibilityRole="header" style={estilos.titulo}>
        {muda ? muda.nome : 'Muda não encontrada'}
      </Text>
      {muda ? (
        <>
          <Text style={estilos.texto}>Quantidade: {muda.quantidade}</Text>
          <Text style={estilos.texto}>Situação: {muda.situacao}</Text>
        </>
      ) : (
        <Text style={estilos.texto}>Ela pode ter sido retirada da lista.</Text>
      )}
      <Botao titulo="Voltar para a lista" aoTocar={voltar} />
    </View>
  )
}

const estilos = StyleSheet.create({
  titulo: {fontSize: 20, fontWeight: '700', color: '#1c2b22', marginBottom: 8},
  texto: {fontSize: 16, color: '#1c2b22', marginBottom: 4},
})
