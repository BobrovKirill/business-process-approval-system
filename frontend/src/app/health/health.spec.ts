import type { HealthResponse } from '@project/contracts'
import { provideHttpClient } from '@angular/common/http'
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing'
import { TestBed } from '@angular/core/testing'
import { Health } from './health'

describe('health page', () => {
  it('shows a failed request and renders the API response after retry', () => {
    TestBed.configureTestingModule({
      imports: [Health],
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
      ],
    })
    const http = TestBed.inject(HttpTestingController)
    const fixture = TestBed.createComponent(Health)
    const page: HTMLElement = fixture.nativeElement
    fixture.detectChanges()

    http.expectOne({ method: 'GET', url: '/api/health' }).flush(null, {
      status: 503,
      statusText: 'Service Unavailable',
    })
    fixture.detectChanges()
    expect(page.textContent).toContain('Нет связи с API')

    page.querySelector('button')!.click()
    const response = { status: 'ok' } satisfies HealthResponse
    http.expectOne({ method: 'GET', url: '/api/health' }).flush(response)
    fixture.detectChanges()
    expect(page.textContent).toContain('API доступен')
    expect(JSON.parse(page.querySelector('pre')!.textContent!)).toEqual(response)
    http.verify()
  })
})
