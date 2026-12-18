const money = new Intl.NumberFormat('ru-RU', { maximumFractionDigits: 2 })

export const formatPrice = (value) => `${money.format(value)} ₽`

export const formatDate = (value) =>
  new Date(value).toLocaleString('ru-RU', { dateStyle: 'short', timeStyle: 'short' })
