import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import AccountAddDrawer from '../AccountAddDrawer'
import { api } from '../../../api'

vi.mock('../../../api', () => ({
  api: {
    accounts: {
      testLogin: vi.fn(),
      create: vi.fn(),
    },
  },
}))

describe('AccountAddDrawer', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders form fields when open', () => {
    render(<AccountAddDrawer open={true} onClose={vi.fn()} onSuccess={vi.fn()} />)
    expect(screen.getByLabelText('Plataforma')).toBeInTheDocument()
    expect(screen.getByLabelText('Usuário / E-mail')).toBeInTheDocument()
    expect(screen.getByLabelText('Senha')).toBeInTheDocument()
  })

  it('calls testLogin when test button is clicked', async () => {
    const mockedTestLogin = api.accounts.testLogin as ReturnType<typeof vi.fn>
    mockedTestLogin.mockResolvedValue({ success: true, message: 'Login válido.' })

    render(<AccountAddDrawer open={true} onClose={vi.fn()} onSuccess={vi.fn()} />)

    fireEvent.change(screen.getByLabelText('Usuário / E-mail'), { target: { value: 'user@email.com' } })
    fireEvent.change(screen.getByLabelText('Senha'), { target: { value: 'secret' } })
    fireEvent.click(screen.getByRole('button', { name: /Testar login/i }))

    await waitFor(() => {
      expect(mockedTestLogin).toHaveBeenCalledWith({ platform: '99freelas', username: 'user@email.com', password: 'secret' })
    })
  })

  it('calls onSuccess and onClose when form is submitted', async () => {
    const mockedCreate = api.accounts.create as ReturnType<typeof vi.fn>
    mockedCreate.mockResolvedValue({ id: '1' })
    const onSuccess = vi.fn()
    const onClose = vi.fn()

    render(<AccountAddDrawer open={true} onClose={onClose} onSuccess={onSuccess} />)

    fireEvent.change(screen.getByLabelText('Usuário / E-mail'), { target: { value: 'user@email.com' } })
    fireEvent.change(screen.getByLabelText('Senha'), { target: { value: 'secret' } })
    fireEvent.click(screen.getByRole('button', { name: /Adicionar/i }))

    await waitFor(() => {
      expect(mockedCreate).toHaveBeenCalled()
      expect(onSuccess).toHaveBeenCalled()
      expect(onClose).toHaveBeenCalled()
    })
  })

  it('shows error banner when create fails', async () => {
    const mockedCreate = api.accounts.create as ReturnType<typeof vi.fn>
    mockedCreate.mockRejectedValue(new Error('Conta já existe para este usuário e plataforma'))

    render(<AccountAddDrawer open={true} onClose={vi.fn()} onSuccess={vi.fn()} />)

    fireEvent.change(screen.getByLabelText('Usuário / E-mail'), { target: { value: 'user@email.com' } })
    fireEvent.change(screen.getByLabelText('Senha'), { target: { value: 'secret' } })
    fireEvent.click(screen.getByRole('button', { name: /Adicionar/i }))

    await waitFor(() => {
      expect(screen.getByText('Conta já existe para este usuário e plataforma')).toBeInTheDocument()
    })
  })
})
