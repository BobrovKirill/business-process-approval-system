import type { MainTicketListItem } from '@project/contracts'
import type { Repository } from 'typeorm'
import { Injectable } from '@nestjs/common'
import { InjectRepository } from '@nestjs/typeorm'
import { MainTicket } from './entities/main-ticket.entity.js'
import { Ticket } from './entities/ticket.entity.js'

@Injectable()
export class TicketsService {
  constructor(
    @InjectRepository(Ticket)
    private readonly tickets: Repository<Ticket>,
  ) {}

  async listMainTickets(): Promise<MainTicketListItem[]> {
    const tickets = await this.tickets
      .createQueryBuilder('ticket')
      .select([
        'ticket.id',
        'ticket.title',
        'ticket.description',
        'ticket.createdAt',
      ])
      .innerJoin(MainTicket, 'mainTicket', 'mainTicket.ticketId = ticket.id')
      .orderBy('ticket.createdAt', 'DESC')
      .addOrderBy('ticket.id', 'DESC')
      .getMany()

    return tickets.map(({ id, title, description, createdAt }) => ({
      id,
      title,
      description,
      createdAt: createdAt.toISOString(),
    }))
  }
}
