// src/modules/users/entities/user.entity.ts
// Strips password from ALL responses automatically when ClassSerializerInterceptor is enabled
// Apply in main.ts:  app.useGlobalInterceptors(new ClassSerializerInterceptor(app.get(Reflector)));

import { Exclude, Expose } from 'class-transformer';

export class UserEntity {
  @Expose() id:        number;
  @Expose() email:     string;
  @Expose() name:      string | null;
  @Expose() role:      string;
  @Expose() createdAt: Date;

  @Exclude()                     // ← never in any serialized output
  password: string;

  constructor(partial: Partial<UserEntity>) {
    Object.assign(this, partial);
  }
}

// Usage in controller:
// return new UserEntity(await this.usersService.findById(userId));

// Usage with arrays:
// return users.map(u => new UserEntity(u));
