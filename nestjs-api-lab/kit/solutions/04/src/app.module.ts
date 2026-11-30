import { Module } from '@nestjs/common';
import { AppController } from './app.controller.js';
import { LoansModule } from './loans/loans.module.js';

@Module({
  imports: [LoansModule],
  controllers: [AppController],
})
export class AppModule {}
