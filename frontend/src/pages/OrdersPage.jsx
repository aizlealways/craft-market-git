import { useState } from 'react'
import { useLocation } from 'react-router'
import { cancelOrder, fetchOrders } from '../api.js'
import Status from '../components/Status.jsx'
import StatusBadge from '../components/StatusBadge.jsx'
import { useLoad } from '../hooks/useLoad.js'
import { formatDate, formatPrice } from '../utils/format.js'

function OrdersPage() {
  const placed = useLocation().state?.placed
  const orders = useLoad(fetchOrders, 'orders')
  const [error, setError] = useState(null)

  async function cancel(order) {
    if (!window.confirm(`Отменить заказ №${order.id}?`)) {
      return
    }
    setError(null)
    try {
      const updated = await cancelOrder(order.id)
      orders.setData((list) => list.map((item) => (item.id === updated.id ? updated : item)))
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <>
      <h1 className="h3 mb-3">Мои заказы</h1>
      {placed && <div className="alert alert-success">Заказ №{placed} оформлен.</div>}
      {error && <div className="alert alert-danger">{error}</div>}
      <Status loading={orders.loading} error={orders.error} onRetry={orders.reload} />
      {orders.data?.length === 0 && <p className="text-muted">Заказов пока нет.</p>}
      {orders.data?.map((order) => (
        <div className="card mb-3" key={order.id}>
          <div className="card-header d-flex align-items-center gap-3">
            <strong>Заказ №{order.id}</strong>
            <span className="text-muted small">{formatDate(order.created_at)}</span>
            <StatusBadge status={order.status} label={order.status_display} />
            <span className="ms-auto fw-semibold">{formatPrice(order.total)}</span>
          </div>
          <ul className="list-group list-group-flush">
            {order.items.map((item) => (
              <li className="list-group-item d-flex gap-3 align-items-center" key={item.id}>
                <span className="me-auto">
                  {item.product_name} × {item.quantity}
                  <div className="text-muted small">{item.master}</div>
                </span>
                <StatusBadge status={item.status} label={item.status_display} />
                <span style={{ minWidth: 90 }} className="text-end">
                  {formatPrice(item.total)}
                </span>
              </li>
            ))}
          </ul>
          <div className="card-body py-2 small text-muted d-flex align-items-center">
            <span className="me-auto">
              {order.full_name}, {order.phone}, {order.address}
            </span>
            {order.can_be_cancelled && (
              <button className="btn btn-sm btn-outline-danger" onClick={() => cancel(order)}>
                Отменить заказ
              </button>
            )}
          </div>
        </div>
      ))}
    </>
  )
}

export default OrdersPage
