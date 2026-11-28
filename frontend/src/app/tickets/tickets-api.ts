import type { MainTicketListItem } from '@project/contracts'
import { HttpClient } from '@angular/common/http'
import { inject, Injectable } from '@angular/core'

@Injectable({ providedIn: 'root' })
export class TicketsApi {
  private readonly http = inject(HttpClient)

  list() {
    return this.http.get<MainTicketListItem[]>('/api/tickets')
  }
}
