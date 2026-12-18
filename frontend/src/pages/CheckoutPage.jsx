import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router'
import { createOrder } from '../api.js'
import Field from '../components/Field.jsx'
import { useAuth } from '../context/AuthContext.js'
import { useCart } from '../context/CartContext.js'
import { formatPrice } from '../utils/format.js'

function CheckoutPage() {
  const { user } = useAuth()
  const { items, total, clear } = useCart()
  const navigate = useNavigate()
  const [form, setForm] = useState(() => ({
    full_name: [user.first_name, user.last_name].filter(Boolean).join(' '),
    phone: user.phone ?? '',
    address: '',
    comment: '',
  }))
  const [errors, setErrors] = useState({})
  const [sending, setSending] = useState(false)

  if (items.length === 0 && !sending) {
    return <Navigate to="/cart" replace />
  }

  const change = (event) => setForm({ ...form, [event.target.name]: event.target.value })

  async function submit(event) {
    event.preventDefault()
    setSending(true)
    setErrors({})
    try {
      // цены и суммы считает сервер: отправляем только изделия и количество
      const cart = items.map(({ product, quantity }) => ({ product_id: product.id, quantity }))
      const order = await createOrder({ ...form, cart })
      clear()
      navigate('/orders', { replace: true, state: { placed: order.id } })
    } catch (error) {
      setErrors({ ...error.fields, common: error.fields.cart ?? error.fields.detail ?? (error.status ? null : error.message) })
      setSending(false)
    }
  }

  return (
    <div className="row g-4">
      <form className="col-md-7" onSubmit={submit}>
        <h1 className="h3 mb-3">Оформление заказа</h1>
        {errors.common && (
          <div className="alert alert-danger">
            {[].concat(errors.common).join(' ')} <Link to="/cart">Изменить корзину</Link>
          </div>
        )}
        <Field label="Имя получателя" name="full_name" required value={form.full_name} onChange={change} error={errors.full_name} />
        <Field label="Телефон" name="phone" type="tel" required value={form.phone} onChange={change} error={errors.phone} />
        <Field label="Адрес доставки" name="address" required value={form.address} onChange={change} error={errors.address} />
        <Field label="Комментарий" name="comment" as="textarea" rows="3" value={form.comment} onChange={change} error={errors.comment} />
        <button type="submit" className="btn btn-primary" disabled={sending}>
          {sending ? 'Оформляем…' : 'Подтвердить заказ'}
        </button>
      </form>
      <div className="col-md-5">
        <h2 className="h5">Ваш заказ</h2>
        <ul className="list-group mb-2">
          {items.map(({ product, quantity }) => (
            <li key={product.id} className="list-group-item d-flex justify-content-between">
              <span>
                {product.name} × {quantity}
                <div className="text-muted small">{product.master}</div>
              </span>
              <span>{formatPrice(product.price * quantity)}</span>
            </li>
          ))}
        </ul>
        <p className="fs-5">
          Итого: <strong>{formatPrice(total)}</strong>
        </p>
      </div>
    </div>
  )
}

export default CheckoutPage
