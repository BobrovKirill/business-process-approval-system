import type { HealthResponse } from '@project/contracts'
import { JsonPipe } from '@angular/common'
import { HttpClient } from '@angular/common/http'
import { Component, DestroyRef, inject, signal } from '@angular/core'
import { takeUntilDestroyed } from '@angular/core/rxjs-interop'

type HealthState
  = | { kind: 'loading' | 'offline' | 'invalid' }
    | { kind: 'ready', response: HealthResponse }

@Component({
  selector: 'app-health',
  imports: [JsonPipe],
  templateUrl: './health.html',
  styleUrl: './health.scss',
})
export class Health {
  private readonly http = inject(HttpClient)
  private readonly destroyRef = inject(DestroyRef)
  protected readonly state = signal<HealthState>({ kind: 'loading' })

  constructor() {
    this.checkHealth()
  }

  protected checkHealth(): void {
    this.state.set({ kind: 'loading' })
    this.http.get<HealthResponse>('/api/health', { timeout: 5000 })
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (response) => {
          this.state.set(response?.status === 'ok'
            ? { kind: 'ready', response }
            : { kind: 'invalid' })
        },
        error: () => this.state.set({ kind: 'offline' }),
      })
  }
}
