import { useState } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router'
import Field from '../components/Field.jsx'
import { useAuth } from '../context/AuthContext.js'

const START = { master: '/workshop', manager: '/reports', buyer: '/' }

function LoginPage() {
  const { user, login } = useAuth()
  const navigate = useNavigate()
  const from = useLocation().state?.from
  const [form, setForm] = useState({ username: '', password: '' })
  const [error, setError] = useState(null)
  const [sending, setSending] = useState(false)

  if (user && !sending) {
    return <Navigate to={from ?? '/'} replace />
  }

  const change = (event) => setForm({ ...form, [event.target.name]: event.target.value })

  async function submit(event) {
    event.preventDefault()
    setSending(true)
    setError(null)
    try {
      const me = await login(form.username.trim(), form.password)
      navigate(from ?? START[me.role], { replace: true })
    } catch (err) {
      setError(err.status === 401 ? 'Неверный логин или пароль.' : err.message)
      setSending(false)
    }
  }

  return (
    <div className="row justify-content-center">
      <form className="col-md-5" onSubmit={submit}>
        <h1 className="h3 mb-3">Вход</h1>
        {error && <div className="alert alert-danger">{error}</div>}
        <Field label="Логин" name="username" autoComplete="username" required value={form.username} onChange={change} />
        <Field label="Пароль" name="password" type="password" autoComplete="current-password" required value={form.password} onChange={change} />
        <button type="submit" className="btn btn-primary" disabled={sending}>
          {sending ? 'Входим…' : 'Войти'}
        </button>
        <p className="mt-3">
          Нет аккаунта? <Link to="/register">Зарегистрируйтесь</Link>
        </p>
      </form>
    </div>
  )
}

export default LoginPage
