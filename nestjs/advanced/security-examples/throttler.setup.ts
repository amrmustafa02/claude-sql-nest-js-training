// src/app.module.ts — ThrottlerModule setup (add to your AppModule imports)
// Requires: npm install @nestjs/throttler @nest-lab/throttler-storage-redis ioredis

import { ThrottlerModule, ThrottlerGuard } from '@nestjs/throttler';
import { ThrottlerStorageRedisService }    from '@nest-lab/throttler-storage-redis';
import { ConfigModule, ConfigService }     from '@nestjs/config';
import { APP_GUARD }                       from '@nestjs/core';

// Add to AppModule.imports:
export const throttlerImport = ThrottlerModule.forRootAsync({
  imports:    [ConfigModule],
  inject:     [ConfigService],
  useFactory: (config: ConfigService) => ({
    throttlers: [
      { name: 'short', ttl: 60_000,      limit: 20  },   // 20 req/min  (default)
      { name: 'long',  ttl: 3_600_000,   limit: 500 },   // 500 req/hr  (default)
    ],
    storage: new ThrottlerStorageRedisService({
      host: config.get('redis.host', 'localhost'),
      port: config.get('redis.port', 6379),
    }),
  }),
});

// Add to AppModule.providers:
export const throttlerGuardProvider = {
  provide:  APP_GUARD,
  useClass: ThrottlerGuard,
};

// ─────────────────────────────────────────────────────────────────
// auth.controller.ts — strict limits on auth endpoints
// ─────────────────────────────────────────────────────────────────
import { Throttle, SkipThrottle } from '@nestjs/throttler';

// On the login route:
// @Throttle({ short: { ttl: 60_000, limit: 5 } })

// On the register route:
// @Throttle({ short: { ttl: 60_000, limit: 3 } })

// On routes that should skip throttling entirely:
// @SkipThrottle()
