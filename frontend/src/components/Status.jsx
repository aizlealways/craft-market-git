// Загрузка или ошибка с кнопкой «Повторить»
function Status({ loading, error, onRetry }) {
  if (loading) {
    return <p className="text-muted">Загрузка…</p>
  }
  if (error) {
    return (
      <div className="alert alert-danger d-flex align-items-center gap-3">
        <span className="me-auto">{error.message}</span>
        {onRetry && (
          <button type="button" className="btn btn-sm btn-outline-danger" onClick={onRetry}>
            Повторить
          </button>
        )}
      </div>
    )
  }
  return null
}

export default Status
