import { Link } from 'react-router'

function NotFoundPage() {
  return (
    <div className="text-center py-5">
      <h1 className="h3">Страница не найдена</h1>
      <Link to="/">Вернуться в каталог</Link>
    </div>
  )
}

export default NotFoundPage
