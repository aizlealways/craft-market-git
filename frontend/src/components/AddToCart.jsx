import { useCart } from '../context/CartContext.js'

// Кнопка «В корзину»: не даёт положить больше остатка
function AddToCart({ product, className = '' }) {
  const { quantityOf, add } = useCart()
  const inCart = quantityOf(product.id)

  if (product.stock === 0) {
    return <span className={`badge text-bg-secondary ${className}`}>Нет в наличии</span>
  }
  return (
    <button
      type="button"
      className={`btn btn-sm btn-outline-dark position-relative z-1 ${className}`}
      disabled={inCart >= product.stock}
      onClick={() => add(product)}
    >
      {inCart > 0 ? `В корзине: ${inCart}` : 'В корзину'}
    </button>
  )
}

export default AddToCart
