import { Link } from 'react-router'
import { fetchMyProducts } from '../../api.js'
import ProductImage from '../../components/ProductImage.jsx'
import Status from '../../components/Status.jsx'
import { useLoad } from '../../hooks/useLoad.js'
import { formatPrice } from '../../utils/format.js'

function MyProductsPage() {
  const products = useLoad(fetchMyProducts, 'my-products')

  return (
    <>
      <Link className="btn btn-primary mb-3" to="/workshop/products/new">
        Добавить изделие
      </Link>
      <Status loading={products.loading} error={products.error} onRetry={products.reload} />
      {products.data?.length === 0 && <p className="text-muted">Изделий пока нет.</p>}
      {products.data?.length > 0 && (
        <table className="table align-middle">
          <thead>
            <tr>
              <th colSpan="2">Изделие</th>
              <th>Категория</th>
              <th>Материал</th>
              <th>Цена</th>
              <th>Остаток</th>
              <th>Статус</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {products.data.map((product) => (
              <tr key={product.id}>
                <td style={{ width: 80 }}>
                  <ProductImage product={product} className="thumb" />
                </td>
                <td>{product.name}</td>
                <td>{product.category_name}</td>
                <td>{product.material_name}</td>
                <td>{formatPrice(product.price)}</td>
                <td>{product.stock}</td>
                <td>
                  {product.is_active ? (
                    <span className="badge text-bg-success">Продаётся</span>
                  ) : (
                    <span className="badge text-bg-secondary">Снято</span>
                  )}
                </td>
                <td>
                  <Link to={`/workshop/products/${product.id}`}>Изменить</Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  )
}

export default MyProductsPage
