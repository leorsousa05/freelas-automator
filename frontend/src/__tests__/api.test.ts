import { describe, it, expect, vi, beforeEach } from 'vitest'
import { api } from '../api'
import { useAuthStore } from '../stores/authStore'

describe('api error handling', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
    useAuthStore.setState({ token: null, user: null, isLoggingIn: false })
  })

  it('surfaces JSON detail messages for failed requests', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ detail: 'Conta já existe para este usuário e plataforma' }), {
          status: 400,
          headers: { 'Content-Type': 'application/json' },
        })
      )
    )

    await expect(api.accounts.create({ platform: '99freelas', username: 'user@email.com', password: 'secret' }))
      .rejects.toThrow('Conta já existe para este usuário e plataforma')
  })
})
