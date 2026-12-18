import { Link, useSearchParams } from 'react-router'
import { fetchFilters, fetchProducts } from '../api.js'
import AddToCart from '../components/AddToCart.jsx'
import ProductImage from '../components/ProductImage.jsx'
import Status from '../components/Status.jsx'
import { useLoad } from '../hooks/useLoad.js'
import { formatPrice } from '../utils/format.js'

const SORTS = [
  ['-created_at', 'Сначала новые'],
  ['price', 'Сначала дешёвые'],
  ['-price', 'Сначала дорогие'],
  ['name', 'По названию'],
]

// Фильтры хранятся в адресе: страницу с поиском можно обновить или отправить ссылкой
function CatalogPage() {
  const [params, setParams] = useSearchParams()
  const filters = useLoad(fetchFilters, 'filters')
  const query = Object.fromEntries(params)
  const products = useLoad(() => fetchProducts(query), params.toString())
  const page = Number(params.get('page') ?? 1)

  function update(name, value) {
    const next = new URLSearchParams(params)
    if (value) {
      next.set(name, value)
    } else {
      next.delete(name)
    }
    if (name !== 'page') {
      next.delete('page')
    }
    setParams(next)
  }

  function search(event) {
    event.preventDefault()
    update('search', new FormData(event.target).get('search').trim())
  }

  const select = (name, label, options) => (
    <select className="form-select" value={params.get(name) ?? ''} onChange={(e) => update(name, e.target.value)}>
      <option value="">{label}</option>
      {options.map((item) => (
        <option key={item.id} value={name === 'category' ? item.slug : item.id}>
          {item.name}
        </option>
      ))}
    </select>
  )

  const data = products.data

  return (
    <>
      <h1 className="h3 mb-3">Изделия ручной работы</h1>
      <div className="row g-2 mb-4 align-items-center">
        <form className="col-lg-4 d-flex gap-2" onSubmit={search} key={params.get('search')}>
          <input name="search" className="form-control" placeholder="Поиск по названию и описанию" defaultValue={params.get('search') ?? ''} />
          <button className="btn btn-dark" type="submit">
            Найти
          </button>
        </form>
        {filters.data && (
          <>
            <div className="col-md">{select('category', 'Все категории', filters.data.categories)}</div>
            <div className="col-md">{select('master', 'Все мастера', filters.data.masters)}</div>
            <div className="col-md">{select('material', 'Все материалы', filters.data.materials)}</div>
          </>
        )}
        <div className="col-md">
          <select className="form-select" value={params.get('ordering') ?? '-created_at'} onChange={(e) => update('ordering', e.target.value)}>
            {SORTS.map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </div>
        <div className="col-auto form-check ms-2">
          <input
            id="in_stock"
            type="checkbox"
            className="form-check-input"
            checked={params.get('in_stock') === '1'}
            onChange={(e) => update('in_stock', e.target.checked ? '1' : '')}
          />
          <label className="form-check-label" htmlFor="in_stock">
            В наличии
          </label>
        </div>
      </div>

      <Status loading={products.loading} error={products.error} onRetry={products.reload} />
      {data && data.results.length === 0 && (
        <p className="text-muted">Ничего не найдено. Попробуйте изменить условия поиска.</p>
      )}
      {data && data.results.length > 0 && (
        <>
          <p className="text-muted small">Найдено изделий: {data.count}</p>
          <div className="row row-cols-2 row-cols-md-3 row-cols-lg-4 g-3">
            {data.results.map((product) => (
              <div className="col" key={product.id}>
                <div className="card h-100 product-card">
                  <ProductImage product={product} className="card-img-top" />
                  <div className="card-body d-flex flex-column">
                    <h2 className="h6 card-title">
                      <Link className="stretched-link text-decoration-none" to={`/products/${product.id}`}>
                        {product.name}
                      </Link>
                    </h2>
                    <p className="text-muted small mb-1">{product.master}</p>
                    <p className="price mb-2">{formatPrice(product.price)}</p>
                    <AddToCart product={product} className="mt-auto align-self-start" />
                  </div>
                </div>
              </div>
            ))}
          </div>
          {(data.previous || data.next) && (
            <nav className="mt-4">
              <ul className="pagination">
                <li className={`page-item${data.previous ? '' : ' disabled'}`}>
                  <button className="page-link" onClick={() => update('page', page - 1)}>
                    Назад
                  </button>
                </li>
                <li className="page-item disabled">
                  <span className="page-link">
                    {page} из {Math.ceil(data.count / 8)}
                  </span>
                </li>
                <li className={`page-item${data.next ? '' : ' disabled'}`}>
                  <button className="page-link" onClick={() => update('page', page + 1)}>
                    Вперёд
                  </button>
                </li>
              </ul>
            </nav>
          )}
        </>
      )}
    </>
  )
}

export default CatalogPage
