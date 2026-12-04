// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import type { ExchangeFailure, TMDBClient } from './client.js';
import { SearchTVDefinition, GetTVDefinition, SearchPeopleDefinition, GetPersonDefinition, GetMovieDefinition, SearchMoviesDefinition } from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type { SearchTVInput, GetTVInput, SearchPeopleInput, GetPersonInput, TVPage, TVSeries, PeoplePage, Person, SignedInteger, GetMovieInput, Movie, MoviePage, SearchMoviesInput } from './generated/models.js';

const emptyMovie: Movie = { id: 0, title: '', overview: '', release_date: '' };
const emptyPage: MoviePage = { page: 0, total_pages: 0, total_results: 0, results: [] };

/** Search TMDB movie titles. */
export class SearchMoviesOperation implements Query<SearchMoviesInput, MoviePage> {
  /** Bind a validated client. */ constructor(private readonly client: TMDBClient) {}
  /** Return the generated operation definition. */ definition() { return SearchMoviesDefinition; }
  /** Validate and execute one search attempt. */
  async invoke(call: Call, input: SearchMoviesInput): Promise<QueryAttempt<MoviePage>> {
    if (!input.query.trim() || !Number.isSafeInteger(input.page) || input.page < 0 || input.page > 500) return failed('searchMovies', 'defect', 'VALIDATION', emptyPage, 'query is required and page must be 1–500');
    const query = input.page > 0 ? `page=${input.page}&query=${queryEscape(input.query)}` : `query=${queryEscape(input.query)}`;
    const result = await this.client.exchange(call, 'searchMovies', `/search/movie?${query}`, false);
    if ('outcome' in result) return fromFailure(result.outcome, emptyPage);
    try {
      const page = decodePage(result.response.body);
      if (page.results === null || page.page <= 0) throw new TypeError('movie page incomplete');
      return newQueryBranch('searched', page, {});
    } catch { return failed('searchMovies', 'invalidResponse', 'PROTOCOL', emptyPage, 'provider response is incomplete or malformed'); }
  }
}

/** Read one TMDB movie by ID. */
export class GetMovieOperation implements Query<GetMovieInput, Movie> {
  /** Bind a validated client. */ constructor(private readonly client: TMDBClient) {}
  /** Return the generated operation definition. */ definition() { return GetMovieDefinition; }
  /** Validate and execute one movie lookup attempt. */
  async invoke(call: Call, input: GetMovieInput): Promise<QueryAttempt<Movie>> {
    if (!Number.isSafeInteger(input.id) || input.id <= 0) return failed('getMovie', 'defect', 'VALIDATION', emptyMovie, 'movie ID must be positive');
    const result = await this.client.exchange(call, 'getMovie', `/movie/${input.id}`, true);
    if ('outcome' in result) return fromFailure(result.outcome, emptyMovie);
    try {
      const movie = decodeMovie(JSON.parse(Buffer.from(result.response.body).toString('utf8')) as unknown);
      if (movie.id !== input.id) throw new TypeError('movie ID mismatch');
      return newQueryBranch('found', movie, {});
    } catch { return failed('getMovie', 'invalidResponse', 'PROTOCOL', emptyMovie, 'provider response is incomplete or malformed'); }
  }
}

/** Search for TMDB TV series. */
export class SearchTVOperation implements Query<SearchTVInput, TVPage> {
  /** Bind a validated TMDB client. */
  constructor(private readonly client: TMDBClient) {}

  /** Return the generated Query contract. */
  definition() { return SearchTVDefinition; }

  /** Execute one page search and classify its result. */
  invoke(call: Call, input: SearchTVInput): Promise<QueryAttempt<TVPage>> {
    return searchCatalog(this.client, call, 'searchTV', 'tv', input, decodeSeries);
  }
}

/** Read one TMDB TV series. */
export class GetTVOperation implements Query<GetTVInput, TVSeries> {
  /** Bind a validated TMDB client. */
  constructor(private readonly client: TMDBClient) {}

  /** Return the generated Query contract. */
  definition() { return GetTVDefinition; }

  /** Execute one ID lookup and classify its result. */
  invoke(call: Call, input: GetTVInput): Promise<QueryAttempt<TVSeries>> {
    return getRecord(this.client, call, 'getTV', 'tv', input, emptySeries, decodeSeries);
  }
}

/** Search for TMDB people. */
export class SearchPeopleOperation implements Query<SearchPeopleInput, PeoplePage> {
  /** Bind a validated TMDB client. */
  constructor(private readonly client: TMDBClient) {}

  /** Return the generated Query contract. */
  definition() { return SearchPeopleDefinition; }

  /** Execute one page search and classify its result. */
  invoke(call: Call, input: SearchPeopleInput): Promise<QueryAttempt<PeoplePage>> {
    return searchCatalog(this.client, call, 'searchPeople', 'person', input, decodePerson);
  }
}

/** Read one TMDB person. */
export class GetPersonOperation implements Query<GetPersonInput, Person> {
  /** Bind a validated TMDB client. */
  constructor(private readonly client: TMDBClient) {}

  /** Return the generated Query contract. */
  definition() { return GetPersonDefinition; }

  /** Execute one ID lookup and classify its result. */
  invoke(call: Call, input: GetPersonInput): Promise<QueryAttempt<Person>> {
    return getRecord(this.client, call, 'getPerson', 'person', input, emptyPerson, decodePerson);
  }
}


const emptySeries: TVSeries = { id: 0, name: '', overview: '', first_air_date: '' };
const emptyPerson: Person = { id: 0, name: '', known_for_department: '', biography: '' };

type CatalogRecord = TVSeries | Person;
interface CatalogPage<T> {
  page: SignedInteger;
  total_pages: SignedInteger;
  total_results: SignedInteger;
  results: T[];
}

async function searchCatalog<T extends CatalogRecord>(
  client: TMDBClient, call: Call, operation: string, resource: string,
  input: SearchTVInput | SearchPeopleInput, decode: (raw: unknown) => T,
): Promise<QueryAttempt<CatalogPage<T>>> {
  const empty: CatalogPage<T> = { page: 0, total_pages: 0, total_results: 0, results: [] };
  if (typeof input.query !== 'string' || !/[^\p{White_Space}]/u.test(input.query)
      || !Number.isInteger(input.page) || input.page < 0 || input.page > 500) {
    return failed(operation, 'defect', 'VALIDATION', empty, 'query is required and page must be 1–500');
  }
  const pageParameter = input.page ? `page=${input.page}&` : '';
  const result = await client.exchange(call, operation, `/search/${resource}?${pageParameter}query=${queryEscape(input.query)}`, false);
  if ('outcome' in result) return fromFailure(result.outcome, empty);
  try {
    const fields = providerFields(parseJSONNumberTokens(Buffer.from(result.response.body).toString('utf8')));
    const page = decodeSignedInteger(fields.page ?? 0);
    if (!Array.isArray(fields.results) || !positive(page)) throw new TypeError('incomplete search results');
    return newQueryBranch('searched', {
      page, total_pages: decodeSignedInteger(fields.total_pages ?? 0),
      total_results: decodeSignedInteger(fields.total_results ?? 0), results: fields.results.map(decode),
    }, {});
  } catch {
    return failed(operation, 'invalidResponse', 'PROTOCOL', empty, 'invalid TMDB search response');
  }
}

async function getRecord<T extends CatalogRecord>(
  client: TMDBClient, call: Call, operation: string, resource: string,
  input: GetTVInput | GetPersonInput, empty: T, decode: (raw: unknown) => T,
): Promise<QueryAttempt<T>> {
  let id: SignedInteger;
  try {
    id = decodeSignedInteger(input.id);
    if (!positive(id)) throw new TypeError('nonpositive ID');
  } catch {
    return failed(operation, 'defect', 'VALIDATION', empty, 'ID must be positive');
  }
  const result = await client.exchange(call, operation, `/${resource}/${JSON.stringify(id)}`, true);
  if ('outcome' in result) return fromFailure(result.outcome, empty);
  try {
    const record = decode(parseJSONNumberTokens(Buffer.from(result.response.body).toString('utf8')));
    if (JSON.stringify(record.id) !== JSON.stringify(id)) throw new TypeError('ID mismatch');
    return newQueryBranch('found', record, {});
  } catch {
    return failed(operation, 'invalidResponse', 'PROTOCOL', empty, 'invalid TMDB lookup response');
  }
}

function positive(value: SignedInteger): boolean {
  return typeof value === 'number' ? value > 0 : BigInt(value.rawJSON) > 0n;
}

function providerFields(raw: unknown): Record<string, unknown> {
  const nativeJSON = JSON as typeof JSON & { isRawJSON(value: unknown): boolean };
  if (nativeJSON.isRawJSON(raw)) throw new TypeError('expected a TMDB record');
  return Object.fromEntries(Object.entries(asObject(raw)).map(([key, value]) => [key.toLowerCase(), value]));
}

function decodeSeries(raw: unknown): TVSeries {
  if (raw === null) return { ...emptySeries };
  const fields = providerFields(raw);
  return { id: decodeSignedInteger(fields.id ?? 0), name: stringField(fields, 'name'),
    first_air_date: stringField(fields, 'first_air_date'), overview: stringField(fields, 'overview') };
}

function decodePerson(raw: unknown): Person {
  if (raw === null) return { ...emptyPerson };
  const fields = providerFields(raw);
  return { id: decodeSignedInteger(fields.id ?? 0), name: stringField(fields, 'name'),
    known_for_department: stringField(fields, 'known_for_department'), biography: stringField(fields, 'biography') };
}

function fromFailure<T>(outcome: ExchangeFailure, zero: T): QueryAttempt<T> {
  if (outcome.disposition === 'retry') return newQueryRetry(outcome.failure, outcome.retryAfterMs);
  return newQueryBranch(outcome.disposition, zero, {}, outcome.failure);
}

function failed<T>(operation: string, branch: string, kind: Failure['kind'], zero: T, message: string): QueryAttempt<T> {
  return newQueryBranch(branch, zero, {}, { provider: 'tmdb', operation, kind, message });
}

function queryEscape(value: string): string { return encodeURIComponent(value).replace(/%20/g, '+').replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`); }

function decodePage(body: Uint8Array): MoviePage {
  const raw = JSON.parse(Buffer.from(body).toString('utf8')) as unknown;
  const object = asObject(raw);
  return { page: intField(object, 'page'), total_pages: intField(object, 'total_pages'), total_results: intField(object, 'total_results'), results: object.results === undefined || object.results === null ? null : Array.isArray(object.results) ? object.results.map(decodeMovie) : invalid() };
}

function decodeMovie(raw: unknown): Movie {
  if (raw === null) return { ...emptyMovie };
  const object = asObject(raw);
  return { id: intField(object, 'id'), title: stringField(object, 'title'), overview: stringField(object, 'overview'), release_date: stringField(object, 'release_date') };
}

function asObject(raw: unknown): Record<string, unknown> { if (!raw || typeof raw !== 'object' || Array.isArray(raw)) return invalid(); return raw as Record<string, unknown>; }
function intField(object: Record<string, unknown>, key: string): number { const value = object[key]; if (value === undefined || value === null) return 0; if (typeof value !== 'number' || !Number.isSafeInteger(value)) return invalid(); return value; }
function stringField(object: Record<string, unknown>, key: string): string { const value = object[key]; if (value === undefined || value === null) return ''; if (typeof value !== 'string') return invalid(); return value; }
function invalid(): never { throw new TypeError('invalid provider response'); }
