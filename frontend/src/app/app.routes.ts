import type { Routes } from '@angular/router'
import { AppShell } from './layout/app-shell/app-shell'

export const routes: Routes = [
  {
    path: '',
    component: AppShell,
    children: [
      { path: '', pathMatch: 'full', redirectTo: 'tickets' },
      {
        path: 'tickets',
        loadChildren: () => import('./tickets/tickets.routes').then(module => module.ticketRoutes),
      },
      {
        path: 'health',
        title: 'Состояние API · Согласования',
        loadComponent: () => import('./health/health').then(module => module.Health),
      },
    ],
  },
]
