import { FormEvent, useState } from 'react'
import { Tryzub } from '../../shared/components/Tryzub'
import { Button } from '../../shared/components/ui/Button'
import { Input } from '../../shared/components/ui/Input'
import { useAuth } from '../../shared/hooks/useAuth'

export const LoginPage = () => {
  const { login } = useAuth()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await login(email, password)
    } catch {
      setError('Невірний email або пароль')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-mundyr flex items-center justify-center p-4">
      <div className="bg-white rounded w-full max-w-sm p-8 shadow-card-hover">
        <div className="flex flex-col items-center mb-8">
          <Tryzub className="w-12 h-12 text-gold mb-3" />
          <h1 className="text-2xl font-bold text-text-primary text-center">
            Тактичний довідник
          </h1>
          <p className="text-sm text-text-secondary mt-1">Увійдіть до системи</p>
        </div>

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <div>
            <label className="block text-sm font-medium text-text-primary mb-1">
              Email
            </label>
            <Input
              type="email"
              placeholder="you@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              autoFocus
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-text-primary mb-1">
              Пароль
            </label>
            <Input
              type="password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          {error && (
            <p className="text-sm text-marun">{error}</p>
          )}

          <Button
            type="submit"
            variant="accent"
            size="lg"
            disabled={loading}
            className="w-full mt-2"
          >
            {loading ? 'Вхід...' : 'Увійти'}
          </Button>
        </form>
      </div>
    </div>
  )
}
