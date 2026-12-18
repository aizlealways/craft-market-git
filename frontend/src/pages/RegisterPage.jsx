import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router'
import Field from '../components/Field.jsx'
import { useAuth } from '../context/AuthContext.js'

const EMPTY = { username: '', email: '', first_name: '', last_name: '', phone: '', password: '' }

function RegisterPage() {
  const { user, register } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState(EMPTY)
  const [errors, setErrors] = useState({})
  const [sending, setSending] = useState(false)

  if (user && !sending) {
    return <Navigate to="/" replace />
  }

  const change = (event) => setForm({ ...form, [event.target.name]: event.target.value })

  async function submit(event) {
    event.preventDefault()
    setSending(true)
    setErrors({})
    try {
      await register(form)
      navigate('/', { replace: true })
    } catch (error) {
      setErrors({ ...error.fields, common: error.fields.detail ?? (error.status ? null : error.message) })
      setSending(false)
    }
  }

  const field = (name, label, props = {}) => (
    <Field label={label} name={name} value={form[name]} onChange={change} error={errors[name]} {...props} />
  )

  return (
    <div className="row justify-content-center">
      <form className="col-md-6" onSubmit={submit}>
        <h1 className="h3 mb-3">Регистрация</h1>
        {errors.common && <div className="alert alert-danger">{errors.common}</div>}
        {field('username', 'Логин', { required: true, autoComplete: 'username' })}
        {field('email', 'Электронная почта', { type: 'email' })}
        <div className="row">
          <div className="col">{field('first_name', 'Имя')}</div>
          <div className="col">{field('last_name', 'Фамилия')}</div>
        </div>
        {field('phone', 'Телефон', { type: 'tel' })}
        {field('password', 'Пароль', { type: 'password', required: true, autoComplete: 'new-password' })}
        <button type="submit" className="btn btn-primary" disabled={sending}>
          Зарегистрироваться
        </button>
      </form>
    </div>
  )
}

export default RegisterPage
