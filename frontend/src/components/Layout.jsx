import { Link, NavLink, Outlet, useNavigate } from 'react-router'
import { useAuth } from '../context/AuthContext.js'
import { useCart } from '../context/CartContext.js'

function Layout() {
  const { user, logout } = useAuth()
  const { count } = useCart()
  const navigate = useNavigate()

  // после выхода — в каталог, чтобы следующий вход не открыл страницу прошлого пользователя
  function exit() {
    logout()
    navigate('/')
  }

  return (
    <div className="d-flex flex-column min-vh-100">
      <nav className="navbar navbar-expand navbar-dark bg-dark mb-4">
        <div className="container">
          <Link className="navbar-brand" to="/">
            Craft Market
          </Link>
          <div className="navbar-nav me-auto">
            <NavLink className="nav-link" to="/" end>
              Каталог
            </NavLink>
            <NavLink className="nav-link" to="/cart">
              Корзина{count > 0 && <span className="badge bg-warning text-dark ms-1">{count}</span>}
            </NavLink>
          </div>
          <div className="navbar-nav align-items-center">
            {user ? (
              <>
                {user.role === 'master' && (
                  <NavLink className="nav-link me-2" to="/workshop">
                    Мастерская
                  </NavLink>
                )}
                {user.role === 'manager' && (
                  <NavLink className="nav-link me-2" to="/reports">
                    Отчёты
                  </NavLink>
                )}
                <NavLink className="nav-link me-2" to="/orders">
                  Мои заказы
                </NavLink>
                <span className="navbar-text me-3">{user.username}</span>
                <button type="button" className="btn btn-link nav-link" onClick={exit}>
                  Выйти
                </button>
              </>
            ) : (
              <>
                <NavLink className="nav-link" to="/login">
                  Войти
                </NavLink>
                <NavLink className="nav-link" to="/register">
                  Регистрация
                </NavLink>
              </>
            )}
          </div>
        </div>
      </nav>
      <main className="container flex-grow-1">
        <Outlet />
      </main>
      <footer className="container py-3 mt-4 text-muted border-top">
        Craft Market — учебный проект, React + Django REST API
      </footer>
    </div>
  )
}

export default Layout
