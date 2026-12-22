type Item = { id: number; valor: number | null }
const itens: Item[] = [{ id: 1, valor: 2 }, { id: 2, valor: null }, { id: 3, valor: 5 }]
const total: number = itens.reduce((a, i) => a + (i.valor ?? 0), 0)
console.log('total', total)
