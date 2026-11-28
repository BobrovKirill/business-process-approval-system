import type { MainTicketListItem } from '@project/contracts'
import { Component, DestroyRef, inject, signal } from '@angular/core'
import { takeUntilDestroyed } from '@angular/core/rxjs-interop'
import { TicketsApi } from '../../tickets-api'

type TicketListState
  = | { kind: 'loading' }
    | { kind: 'error' }
    | { kind: 'ready', tickets: MainTicketListItem[] }

@Component({
  selector: 'app-ticket-list',
  templateUrl: './ticket-list.html',
  styleUrl: './ticket-list.scss',
})
export class TicketList {
  private readonly api = inject(TicketsApi)
  private readonly destroyRef = inject(DestroyRef)
  private readonly dateFormatter = new Intl.DateTimeFormat('ru-RU', { dateStyle: 'medium' })
  protected readonly state = signal<TicketListState>({ kind: 'loading' })

  constructor() {
    this.load()
  }

  protected load(): void {
    this.state.set({ kind: 'loading' })
    this.api.list().pipe(takeUntilDestroyed(this.destroyRef)).subscribe({
      next: tickets => this.state.set({ kind: 'ready', tickets }),
      error: () => this.state.set({ kind: 'error' }),
    })
  }

  protected formatDate(createdAt: string): string {
    return this.dateFormatter.format(new Date(createdAt))
  }
}
