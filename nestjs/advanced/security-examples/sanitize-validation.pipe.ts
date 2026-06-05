// src/common/pipes/sanitize-validation.pipe.ts
// Sanitises string inputs (strips HTML) BEFORE validation runs
// Requires: npm install class-sanitizer

import { ValidationPipe } from '@nestjs/common';
import { sanitize }       from 'class-sanitizer';

export class SanitizeValidationPipe extends ValidationPipe {
  async transform(value: any, metadata: any) {
    if (value && typeof value === 'object') {
      sanitize(value);             // mutates in place — strips HTML entities
    }
    return super.transform(value, metadata);
  }
}

// Register in main.ts instead of ValidationPipe:
// app.useGlobalPipes(new SanitizeValidationPipe({
//   whitelist:            true,
//   forbidNonWhitelisted: true,
//   transform:            true,
//   transformOptions:     { enableImplicitConversion: true },
// }));

// ─────────────────────────────────────────────────────────────────
// DTO usage example (create-task.dto.ts)
// ─────────────────────────────────────────────────────────────────
// import { Trim, Escape } from 'class-sanitizer';
//
// export class CreateTaskDto {
//   @Trim()
//   @Escape()
//   @IsString()
//   @IsNotEmpty()
//   @MaxLength(200)
//   title: string;
//
//   @Trim()
//   @Escape()
//   @IsString()
//   @IsOptional()
//   description?: string;
// }
