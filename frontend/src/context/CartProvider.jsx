import { useEffect, useState } from 'react'
import { CartContext } from './CartContext.js'

const CART_KEY = 'craft-cart'

function loadCart() {
  try {
    const items = JSON.parse(localStorage.getItem(CART_KEY) ?? '[]')
    return Array.isArray(items) ? items : []
  } catch {
    return []
  }
}

// В корзине хранится снимок изделия для показа. Цены и остатки при заказе
// всё равно проверяет сервер.
function snapshot({ id, name, price, stock, image, master }) {
  return { id, name, price, stock, image, master }
}

function CartProvider({ children }) {
  const [items, setItems] = useState(loadCart)

  useEffect(() => {
    localStorage.setItem(CART_KEY, JSON.stringify(items))
  }, [items])

  const count = items.reduce((sum, item) => sum + item.quantity, 0)
  const total = items.reduce((sum, item) => sum + item.product.price * item.quantity, 0)

  const quantityOf = (id) => items.find((item) => item.product.id === id)?.quantity ?? 0

  function add(product) {
    setItems((prev) =>
      prev.some((item) => item.product.id === product.id)
        ? prev.map((item) =>
            item.product.id === product.id
              ? { product: snapshot(product), quantity: Math.min(item.quantity + 1, product.stock) }
              : item,
          )
        : [...prev, { product: snapshot(product), quantity: 1 }],
    )
  }

  function setQuantity(id, quantity) {
    setItems((prev) =>
      prev
        .map((item) =>
          item.product.id === id
            ? { ...item, quantity: Math.min(Math.max(quantity, 0), item.product.stock) }
            : item,
        )
        .filter((item) => item.quantity > 0),
    )
  }

  const remove = (id) => setItems((prev) => prev.filter((item) => item.product.id !== id))
  const clear = () => setItems([])

  return (
    <CartContext.Provider value={{ items, count, total, quantityOf, add, setQuantity, remove, clear }}>
      {children}
    </CartContext.Provider>
  )
}

export default CartProvider
