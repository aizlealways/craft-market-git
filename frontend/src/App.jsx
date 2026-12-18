import { lazy, Suspense } from 'react'
import { Route, Routes } from 'react-router'
import Layout from './components/Layout.jsx'
import RequireRole from './components/RequireRole.jsx'
import CartPage from './pages/CartPage.jsx'
import CatalogPage from './pages/CatalogPage.jsx'
import CheckoutPage from './pages/CheckoutPage.jsx'
import LoginPage from './pages/LoginPage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'
import OrdersPage from './pages/OrdersPage.jsx'
import ProductPage from './pages/ProductPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'
import MyItemsPage from './pages/workshop/MyItemsPage.jsx'
import MyProductsPage from './pages/workshop/MyProductsPage.jsx'
import ProductFormPage from './pages/workshop/ProductFormPage.jsx'
import WorkshopLayout from './pages/workshop/WorkshopLayout.jsx'

// отчёты с графиками (Recharts) нужны только менеджеру — грузим их отдельным файлом
const ReportsPage = lazy(() => import('./pages/ReportsPage.jsx'))

function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<CatalogPage />} />
        <Route path="products/:id" element={<ProductPage />} />
        <Route path="cart" element={<CartPage />} />
        <Route path="checkout" element={<RequireRole><CheckoutPage /></RequireRole>} />
        <Route path="orders" element={<RequireRole><OrdersPage /></RequireRole>} />
        <Route path="workshop" element={<RequireRole role="master"><WorkshopLayout /></RequireRole>}>
          <Route index element={<MyProductsPage />} />
          <Route path="items" element={<MyItemsPage />} />
          <Route path="products/new" element={<ProductFormPage />} />
          <Route path="products/:id" element={<ProductFormPage />} />
        </Route>
        <Route path="reports" element={<RequireRole role="manager"><Suspense fallback={<p className="text-muted">Загрузка…</p>}><ReportsPage /></Suspense></RequireRole>} />
        <Route path="login" element={<LoginPage />} />
        <Route path="register" element={<RegisterPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}

export default App
