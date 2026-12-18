import { Link, useParams } from 'react-router'
import { fetchProduct } from '../api.js'
import AddToCart from '../components/AddToCart.jsx'
import ProductImage from '../components/ProductImage.jsx'
import Status from '../components/Status.jsx'
import { useLoad } from '../hooks/useLoad.js'
import { formatPrice } from '../utils/format.js'

function ProductPage() {
  const { id } = useParams()
  const { data: product, loading, error, reload } = useLoad(() => fetchProduct(id), id)

  if (error?.status === 404) {
    return <div className="alert alert-warning">Изделие не найдено или снято с продажи.</div>
  }

  return (
    <>
      <Link to="/" className="d-inline-block mb-3">
        ← Каталог
      </Link>
      <Status loading={loading} error={error} onRetry={reload} />
      {product && (
        <div className="row g-4">
          <div className="col-md-6">
            <ProductImage product={product} className="img-fluid rounded w-100" />
          </div>
          <div className="col-md-6">
            <h1 className="h3">{product.name}</h1>
            <p className="price fs-4">{formatPrice(product.price)}</p>
            <dl className="row">
              <dt className="col-4">Мастер</dt>
              <dd className="col-8">{product.master}</dd>
              <dt className="col-4">Категория</dt>
              <dd className="col-8">{product.category}</dd>
              <dt className="col-4">Материал</dt>
              <dd className="col-8">{product.material}</dd>
              <dt className="col-4">В наличии</dt>
              <dd className="col-8">{product.stock} шт.</dd>
            </dl>
            {product.description && <p>{product.description}</p>}
            {product.master_description && (
              <p className="text-muted small">О мастере: {product.master_description}</p>
            )}
            <AddToCart product={product} />
          </div>
        </div>
      )}
    </>
  )
}

export default ProductPage
