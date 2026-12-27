import {FlatList, Pressable, StyleSheet, Text, View} from 'react-native'
import {Botao} from '../Botao'
import type {Muda} from '../tipos'

type Props = {mudas: Muda[]; abrir: (id: string) => void; cadastrar: () => void}

export function Lista({mudas, abrir, cadastrar}: Props) {
  return (
    <View style={estilos.tela}>
      <Botao titulo="Cadastrar muda" aoTocar={cadastrar} />
      <FlatList
        data={mudas}
        keyExtractor={(m) => m.id}
        ListEmptyComponent={<Text style={estilos.texto}>Ainda não há mudas. Cadastre a primeira.</Text>}
        renderItem={({item}) => (
          <Pressable
            accessibilityRole="button"
            accessibilityHint="Abre os dados da muda"
            onPress={() => abrir(item.id)}
            style={estilos.linha}
          >
            <Text style={estilos.nome}>{item.nome}</Text>
            <Text style={estilos.texto}>
              {item.quantidade} · {item.situacao}
            </Text>
          </Pressable>
        )}
      />
    </View>
  )
}

const estilos = StyleSheet.create({
  tela: {flex: 1},
  linha: {minHeight: 56, justifyContent: 'center', borderBottomWidth: 1, borderBottomColor: '#c9d3cb'},
  nome: {fontSize: 17, fontWeight: '600', color: '#14532d'},
  texto: {fontSize: 15, color: '#1c2b22'},
})
