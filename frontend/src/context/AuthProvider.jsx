import { useEffect, useState } from 'react'
import * as api from '../api.js'
import { clearTokens, getAccessToken, saveTokens } from '../utils/tokens.js'
import { AuthContext } from './AuthContext.js'

function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  // токен есть — сначала спрашиваем сервер, кто это; нет — сразу гость
  const [checking, setChecking] = useState(() => Boolean(getAccessToken()))

  useEffect(() => {
    api.setLogoutHandler(() => setUser(null))
  }, [])

  useEffect(() => {
    if (!checking) {
      return
    }
    let ignore = false
    api
      .fetchMe()
      .then((me) => !ignore && setUser(me))
      .catch((error) => !ignore && error.status === 401 && clearTokens())
      .finally(() => !ignore && setChecking(false))
    return () => {
      ignore = true
    }
  }, [checking])

  async function login(username, password) {
    saveTokens(await api.login(username, password))
    const me = await api.fetchMe()
    setUser(me)
    return me
  }

  async function register(data) {
    await api.register(data)
    return login(data.username, data.password)
  }

  function logout() {
    clearTokens()
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, checking, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export default AuthProvider
