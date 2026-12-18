import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import { fetchFilters, fetchMyProduct, saveMyProduct } from '../../api.js'
import Field from '../../components/Field.jsx'
import ProductImage from '../../components/ProductImage.jsx'
import Status from '../../components/Status.jsx'
import { useLoad } from '../../hooks/useLoad.js'

const EMPTY = { name: '', category: '', material: '', description: '', price: '', stock: 0, is_active: true }

// Один экран для нового изделия и для изменения своего. Фото уходит в multipart/form-data.
function ProductFormPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const loaded = useLoad(
    () => Promise.all([fetchFilters(), id ? fetchMyProduct(id) : null]),
    id ?? 'new',
  )

  if (loaded.error?.status === 404) {
    return <div className="alert alert-warning">Изделие не найдено среди ваших.</div>
  }
  if (!loaded.data) {
    return <Status loading={loaded.loading} error={loaded.error} onRetry={loaded.reload} />
  }
  const [filters, product] = loaded.data
  return (
    <ProductForm
      key={id ?? 'new'}
      product={product}
      filters={filters}
      onSaved={() => navigate('/workshop')}
    />
  )
}

function ProductForm({ product, filters, onSaved }) {
  const [form, setForm] = useState(() => (product ? { ...EMPTY, ...product } : EMPTY))
  const [image, setImage] = useState(null)
  const [errors, setErrors] = useState({})
  const [sending, setSending] = useState(false)

  function change(event) {
    const { name, type, checked, value } = event.target
    setForm({ ...form, [name]: type === 'checkbox' ? checked : value })
  }

  async function submit(event) {
    event.preventDefault()
    const data = new FormData()
    for (const name of Object.keys(EMPTY)) {
      data.append(name, form[name])
    }
    if (image) {
      data.append('image', image)
    }
    setSending(true)
    setErrors({})
    try {
      await saveMyProduct(product?.id, data)
      onSaved()
    } catch (error) {
      setErrors({ ...error.fields, common: error.fields.detail ?? (error.status ? null : error.message) })
      setSending(false)
    }
  }

  const options = (list) =>
    list.map((item) => (
      <option key={item.id} value={item.id}>
        {item.name}
      </option>
    ))

  return (
    <form className="col-lg-8" onSubmit={submit}>
      <h2 className="h5 mb-3">{product ? `Изменить: ${product.name}` : 'Новое изделие'}</h2>
      {errors.common && <div className="alert alert-danger">{errors.common}</div>}
      <Field label="Название" name="name" required value={form.name} onChange={change} error={errors.name} />
      <div className="row">
        <div className="col">
          <Field label="Категория" name="category" as="select" required value={form.category} onChange={change} error={errors.category}>
            <option value="">—</option>
            {options(filters.categories)}
          </Field>
        </div>
        <div className="col">
          <Field label="Материал" name="material" as="select" required value={form.material} onChange={change} error={errors.material}>
            <option value="">—</option>
            {options(filters.materials)}
          </Field>
        </div>
      </div>
      <Field label="Описание" name="description" as="textarea" rows="4" value={form.description} onChange={change} error={errors.description} />
      <div className="row">
        <div className="col">
          <Field label="Цена, ₽" name="price" type="number" min="0.01" step="0.01" required value={form.price} onChange={change} error={errors.price} />
        </div>
        <div className="col">
          <Field label="Остаток, шт." name="stock" type="number" min="0" required value={form.stock} onChange={change} error={errors.stock} />
        </div>
      </div>
      <div className="mb-3">
        {product?.image && <ProductImage product={product} className="thumb me-2" />}
        <label className="form-label" htmlFor="image">
          Фото
        </label>
        <input
          id="image"
          type="file"
          accept="image/*"
          className={`form-control${errors.image ? ' is-invalid' : ''}`}
          onChange={(event) => setImage(event.target.files[0] ?? null)}
        />
        {errors.image && <div className="invalid-feedback">{errors.image}</div>}
      </div>
      <div className="form-check mb-3">
        <input id="is_active" name="is_active" type="checkbox" className="form-check-input" checked={form.is_active} onChange={change} />
        <label className="form-check-label" htmlFor="is_active">
          Продаётся
        </label>
      </div>
      <button type="submit" className="btn btn-primary me-2" disabled={sending}>
        Сохранить
      </button>
      <Link to="/workshop" className="btn btn-outline-secondary">
        Отмена
      </Link>
    </form>
  )
}

export default ProductFormPage
