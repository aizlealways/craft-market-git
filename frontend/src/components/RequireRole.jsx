import { Navigate, useLocation } from 'react-router'
import { useAuth } from '../context/AuthContext.js'

// Закрытая страница: гостя отправляет на вход, чужую роль — на сообщение 403
function RequireRole({ role, children }) {
  const { user, checking } = useAuth()
  const location = useLocation()

  if (checking) {
    return <p className="text-muted">Загрузка…</p>
  }
  if (!user) {
    return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />
  }
  if (role && user.role !== role) {
    return <div className="alert alert-warning">Этот раздел вам недоступен.</div>
  }
  return children
}

export default RequireRole
