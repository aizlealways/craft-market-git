function ProductImage({ product, className = '' }) {
  return product.image ? (
    <img src={product.image} alt={product.name} className={className} />
  ) : (
    <div className={`product-placeholder ${className}`}>Нет фото</div>
  )
}

export default ProductImage
