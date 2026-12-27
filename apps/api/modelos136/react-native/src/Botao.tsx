import {Pressable, StyleSheet, Text} from 'react-native'

type Props = {titulo: string; aoTocar: () => void; claro?: boolean; parado?: boolean}

export function Botao({titulo, aoTocar, claro = false, parado = false}: Props) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{disabled: parado}}
      disabled={parado}
      onPress={aoTocar}
      style={[estilos.botao, claro && estilos.claro]}
    >
      <Text style={[estilos.texto, claro && estilos.textoClaro]}>{titulo}</Text>
    </Pressable>
  )
}

const estilos = StyleSheet.create({
  botao: {
    minHeight: 48,
    justifyContent: 'center',
    marginVertical: 8,
    paddingHorizontal: 16,
    borderWidth: 1,
    borderColor: '#14532d',
    borderRadius: 8,
    backgroundColor: '#14532d',
  },
  claro: {backgroundColor: '#ffffff'},
  texto: {fontSize: 16, color: '#ffffff'},
  textoClaro: {color: '#14532d'},
})
