import { Outlet } from 'react-router-dom'
import { Navbar } from './Navbar'

export const Layout = () => (
  <div className="min-h-screen flex flex-col bg-bg">
    <Navbar />
    <main className="flex-1">
      <Outlet />
    </main>
    <footer className="bg-oliva py-4 text-center text-sm text-white/75">
      © 2026 Тактичний довідник ЗСУ
    </footer>
  </div>
)
