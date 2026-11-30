import { MiddlewareConsumer, Module, NestModule } from '@nestjs/common';
import { AppController } from './app.controller.js';
import { LoansModule } from './loans/loans.module.js';
import { RequestLoggerMiddleware } from './request-logger.middleware.js';

@Module({
  imports: [LoansModule],
  controllers: [AppController],
})
export class AppModule implements NestModule {
  configure(consumer: MiddlewareConsumer) {
    consumer.apply(RequestLoggerMiddleware).forRoutes('*path');
  }
}
