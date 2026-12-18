import { Link } from 'react-router'
import ProductImage from '../components/ProductImage.jsx'
import { useCart } from '../context/CartContext.js'
import { formatPrice } from '../utils/format.js'

function CartPage() {
  const { items, total, setQuantity, remove, clear } = useCart()

  if (items.length === 0) {
    return (
      <>
        <h1 className="h3">Корзина</h1>
        <p className="text-muted">
          Корзина пуста. <Link to="/">Перейти в каталог</Link>
        </p>
      </>
    )
  }

  return (
    <>
      <h1 className="h3 mb-3">Корзина</h1>
      <table className="table align-middle">
        <thead>
          <tr>
            <th colSpan="2">Изделие</th>
            <th>Цена</th>
            <th style={{ width: 160 }}>Количество</th>
            <th>Сумма</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {items.map(({ product, quantity }) => (
            <tr key={product.id}>
              <td style={{ width: 80 }}>
                <ProductImage product={product} className="thumb" />
              </td>
              <td>
                <Link to={`/products/${product.id}`}>{product.name}</Link>
                <div className="text-muted small">{product.master}</div>
              </td>
              <td>{formatPrice(product.price)}</td>
              <td>
                <div className="input-group input-group-sm">
                  <button className="btn btn-outline-secondary" onClick={() => setQuantity(product.id, quantity - 1)}>
                    −
                  </button>
                  <span className="form-control text-center">{quantity}</span>
                  <button
                    className="btn btn-outline-secondary"
                    disabled={quantity >= product.stock}
                    onClick={() => setQuantity(product.id, quantity + 1)}
                  >
                    +
                  </button>
                </div>
              </td>
              <td>{formatPrice(product.price * quantity)}</td>
              <td>
                <button className="btn btn-sm btn-link text-danger" onClick={() => remove(product.id)}>
                  Удалить
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="d-flex align-items-center gap-3">
        <span className="fs-5 me-auto">
          Итого: <strong>{formatPrice(total)}</strong>
        </span>
        <button className="btn btn-outline-secondary" onClick={clear}>
          Очистить
        </button>
        <Link className="btn btn-primary" to="/checkout">
          Оформить заказ
        </Link>
      </div>
    </>
  )
}

export default CartPage
