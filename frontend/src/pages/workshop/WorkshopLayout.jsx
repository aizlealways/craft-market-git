import { NavLink, Outlet } from 'react-router'
import { useAuth } from '../../context/AuthContext.js'

function WorkshopLayout() {
  const { user } = useAuth()
  return (
    <>
      <h1 className="h3">Мастерская</h1>
      <p className="text-muted">{user.workshop}</p>
      <ul className="nav nav-tabs mb-3">
        <li className="nav-item">
          <NavLink className="nav-link" to="/workshop" end>
            Мои изделия
          </NavLink>
        </li>
        <li className="nav-item">
          <NavLink className="nav-link" to="/workshop/items">
            Позиции заказов
          </NavLink>
        </li>
      </ul>
      <Outlet />
    </>
  )
}

export default WorkshopLayout
