// src/modules/auth/auth.service.ts — WITH refresh tokens + account lockout
// Requires: npm install @nestjs/cache-manager cache-manager-redis-yet

import {
  Injectable, UnauthorizedException,
  ConflictException, Logger,
} from '@nestjs/common';
import { JwtService }       from '@nestjs/jwt';
import { ConfigService }    from '@nestjs/config';
import { Cache }            from 'cache-manager';
import { Inject }           from '@nestjs/common';
import { CACHE_MANAGER }    from '@nestjs/cache-manager';
import * as bcrypt          from 'bcryptjs';
import { UsersService }     from '../users/users.service';

const MAX_FAILED_ATTEMPTS = 5;
const LOCKOUT_DURATION_MS  = 15 * 60 * 1000;   // 15 minutes
const ATTEMPT_WINDOW_MS    = 60 * 60 * 1000;    // 1 hour

@Injectable()
export class AuthService {
  private readonly logger = new Logger(AuthService.name);

  constructor(
    private readonly usersService: UsersService,
    private readonly jwtService:   JwtService,
    private readonly config:       ConfigService,
    @Inject(CACHE_MANAGER)
    private readonly cache:        Cache,
  ) {}

  // ── Register ──────────────────────────────────────────────────
  async register(email: string, password: string, name?: string) {
    const existing = await this.usersService.findByEmail(email);
    if (existing) throw new ConflictException('Email already registered');

    const hash = await bcrypt.hash(password, 12);
    const user = await this.usersService.create(email, hash, name);

    return this.issueTokens(user.id, user.email);
  }

  // ── Validate email + password ─────────────────────────────────
  async validateUser(email: string, password: string) {
    const lockoutKey  = `lockout:${email}`;
    const attemptsKey = `attempts:${email}`;

    // Check lockout
    const isLocked = await this.cache.get(lockoutKey);
    if (isLocked) {
      throw new UnauthorizedException(
        'Account temporarily locked due to too many failed attempts. Try again in 15 minutes.'
      );
    }

    // Always use same error message — prevents user enumeration
    const user = await this.usersService.findByEmailWithPassword(email);
    const passwordMatch = user ? await bcrypt.compare(password, user.password) : false;

    if (!user || !passwordMatch) {
      const attempts = ((await this.cache.get<number>(attemptsKey)) ?? 0) + 1;
      await this.cache.set(attemptsKey, attempts, ATTEMPT_WINDOW_MS);

      if (attempts >= MAX_FAILED_ATTEMPTS) {
        await this.cache.set(lockoutKey, true, LOCKOUT_DURATION_MS);
        this.logger.warn(`Account locked: ${email} (${attempts} failed attempts)`);
        throw new UnauthorizedException(
          'Account temporarily locked due to too many failed attempts. Try again in 15 minutes.'
        );
      }

      throw new UnauthorizedException('Invalid credentials');
    }

    // Success — clear failure counter
    await this.cache.del(attemptsKey);
    const { password: _pw, ...safeUser } = user;
    return safeUser;
  }

  // ── Login ─────────────────────────────────────────────────────
  async login(user: { id: number; email: string }) {
    return this.issueTokens(user.id, user.email);
  }

  // ── Refresh ───────────────────────────────────────────────────
  async refreshTokens(userId: number, refreshToken: string) {
    try {
      const payload = this.jwtService.verify(refreshToken, {
        secret: this.config.getOrThrow('jwt.refreshSecret'),
      });
      if (payload.type !== 'refresh' || payload.sub !== userId) {
        throw new Error('Invalid refresh token type');
      }
    } catch {
      throw new UnauthorizedException('Invalid or expired refresh token');
    }

    const user = await this.usersService.findById(userId);
    if (!user) throw new UnauthorizedException();

    return this.issueTokens(user.id, user.email);
  }

  // ── Private helpers ───────────────────────────────────────────
  private issueTokens(userId: number, email: string) {
    return {
      access_token:  this.jwtService.sign(
        { sub: userId, email, type: 'access' },
        { expiresIn: '15m' },
      ),
      refresh_token: this.jwtService.sign(
        { sub: userId, type: 'refresh' },
        {
          expiresIn: '7d',
          secret: this.config.getOrThrow('jwt.refreshSecret'),
        },
      ),
    };
  }
}
