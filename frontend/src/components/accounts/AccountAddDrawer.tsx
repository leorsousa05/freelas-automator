import { useState } from 'react'
import Drawer from '../ui/Drawer'
import Input from '../ui/Input'
import Select from '../ui/Select'
import Button from '../ui/Button'
import { api } from '../../api'

interface AccountAddDrawerProps {
  open: boolean
  onClose: () => void
  onSuccess: () => void
}

const PLATFORMS = [
  { value: '99freelas', label: '99Freelas' },
  { value: 'workana', label: 'Workana' },
  { value: 'freelancer', label: 'Freelancer.com' },
  { value: 'upwork', label: 'Upwork' },
  { value: 'other', label: 'Outra' },
]

export default function AccountAddDrawer({ open, onClose, onSuccess }: AccountAddDrawerProps) {
  const [form, setForm] = useState({ platform: '99freelas', username: '', password: '' })
  const [testing, setTesting] = useState(false)
  const [testResult, setTestResult] = useState<{ success: boolean; message: string } | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)

  const isFormValid = form.platform && form.username && form.password

  const handleTest = async () => {
    if (!form.username || !form.password) return
    setTesting(true)
    setTestResult(null)
    setError(null)
    try {
      const res = await api.accounts.testLogin(form)
      setTestResult(res)
    } catch (e: any) {
      setTestResult({ success: false, message: e.message || 'Erro ao testar login' })
    } finally {
      setTesting(false)
    }
  }

  const handleSubmit = async () => {
    if (!isFormValid) return
    setSubmitting(true)
    setError(null)
    try {
      await api.accounts.create(form)
      setForm({ platform: '99freelas', username: '', password: '' })
      setTestResult(null)
      onSuccess()
      onClose()
    } catch (e: any) {
      setError(e.message || 'Erro ao criar conta')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Drawer open={open} onClose={onClose} title="Adicionar conta" size="md">
      <div className="space-y-4">
        <Select
          label="Plataforma"
          value={form.platform}
          onChange={(e) => {
            setForm((f) => ({ ...f, platform: e.target.value }))
            setTestResult(null)
          }}
        >
          {PLATFORMS.map((p) => (
            <option key={p.value} value={p.value}>{p.label}</option>
          ))}
        </Select>

        <Input
          label="Usuário / E-mail"
          value={form.username}
          onChange={(e) => {
            setForm((f) => ({ ...f, username: e.target.value }))
            setTestResult(null)
          }}
          placeholder="seu@email.com"
        />

        <Input
          label="Senha"
          type="password"
          value={form.password}
          onChange={(e) => {
            setForm((f) => ({ ...f, password: e.target.value }))
            setTestResult(null)
          }}
          placeholder="••••••••"
        />

        <div className="pt-2 space-y-3">
          <Button
            type="button"
            variant="secondary"
            onClick={handleTest}
            disabled={testing || !form.username || !form.password}
            isLoading={testing}
            className="w-full"
          >
            Testar login
          </Button>

          {testResult && (
            <div
              className={`p-3 rounded-lg text-sm font-medium border ${
                testResult.success
                  ? 'bg-emerald-50 dark:bg-emerald-900/20 border-emerald-200 dark:border-emerald-800 text-emerald-700 dark:text-emerald-400'
                  : 'bg-rose-50 dark:bg-rose-900/20 border-rose-200 dark:border-rose-800 text-rose-700 dark:text-rose-400'
              }`}
            >
              {testResult.message}
            </div>
          )}

          {error && (
            <div className="p-3 rounded-lg text-sm font-medium border bg-rose-50 dark:bg-rose-900/20 border-rose-200 dark:border-rose-800 text-rose-700 dark:text-rose-400">
              {error}
            </div>
          )}

          <Button
            variant="primary"
            onClick={handleSubmit}
            disabled={!isFormValid || submitting}
            isLoading={submitting}
            className="w-full"
          >
            Adicionar
          </Button>
        </div>
      </div>
    </Drawer>
  )
}
