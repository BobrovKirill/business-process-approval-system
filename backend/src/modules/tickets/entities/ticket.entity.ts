import {
  Column,
  CreateDateColumn,
  Entity,
  PrimaryGeneratedColumn,
} from 'typeorm'

@Entity('tickets')
export class Ticket {
  @PrimaryGeneratedColumn('identity', { primaryKeyConstraintName: 'pk_tickets' })
  id: number

  @Column({ type: 'text' })
  title: string

  @Column({ type: 'text', nullable: true })
  description: string | null

  @Column({ name: 'created_by_ref', type: 'integer' })
  createdByRef: number

  @CreateDateColumn({ name: 'created_at', type: 'timestamptz' })
  createdAt: Date
}
