import type { MainTicketListItem } from '@project/contracts'
import { Controller, Get } from '@nestjs/common'
import { TicketsService } from './tickets.service.js'

@Controller('api/tickets')
export class TicketsController {
  constructor(private readonly ticketsService: TicketsService) {}

  @Get()
  listMainTickets(): Promise<MainTicketListItem[]> {
    return this.ticketsService.listMainTickets()
  }
}
