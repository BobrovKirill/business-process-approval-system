import type { Routes } from '@angular/router'
import { TicketList } from './pages/ticket-list/ticket-list'

export const ticketRoutes: Routes = [
  { path: '', title: 'Главные тикеты · Согласования', component: TicketList },
]
