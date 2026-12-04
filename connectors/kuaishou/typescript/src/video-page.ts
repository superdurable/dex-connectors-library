// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  decodeSignedInteger,
  type UserVideo,
  type UserVideosPage,
  type SignedInteger,
} from './generated/models.js';

class Members extends Array<[string, unknown]> {}

// The provider may repeat object members, including video lists whose rows overlay earlier rows by index.
function parseDocument(text: string): unknown {
  const token = /(?:true|false|null|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?)/y;
  let index = 0;
  const fail = (): never => {
    throw new SyntaxError('invalid JSON');
  };
  const skipSpace = () => {
    while (index < text.length && ' \t\n\r'.includes(text[index]!)) index++;
  };
  const parseString = (): string => {
    const start = index++;
    while (index < text.length && text[index] !== '"') index += text[index] === '\\' ? 2 : 1;
    if (index >= text.length) fail();
    index++;
    const value = JSON.parse(text.slice(start, index)) as string;
    return Buffer.from(value).toString('utf8');
  };
  const parseValue = (): unknown => {
    skipSpace();
    const character = text[index];
    if (character === '"') return parseString();
    if (character === '{') {
      index++;
      const ordered = new Members();
      skipSpace();
      if (text[index] === '}') {
        index++;
      } else {
        for (;;) {
          skipSpace();
          if (text[index] !== '"') fail();
          const key = parseString();
          skipSpace();
          if (text[index++] !== ':') fail();
          const value = parseValue();
          ordered.push([
            key
              .replace(/ſ/g, 's')
              .replace(/K/g, 'k')
              .replace(/[A-Z]/g, (c) => c.toLowerCase()),
            value,
          ]);
          skipSpace();
          const separator = text[index++];
          if (separator === '}') break;
          if (separator !== ',') fail();
        }
      }
      return ordered;
    }
    if (character === '[') {
      index++;
      const array: unknown[] = [];
      skipSpace();
      if (text[index] === ']') {
        index++;
        return array;
      }
      for (;;) {
        array.push(parseValue());
        skipSpace();
        const separator = text[index++];
        if (separator === ']') return array;
        if (separator !== ',') fail();
      }
    }
    token.lastIndex = index;
    const literal = token.exec(text)?.[0];
    if (!literal) return fail();
    index += literal.length;
    if (literal === 'true' || literal === 'false' || literal === 'null')
      return JSON.parse(literal) as unknown;
    return (JSON as typeof JSON & { rawJSON(text: string): unknown }).rawJSON(literal);
  };
  const value = parseValue();
  skipSpace();
  if (index !== text.length) fail();
  return value;
}

function object(value: unknown): Members {
  if (value === null) return new Members();
  if (!(value instanceof Members)) throw new TypeError('expected video object');
  return value;
}
function text(value: unknown): string {
  if (typeof value !== 'string') throw new TypeError('expected string');
  return value;
}
function negative(value: SignedInteger): boolean {
  return typeof value === 'number' ? value < 0 : value.rawJSON.startsWith('-');
}

/** Decode one provider page, returning undefined for a definite provider rejection. */
export function decodeVideoPage(body: Uint8Array, limit: number): UserVideosPage | undefined {
  const document = parseDocument(new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(body));
  let result: SignedInteger | undefined;
  let length: number | undefined;
  const videos: UserVideo[] = [];
  for (const [name, value] of object(document)) {
    if (name === 'result') result = value === null ? undefined : decodeSignedInteger(value);
    if (name !== 'video_list') continue;
    if (value !== null && (!Array.isArray(value) || value instanceof Members))
      throw new TypeError('expected video list');
    length = value === null ? undefined : value.length;
    if (!length) videos.length = 0;
    for (const [index, row] of (value ?? []).entries()) {
      const video = videos[index] ?? {
        photoID: '',
        caption: '',
        createdAtMilliseconds: 0,
        likeCount: 0,
        commentCount: 0,
        viewCount: 0,
        pending: false,
      };
      for (const [field, member] of object(row)) {
        if (member === null) continue;
        switch (field) {
          case 'photo_id':
            video.photoID = text(member);
            break;
          case 'caption':
            video.caption = text(member);
            break;
          case 'create_time':
            video.createdAtMilliseconds = decodeSignedInteger(member);
            break;
          case 'like_count':
            video.likeCount = decodeSignedInteger(member);
            break;
          case 'comment_count':
            video.commentCount = decodeSignedInteger(member);
            break;
          case 'view_count':
            video.viewCount = decodeSignedInteger(member);
            break;
          case 'pending':
            if (typeof member !== 'boolean') throw new TypeError('expected boolean');
            video.pending = member;
            break;
        }
      }
      videos[index] = video;
    }
  }
  if (result === undefined) throw new TypeError('missing result');
  if (result !== 1) return undefined;
  if (length === undefined || length > limit) throw new TypeError('invalid page size');
  videos.length = length;
  if (
    videos.some(
      (video) =>
        !video.photoID ||
        video.photoID.length > 128 ||
        /[^!-~]/.test(video.photoID) ||
        [video.createdAtMilliseconds, video.likeCount, video.commentCount, video.viewCount].some(negative),
    )
  )
    throw new TypeError('invalid video metadata');
  return { videos, nextCursor: videos.at(-1)?.photoID ?? '' };
}
