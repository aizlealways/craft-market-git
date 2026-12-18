import { useState } from 'react'
import { useSearchParams } from 'react-router'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { downloadReportCsv, fetchReport } from '../api.js'
import Status from '../components/Status.jsx'
import { useLoad } from '../hooks/useLoad.js'
import { formatPrice } from '../utils/format.js'

const shortDate = (value) => new Date(value).toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit' })

// Период хранится в адресе; без дат сервер берёт последние 30 дней
function ReportsPage() {
  const [params, setParams] = useSearchParams()
  const period = { date_from: params.get('date_from') ?? '', date_to: params.get('date_to') ?? '' }
  const report = useLoad(() => fetchReport(period), params.toString())
  const [csvError, setCsvError] = useState(null)
  const data = report.data

  function submit(event) {
    event.preventDefault()
    setParams(Object.fromEntries(new FormData(event.target)))
  }

  async function download() {
    setCsvError(null)
    try {
      await downloadReportCsv({ date_from: data.date_from, date_to: data.date_to })
    } catch (error) {
      setCsvError(error.message)
    }
  }

  return (
    <>
      <h1 className="h3 mb-3">Отчёт для менеджера</h1>
      <form className="row g-2 align-items-end mb-4" onSubmit={submit} key={params.toString()}>
        <div className="col-auto">
          <label className="form-label" htmlFor="date_from">С</label>
          <input id="date_from" name="date_from" type="date" className="form-control" defaultValue={period.date_from || data?.date_from} />
        </div>
        <div className="col-auto">
          <label className="form-label" htmlFor="date_to">По</label>
          <input id="date_to" name="date_to" type="date" className="form-control" defaultValue={period.date_to || data?.date_to} />
        </div>
        <div className="col-auto">
          <button className="btn btn-dark" type="submit">Показать</button>
        </div>
        <div className="col-auto">
          <button className="btn btn-outline-success" type="button" disabled={!data} onClick={download}>
            Скачать CSV
          </button>
        </div>
      </form>

      {report.error?.status === 400 ? (
        <div className="alert alert-danger">{report.error.message}</div>
      ) : (
        <Status loading={report.loading} error={report.error} onRetry={report.reload} />
      )}
      {csvError && <div className="alert alert-danger">{csvError}</div>}

      {data && (
        <>
          <div className="row g-3 mb-4">
            <div className="col-sm-6 col-lg-3">
              <div className="card"><div className="card-body">
                <div className="text-muted small">Выручка</div>
                <div className="fs-4 fw-semibold">{formatPrice(data.total_revenue)}</div>
              </div></div>
            </div>
            <div className="col-sm-6 col-lg-3">
              <div className="card"><div className="card-body">
                <div className="text-muted small">Заказов с выручкой</div>
                <div className="fs-4 fw-semibold">{data.total_orders}</div>
              </div></div>
            </div>
          </div>

          <h2 className="h5">Выручка по дням</h2>
          {data.days.length === 0 ? (
            <p className="text-muted">За период продаж нет.</p>
          ) : (
            <div style={{ height: 280 }} className="mb-4">
              <ResponsiveContainer>
                <BarChart data={data.days}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="day" tickFormatter={shortDate} />
                  <YAxis />
                  <Tooltip labelFormatter={shortDate} formatter={(value) => [formatPrice(value), 'Выручка']} />
                  <Bar dataKey="revenue" fill="#b5651d" maxBarSize={48} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}

          <div className="row g-4">
            <div className="col-md-4">
              <h2 className="h5">Заказы по статусам</h2>
              <table className="table table-sm">
                <tbody>
                  {data.statuses.map((row) => (
                    <tr key={row.label}>
                      <td>{row.label}</td>
                      <td className="text-end">{row.count}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="col-md-8">
              <h2 className="h5">Топ-10 изделий по выручке</h2>
              <table className="table table-sm">
                <thead>
                  <tr>
                    <th>Изделие</th>
                    <th className="text-end">Продано, шт.</th>
                    <th className="text-end">Выручка</th>
                  </tr>
                </thead>
                <tbody>
                  {data.top.map((row) => (
                    <tr key={row.product_id}>
                      <td>{row.name}</td>
                      <td className="text-end">{row.quantity}</td>
                      <td className="text-end">{formatPrice(row.revenue)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </>
  )
}

export default ReportsPage
