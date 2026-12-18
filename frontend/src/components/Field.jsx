// Поле формы Bootstrap с ошибкой от сервера под ним
function Field({ label, name, error, as = 'input', children, ...props }) {
  const Tag = as
  const css = as === 'select' ? 'form-select' : 'form-control'
  return (
    <div className="mb-3">
      <label className="form-label" htmlFor={name}>
        {label}
      </label>
      <Tag id={name} name={name} className={`${css}${error ? ' is-invalid' : ''}`} {...props}>
        {children}
      </Tag>
      {error && <div className="invalid-feedback">{[].concat(error).join(' ')}</div>}
    </div>
  )
}

export default Field
