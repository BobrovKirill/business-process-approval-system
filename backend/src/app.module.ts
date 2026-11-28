import { Module } from '@nestjs/common'
import { TypeOrmModule } from '@nestjs/typeorm'
import { AppController } from './app.controller.js'
import { AppService } from './app.service.js'
import { getDatabaseOptions } from './config/database.config.js'
import { TicketsModule } from './modules/tickets/tickets.module.js'

@Module({
  imports: [
    TypeOrmModule.forRootAsync({ useFactory: getDatabaseOptions }),
    TicketsModule,
  ],
  controllers: [AppController],
  providers: [AppService],
})
export class AppModule {}
