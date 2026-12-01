// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  newQueryBranch,
  newQueryRetry,
  type Call,
  type Failure,
  type Query,
  type QueryAttempt,
  type QueryDefinition,
} from '@superdurable/connectors-sdk';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import type { PinterestClient } from './client.js';

type Document = Record<string, unknown>;

function object(value: unknown): Document {
  if (!value || typeof value !== 'object' || Array.isArray(value))
    throw new Error('expected a Pinterest object');
  return value as Document;
}

function numericID(value: unknown): string {
  if (typeof value !== 'string' || value.length < 1 || value.length > 32 || /[^0-9]/.test(value))
    throw new Error('invalid Pinterest ID');
  return value;
}

function bookmark(value: unknown): string {
  if (typeof value !== 'string' || Buffer.byteLength(value) > 4096 || /[\r\n]/.test(value))
    throw new Error('invalid Pinterest bookmark');
  return value;
}

function pageQuery(input: models.ListPinsInput): string {
  const pageSize = input.pageSize === undefined ? 0 : input.pageSize;
  if (!Number.isSafeInteger(pageSize) || pageSize < 0 || pageSize > 250) throw new Error('invalid page size');
  const query = new URLSearchParams();
  if (input.bookmark !== undefined && bookmark(input.bookmark)) query.set('bookmark', input.bookmark);
  query.set('page_size', String(pageSize || 25));
  return query.toString();
}

function board(item: Document): models.Board {
  if (typeof item.name !== 'string' || !item.name) throw new Error('missing Pinterest name');
  return { id: numericID(item.id), name: item.name };
}

function pin(item: Document): models.Pin {
  if (item.title != null && typeof item.title !== 'string') throw new Error('invalid Pin title');
  return { id: numericID(item.id), boardId: numericID(item.board_id), title: item.title ?? '' };
}

function items<T>(input: models.ListPinsInput, document: Document, decode: (item: Document) => T): T[] {
  if (!Array.isArray(document.items) || document.items.length > (input.pageSize || 25))
    throw new Error('invalid Pinterest page');
  return document.items.map((entry) => decode(object(entry)));
}

function nextBookmark(document: Document): string {
  return document.bookmark == null ? '' : bookmark(document.bookmark);
}

abstract class PinterestRead<I, O> implements Query<I, O> {
  constructor(private readonly client: PinterestClient) {}
  abstract definition(): QueryDefinition;
  protected abstract path(input: I): string;
  protected abstract decode(input: I, document: Document): O;
  protected abstract empty(): O;
  protected abstract readonly branch: 'found' | 'listed';

  /** Read and project the resource, preserving retryable provider outcomes. */
  async invoke(call: Call, input: I): Promise<QueryAttempt<O>> {
    const failure = (kind: Failure['kind'], message: string): Failure => ({
      kind,
      provider: 'pinterest',
      operation: this.definition().operation.operationId,
      message,
    });
    const failed = (branch: string, kind: Failure['kind'], message: string) =>
      newQueryBranch(branch, this.empty(), {}, failure(kind, message));
    let path: string;
    try {
      path = this.path(input);
    } catch {
      return failed('defect', 'VALIDATION', 'invalid Pinterest query input');
    }
    const exchange = await this.client.get(call, path);
    if (exchange.error === 'credential')
      return failed('defect', 'AUTHENTICATION', 'invalid Pinterest credentials');
    if (exchange.error === 'request' || exchange.error === 'refresh')
      return newQueryRetry(failure('TRANSPORT', 'Pinterest request failed'), 0);
    if (exchange.status === 429 || exchange.status === 408 || exchange.status >= 500)
      return newQueryRetry(
        failure(exchange.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Pinterest temporarily unavailable'),
        exchange.retryAfterMs,
      );
    if (this.branch === 'found' && exchange.status === 404)
      return failed('notFound', 'NOT_FOUND', 'resource was not found');
    if (exchange.status !== 200)
      return failed('providerRejected', 'PROVIDER_REJECTION', 'Pinterest rejected the request');
    if (exchange.error === 'tooLarge')
      return failed('invalidResponse', 'RESPONSE_TOO_LARGE', 'response exceeds configured limit');
    try {
      const document = object(JSON.parse(Buffer.from(exchange.body).toString('utf8')));
      return newQueryBranch(this.branch, this.decode(input, document));
    } catch {
      return failed('invalidResponse', 'PROTOCOL', 'Pinterest returned invalid resource JSON');
    }
  }
}

/** Read one board and its display name. */
export class GetBoardOperation extends PinterestRead<models.GetBoardInput, models.Board> {
  protected readonly branch = 'found';
  /** Return the manifest Query definition. */
  definition(): QueryDefinition {
    return definitions.GetBoardDefinition;
  }
  protected path(input: models.GetBoardInput): string {
    return `/v5/boards/${numericID(input.boardId)}`;
  }
  protected empty(): models.Board {
    return { id: '', name: '' };
  }
  protected decode(_input: models.GetBoardInput, document: Document): models.Board {
    return board(document);
  }
}

/** Read one Pin, its board ID, and its title. */
export class GetPinOperation extends PinterestRead<models.GetPinInput, models.Pin> {
  protected readonly branch = 'found';
  /** Return the manifest Query definition. */
  definition(): QueryDefinition {
    return definitions.GetPinDefinition;
  }
  protected path(input: models.GetPinInput): string {
    return `/v5/pins/${numericID(input.pinId)}`;
  }
  protected empty(): models.Pin {
    return { id: '', boardId: '', title: '' };
  }
  protected decode(_input: models.GetPinInput, document: Document): models.Pin {
    return pin(document);
  }
}

/** List one page of boards owned by the account. */
export class ListBoardsOperation extends PinterestRead<models.ListBoardsInput, models.BoardsPage> {
  protected readonly branch = 'listed';
  /** Return the manifest Query definition. */
  definition(): QueryDefinition {
    return definitions.ListBoardsDefinition;
  }
  protected path(input: models.ListBoardsInput): string {
    return `/v5/boards?${pageQuery(input)}`;
  }
  protected empty(): models.BoardsPage {
    return { boards: [], nextBookmark: '' };
  }
  protected decode(input: models.ListBoardsInput, document: Document): models.BoardsPage {
    return { boards: items(input, document, board), nextBookmark: nextBookmark(document) };
  }
}

/** List one page of Pins on a board. */
export class ListBoardPinsOperation extends PinterestRead<models.ListBoardPinsInput, models.PinsPage> {
  protected readonly branch = 'listed';
  /** Return the manifest Query definition. */
  definition(): QueryDefinition {
    return definitions.ListBoardPinsDefinition;
  }
  protected path(input: models.ListBoardPinsInput): string {
    return `/v5/boards/${numericID(input.boardId)}/pins?${pageQuery(input)}`;
  }
  protected empty(): models.PinsPage {
    return { pins: [], nextBookmark: '' };
  }
  protected decode(input: models.ListBoardPinsInput, document: Document): models.PinsPage {
    return { pins: items(input, document, pin), nextBookmark: nextBookmark(document) };
  }
}

/** List one page of sections on a board. */
export class ListBoardSectionsOperation extends PinterestRead<
  models.ListBoardSectionsInput,
  models.BoardSectionsPage
> {
  protected readonly branch = 'listed';
  /** Return the manifest Query definition. */
  definition(): QueryDefinition {
    return definitions.ListBoardSectionsDefinition;
  }
  protected path(input: models.ListBoardSectionsInput): string {
    return `/v5/boards/${numericID(input.boardId)}/sections?${pageQuery(input)}`;
  }
  protected empty(): models.BoardSectionsPage {
    return { sections: [], nextBookmark: '' };
  }
  protected decode(input: models.ListBoardSectionsInput, document: Document): models.BoardSectionsPage {
    return { sections: items(input, document, board), nextBookmark: nextBookmark(document) };
  }
}

/** List one page of Pins in a board section. */
export class ListBoardSectionPinsOperation extends PinterestRead<
  models.ListBoardSectionPinsInput,
  models.PinsPage
> {
  protected readonly branch = 'listed';
  /** Return the manifest Query definition. */
  definition(): QueryDefinition {
    return definitions.ListBoardSectionPinsDefinition;
  }
  protected path(input: models.ListBoardSectionPinsInput): string {
    return `/v5/boards/${numericID(input.boardId)}/sections/${numericID(input.sectionId)}/pins?${pageQuery(input)}`;
  }
  protected empty(): models.PinsPage {
    return { pins: [], nextBookmark: '' };
  }
  protected decode(input: models.ListBoardSectionPinsInput, document: Document): models.PinsPage {
    return { pins: items(input, document, pin), nextBookmark: nextBookmark(document) };
  }
}

/** List one page of Pins owned by the account. */
export class ListPinsOperation extends PinterestRead<models.ListPinsInput, models.PinsPage> {
  protected readonly branch = 'listed';
  /** Return the manifest Query definition. */
  definition(): QueryDefinition {
    return definitions.ListPinsDefinition;
  }
  protected path(input: models.ListPinsInput): string {
    return `/v5/pins?${pageQuery(input)}`;
  }
  protected empty(): models.PinsPage {
    return { pins: [], nextBookmark: '' };
  }
  protected decode(input: models.ListPinsInput, document: Document): models.PinsPage {
    return { pins: items(input, document, pin), nextBookmark: nextBookmark(document) };
  }
}
