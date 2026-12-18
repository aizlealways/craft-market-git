// Все запросы к Django REST API.
import { clearTokens, getAccessToken, getRefreshToken, saveTokens } from './utils/tokens.js'

const API_URL = import.meta.env.VITE_API_URL ?? ''
const OFFLINE = 'Сервер недоступен. Запустите Django: python manage.py runserver'

let onLogout = () => {}

// AuthProvider передаёт сюда функцию выхода: refresh-токен истёк — пользователь выходит
export function setLogoutHandler(handler) {
  onLogout = handler
}

async function send(path, { method = 'GET', body, auth = true } = {}) {
  const headers = {}
  const isForm = body instanceof FormData
  if (body !== undefined && !isForm) {
    headers['Content-Type'] = 'application/json'
  }
  if (auth && getAccessToken()) {
    headers.Authorization = `Bearer ${getAccessToken()}`
  }
  try {
    const response = await fetch(API_URL + path, {
      method,
      headers,
      // FormData (фото изделия) браузер сам отправит как multipart/form-data
      body: body === undefined || isForm ? body : JSON.stringify(body),
    })
    if (response.status === 502 || response.status === 504) {
      throw new Error(OFFLINE)
    }
    return response
  } catch {
    throw new Error(OFFLINE)
  }
}

// Если несколько запросов сразу получили 401, токен обновляется один раз:
// остальные ждут тот же Promise
let refreshing = null

function refreshToken() {
  refreshing ??= send('/api/auth/token/refresh/', {
    method: 'POST',
    body: { refresh: getRefreshToken() },
    auth: false,
  })
    .then(async (response) => {
      if (!response.ok) {
        return false
      }
      saveTokens(await response.json())
      return true
    })
    .catch(() => false)
    .finally(() => {
      refreshing = null
    })
  return refreshing
}

function errorText(data) {
  if (typeof data?.detail === 'string') {
    return data.detail
  }
  return Object.values(data ?? {})
    .map((messages) => [].concat(messages).join(' '))
    .join(' ')
}

async function call(path, options) {
  let response = await send(path, options)
  if (response.status === 401 && getRefreshToken()) {
    if (await refreshToken()) {
      response = await send(path, options)
    } else {
      clearTokens()
      onLogout()
    }
  }
  if (!response.ok) {
    let data = null
    try {
      data = await response.json()
    } catch {
      // ответ не JSON — покажем общий текст
    }
    const error = new Error(errorText(data) || `Ошибка сервера ${response.status}`)
    error.status = response.status
    // ошибки DRF по полям: { "поле": ["текст"] } — показываем под полями формы
    error.fields = data && typeof data === 'object' ? data : {}
    throw error
  }
  return response
}

async function request(path, options) {
  const response = await call(path, options)
  return response.status === 204 ? null : response.json()
}

export function toQuery(params) {
  const query = new URLSearchParams(
    Object.entries(params).filter(([, value]) => value !== '' && value != null),
  ).toString()
  return query ? `?${query}` : ''
}

// вход и профиль
export const login = (username, password) =>
  request('/api/auth/token/', { method: 'POST', body: { username, password }, auth: false })
export const register = (data) =>
  request('/api/auth/register/', { method: 'POST', body: data, auth: false })
export const fetchMe = () => request('/api/auth/me/')

// каталог (открыт всем)
export const fetchProducts = (params) => request(`/api/catalog/products/${toQuery(params)}`)
export const fetchProduct = (id) => request(`/api/catalog/products/${id}/`)
export const fetchFilters = () =>
  Promise.all([
    request('/api/catalog/categories/'),
    request('/api/catalog/masters/'),
    request('/api/catalog/materials/'),
  ]).then(([categories, masters, materials]) => ({ categories, masters, materials }))

// заказы покупателя
export const createOrder = (order) => request('/api/orders/', { method: 'POST', body: order })
export const fetchOrders = () => request('/api/orders/')
export const cancelOrder = (id) => request(`/api/orders/${id}/cancel/`, { method: 'POST' })

// мастерская (только мастер): свои изделия и свои позиции заказов
export const fetchMyProducts = () => request('/api/workshop/products/')
export const fetchMyProduct = (id) => request(`/api/workshop/products/${id}/`)
export const saveMyProduct = (id, formData) =>
  request(id ? `/api/workshop/products/${id}/` : '/api/workshop/products/', {
    method: id ? 'PATCH' : 'POST',
    body: formData,
  })
export const fetchMyItems = (status) => request(`/api/workshop/items/${toQuery({ status })}`)
export const changeItemStatus = (id, status) =>
  request(`/api/workshop/items/${id}/status/`, { method: 'POST', body: { status } })

// отчёты менеджера (модуль М4)
export const fetchReport = (period) => request(`/api/reports/${toQuery(period)}`)

// CSV собирает сервер; скачиваем через fetch с токеном, а не обычной ссылкой
export async function downloadReportCsv(period) {
  const response = await call(`/api/reports/csv/${toQuery(period)}`)
  const name = response.headers.get('Content-Disposition')?.match(/filename="(.+)"/)?.[1]
  const url = URL.createObjectURL(await response.blob())
  const link = document.createElement('a')
  link.href = url
  link.download = name ?? 'report.csv'
  link.click()
  URL.revokeObjectURL(url)
}
