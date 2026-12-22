export const total = values => values.filter(v => v != null).reduce((a, b) => a + b, 0)
console.log('total', total([1, 2, null, 3]))
