// src/main.ts — PRODUCTION-HARDENED
// Drop this into your NestJS project src/ folder
// Requires: npm install helmet @nestjs/throttler compression class-sanitizer

import { NestFactory }                from '@nestjs/core';
import { AppModule }                  from './app.module';
import { ConfigService }              from '@nestjs/config';
import { ValidationPipe, ClassSerializerInterceptor } from '@nestjs/common';
import { DocumentBuilder, SwaggerModule }             from '@nestjs/swagger';
import { Reflector }                  from '@nestjs/core';
import * as helmet                    from 'helmet';
import * as compression               from 'compression';
import { HttpExceptionFilter }        from './common/filters/http-exception.filter';
import { PrismaExceptionFilter }      from './common/filters/prisma-exception.filter';
import { AllExceptionsFilter }        from './common/filters/all-exceptions.filter';

async function bootstrap() {
  const app    = await NestFactory.create(AppModule);
  const config = app.get(ConfigService);
  const port   = config.get<number>('app.port', 3000);
  const isProd = config.get<string>('app.nodeEnv') === 'production';

  // ── 1. Security headers ────────────────────────────────────────
  app.use(helmet({
    contentSecurityPolicy: isProd ? undefined : false,
    crossOriginEmbedderPolicy: false,
  }));

  // ── 2. CORS ────────────────────────────────────────────────────
  const allowedOrigins = config
    .get<string>('app.allowedOrigins', '')
    .split(',').map(o => o.trim()).filter(Boolean);

  app.enableCors({
    origin: isProd
      ? (origin, cb) => {
          if (!origin || allowedOrigins.includes(origin)) cb(null, true);
          else cb(new Error(`CORS blocked: ${origin}`));
        }
      : true,
    methods:     ['GET', 'POST', 'PATCH', 'DELETE', 'OPTIONS'],
    credentials: true,
  });

  // ── 3. Compression ─────────────────────────────────────────────
  app.use(compression());

  // ── 4. Global serialiser (strips @Exclude fields) ──────────────
  app.useGlobalInterceptors(new ClassSerializerInterceptor(app.get(Reflector)));

  // ── 5. Validation + sanitisation pipe ──────────────────────────
  app.useGlobalPipes(new ValidationPipe({
    whitelist:            true,
    forbidNonWhitelisted: true,
    transform:            true,
    transformOptions:     { enableImplicitConversion: true },
  }));

  // ── 6. Global exception filters ────────────────────────────────
  app.useGlobalFilters(
    new PrismaExceptionFilter(),
    new HttpExceptionFilter(),
    new AllExceptionsFilter(config),   // pass config so it knows isProd
  );

  // ── 7. Swagger — dev only ──────────────────────────────────────
  if (!isProd) {
    const swaggerConfig = new DocumentBuilder()
      .setTitle('Task Manager API')
      .setVersion('1.0')
      .addBearerAuth()
      .build();
    SwaggerModule.setup('api', app, SwaggerModule.createDocument(app, swaggerConfig));
    console.log(`Swagger: http://localhost:${port}/api`);
  }

  await app.listen(port, '0.0.0.0');
  console.log(`Server running on port ${port} [${config.get('app.nodeEnv')}]`);
}
bootstrap();
