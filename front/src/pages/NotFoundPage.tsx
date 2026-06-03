import { Link } from 'react-router-dom'
import { Tryzub } from '../shared/components/Tryzub'

export const NotFoundPage = () => (
  <div className="flex flex-col items-center justify-center min-h-[60vh] px-4 text-center">
    <Tryzub className="w-16 h-16 text-mundyr/20 mb-6" />
    <h1 className="text-6xl font-bold text-mundyr mb-2">404</h1>
    <p className="text-text-secondary mb-6">Сторінку не знайдено</p>
    <Link
      to="/"
      className="px-4 py-2 bg-mundyr text-white text-sm font-semibold rounded hover:bg-mundyr-dark transition-colors"
    >
      На головну
    </Link>
  </div>
)
