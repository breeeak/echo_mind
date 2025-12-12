import { describe, expect, it, vi } from 'vitest'
import { createApiClient, buildRequestId } from './http'

const mockAdapter = (captured: any[]) => async (config: any) => {
  captured.push(config)
  return {
    data: { ok: true },
    status: 200,
    statusText: 'OK',
    headers: {},
    config,
  }
}

describe('createApiClient', () => {
  it('adds a requestId header to each request', async () => {
    const captured: any[] = []
    const client = createApiClient('https://api.test.example')
    client.defaults.adapter = mockAdapter(captured)

    await client.get('/ping')

    const headers = captured[0]?.headers ?? {}
    const requestId = headers['X-Request-Id'] ?? headers['x-request-id']
    expect(requestId).toBeTypeOf('string')
    expect(requestId?.length).toBeGreaterThan(8)
  })

  it('invokes auth and quota hooks with the generated requestId', async () => {
    const captured: any[] = []
    const authHook = vi.fn(async (config, ctx) => ({
      ...config,
      headers: { ...config.headers, Authorization: `Bearer ${ctx.requestId}` },
    }))
    const quotaHook = vi.fn(async (config, ctx) => ({
      ...config,
      headers: { ...config.headers, 'X-Quota-Guard': ctx.requestId },
    }))

    const client = createApiClient('https://api.test.example', {
      authHook,
      quotaHook,
    })
    client.defaults.adapter = mockAdapter(captured)

    await client.get('/quota')

    const headers = captured[0]?.headers ?? {}
    expect(authHook).toHaveBeenCalledOnce()
    expect(quotaHook).toHaveBeenCalledOnce()
    expect(headers['Authorization']).toContain(headers['X-Request-Id'] ?? '')
    expect(headers['X-Quota-Guard']).toBe(headers['X-Request-Id'])
  })
})

describe('buildRequestId', () => {
  it('returns a non-empty unique identifier', () => {
    const first = buildRequestId()
    const second = buildRequestId()
    expect(first).toBeTypeOf('string')
    expect(second).toBeTypeOf('string')
    expect(first).not.toBe(second)
  })
})

