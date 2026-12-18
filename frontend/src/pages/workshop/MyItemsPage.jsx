import { useState } from 'react'
import { useSearchParams } from 'react-router'
import { changeItemStatus, fetchMyItems } from '../../api.js'
import Status from '../../components/Status.jsx'
import StatusBadge from '../../components/StatusBadge.jsx'
import { useLoad } from '../../hooks/useLoad.js'
import { formatDate, formatPrice } from '../../utils/format.js'

const FILTERS = [
  ['', 'Все'],
  ['new', 'Новые'],
  ['confirmed', 'Подтверждённые'],
  ['shipped', 'Отправленные'],
  ['delivered', 'Доставленные'],
  ['cancelled', 'Отменённые'],
]

// Позиции заказов с изделиями мастера. Кнопки — только допустимые переходы статуса,
// их список присылает сервер.
function MyItemsPage() {
  const [params, setParams] = useSearchParams()
  const status = params.get('status') ?? ''
  const items = useLoad(() => fetchMyItems(status), status)
  const [error, setError] = useState(null)

  async function change(item, next) {
    if (next === 'cancelled' && !window.confirm(`Отменить позицию «${item.product_name}»?`)) {
      return
    }
    setError(null)
    try {
      const updated = await changeItemStatus(item.id, next)
      items.setData((list) => list.map((row) => (row.id === updated.id ? updated : row)))
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <>
      <div className="btn-group mb-3">
        {FILTERS.map(([value, label]) => (
          <button
            key={value}
            className={`btn btn-sm btn-outline-dark${status === value ? ' active' : ''}`}
            onClick={() => setParams(value ? { status: value } : {})}
          >
            {label}
          </button>
        ))}
      </div>
      {error && <div className="alert alert-danger">{error}</div>}
      <Status loading={items.loading} error={items.error} onRetry={items.reload} />
      {items.data?.length === 0 && <p className="text-muted">Позиций нет.</p>}
      {items.data?.length > 0 && (
        <table className="table align-middle">
          <thead>
            <tr>
              <th>Заказ</th>
              <th>Изделие</th>
              <th>Покупатель</th>
              <th>Сумма</th>
              <th>Статус</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {items.data.map((item) => (
              <tr key={item.id}>
                <td>
                  №{item.order_id}
                  <div className="text-muted small">{formatDate(item.order_created_at)}</div>
                </td>
                <td>
                  {item.product_name} × {item.quantity}
                </td>
                <td className="small">
                  {item.full_name}, {item.phone}
                  <div className="text-muted">{item.address}</div>
                  {item.comment && <div className="text-muted fst-italic">{item.comment}</div>}
                </td>
                <td>{formatPrice(item.total)}</td>
                <td>
                  <StatusBadge status={item.status} label={item.status_display} />
                </td>
                <td className="text-nowrap">
                  {item.actions.map((action) => (
                    <button
                      key={action.status}
                      className={`btn btn-sm me-1 ${action.status === 'cancelled' ? 'btn-outline-danger' : 'btn-outline-primary'}`}
                      onClick={() => change(item, action.status)}
                    >
                      {action.label}
                    </button>
                  ))}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  )
}

export default MyItemsPage
