import { Entity, JoinColumn, OneToOne, PrimaryColumn } from 'typeorm'
import { Ticket } from './ticket.entity.js'

@Entity('main_tickets')
export class MainTicket {
  @PrimaryColumn({
    name: 'ticket_id',
    type: 'integer',
    primaryKeyConstraintName: 'pk_main_tickets',
  })
  ticketId: number

  @OneToOne(() => Ticket, { nullable: false, onDelete: 'CASCADE' })
  @JoinColumn({
    name: 'ticket_id',
    referencedColumnName: 'id',
    foreignKeyConstraintName: 'fk_main_tickets_ticket',
  })
  ticket: Ticket
}
