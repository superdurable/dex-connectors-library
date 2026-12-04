// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { encodeQueryValues } from '@superdurable/connectors-sdk/providerhttp';
import { z } from 'zod';
import { isGoSpace, type RedditClient } from './client.js';
import { subredditUnavailableFailureKind } from './post_listings.js';
import {
  GetUserDefinition,
  GetSubredditDefinition,
  GetSubredditRulesDefinition,
  SearchSubredditsDefinition,
  ListSubredditsDefinition,
  ListPostCommentsDefinition,
} from './generated/definitions.js';
import type {
  Comment,
  CommentPage,
  GetSubredditInput,
  GetSubredditRulesInput,
  GetUserInput,
  ListPostCommentsInput,
  ListSubredditsInput,
  SearchSubredditsInput,
  Subreddit,
  SubredditPage,
  SubredditRule,
  SubredditRules,
  UserProfile,
} from './generated/models.js';

const redditWebOrigin = 'https://www.reddit.com';
const postID = /^t3_[a-z0-9]{1,20}$/;
const subredditName = /^[A-Za-z0-9][A-Za-z0-9_]{1,20}$/;
const username = /^[A-Za-z0-9_-]{3,20}$/;
const emptyProfile = (): UserProfile => ({ name: '', id: '', commentKarma: 0, linkKarma: 0, profileUrl: '' });
const emptySubreddit = (): Subreddit => ({ name: '', id: '', title: '', subscribers: 0, url: '' });
const emptyRules = (): SubredditRules => ({ rules: [] });
const emptySubredditPage = (): SubredditPage => ({ subreddits: [] });
const emptyCommentPage = (): CommentPage => ({ comments: [] });


/** Read one public Reddit profile. */
export class GetUserOperation implements Query<GetUserInput, UserProfile> {
  /** Bind the provider client. */ constructor(private readonly client: RedditClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition { return GetUserDefinition; }
  /** Validate the request and project public fields from the response. */
  async invoke(call: Call, input: GetUserInput): Promise<QueryAttempt<UserProfile>> {
    const empty = emptyProfile();
    if (!username.test(input.username)) return defect('getUser', empty, 'Reddit username is invalid');
    return read(this.client, call, 'getUser', empty, `/user/${input.username}/about?raw_json=1`,
      'found', body => decodeUser(body, input.username), 'notFound');
  }
}


/** Read the public details of a subreddit. */
export class GetSubredditOperation implements Query<GetSubredditInput, Subreddit> {
  /** Bind the provider client. */ constructor(private readonly client: RedditClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition { return GetSubredditDefinition; }
  /** Validate the request and project public fields from the response. */
  async invoke(call: Call, input: GetSubredditInput): Promise<QueryAttempt<Subreddit>> {
    const empty = emptySubreddit();
    if (!subredditName.test(input.subreddit)) return defect('getSubreddit', empty, 'Reddit subreddit name is invalid');
    return read(this.client, call, 'getSubreddit', empty, `/r/${input.subreddit}/about?raw_json=1`,
      'found', body => decodeSubredditAbout(body, input.subreddit), 'unavailable', true);
  }
}


/** Read the public rules of a subreddit. */
export class GetSubredditRulesOperation implements Query<GetSubredditRulesInput, SubredditRules> {
  /** Bind the provider client. */ constructor(private readonly client: RedditClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition { return GetSubredditRulesDefinition; }
  /** Validate the request and project public fields from the response. */
  async invoke(call: Call, input: GetSubredditRulesInput): Promise<QueryAttempt<SubredditRules>> {
    const empty = emptyRules();
    if (!subredditName.test(input.subreddit)) return defect('getSubredditRules', empty, 'Reddit subreddit name is invalid');
    return read(this.client, call, 'getSubredditRules', empty, `/r/${input.subreddit}/about/rules?raw_json=1`,
      'found', decodeRules, 'unavailable', true);
  }
}


/** Search for public subreddits. */
export class SearchSubredditsOperation implements Query<SearchSubredditsInput, SubredditPage> {
  /** Bind the provider client. */ constructor(private readonly client: RedditClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition { return SearchSubredditsDefinition; }
  /** Validate the request and project public fields from the response. */
  async invoke(call: Call, input: SearchSubredditsInput): Promise<QueryAttempt<SubredditPage>> {
    const empty = emptySubredditPage();
    const limit = input.limit || 25;
    const query = pageQuery(input.limit, input.after);
    if (!query || Buffer.byteLength(input.query) > 512 || Buffer.from(input.query).toString() !== input.query ||
      [...input.query].every(character => isGoSpace(character.codePointAt(0) ?? 0)))
      return defect('searchSubreddits', empty, 'Reddit subreddit search input is invalid');
    query.q = [input.query];
    return read(this.client, call, 'searchSubreddits', empty, '/subreddits/search?' + encodeQueryValues(query),
      'searched', body => decodeSubredditPage(body, limit));
  }
}


/** Read one page from a subreddit directory. */
export class ListSubredditsOperation implements Query<ListSubredditsInput, SubredditPage> {
  /** Bind the provider client. */ constructor(private readonly client: RedditClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition { return ListSubredditsDefinition; }
  /** Validate the request and project public fields from the response. */
  async invoke(call: Call, input: ListSubredditsInput): Promise<QueryAttempt<SubredditPage>> {
    const empty = emptySubredditPage();
    const limit = input.limit || 25;
    const directory = input.directory || 'popular';
    const query = pageQuery(input.limit, input.after);
    if (!query || !['popular', 'new', 'default'].includes(directory))
      return defect('listSubreddits', empty, 'Reddit subreddit directory input is invalid');
    return read(this.client, call, 'listSubreddits', empty, `/subreddits/${directory}?` + encodeQueryValues(query),
      'listed', body => decodeSubredditPage(body, limit));
  }
}


/** Read the top-level comments on one post. */
export class ListPostCommentsOperation implements Query<ListPostCommentsInput, CommentPage> {
  /** Bind the provider client. */ constructor(private readonly client: RedditClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition { return ListPostCommentsDefinition; }
  /** Validate the request and project public fields from the response. */
  async invoke(call: Call, input: ListPostCommentsInput): Promise<QueryAttempt<CommentPage>> {
    const empty = emptyCommentPage();
    const query = pageQuery(input.limit);
    if (!query || !postID.test(input.postId))
      return defect('listPostComments', empty, 'Reddit post ID or comment limit is invalid');
    query.depth = ['1'];
    return read(this.client, call, 'listPostComments', empty,
      `/comments/${input.postId.slice(3)}?` + encodeQueryValues(query), 'listed',
      body => decodeCommentPage(body, input.postId, input.limit || 25), 'postUnavailable');
  }
}

function branch<Output>(
  operation: string, empty: Output, branchId: string, kind: Failure['kind'], message: string,
): QueryAttempt<Output> {
  return newQueryBranch(branchId, empty, {}, { kind, provider: 'reddit', operation, message });
}

function defect<Output>(operation: string, empty: Output, message: string): QueryAttempt<Output> {
  return branch(operation, empty, 'defect', 'VALIDATION', message);
}

function retry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): QueryAttempt<Output> {
  return newQueryRetry({ kind, provider: 'reddit', operation, message }, delay);
}

async function read<Output>(
  client: RedditClient, call: Call, operation: string, empty: Output, path: string, success: string,
  decode: (value: unknown) => Output | undefined, missing?: string, subredditScoped = false,
): Promise<QueryAttempt<Output>> {
  const exchange = await client.get(call, path);
  if (exchange.error === 'credential')
    return branch(operation, empty, 'defect', 'AUTHENTICATION', 'Reddit credentials are unavailable');
  if (exchange.error === 'request' || exchange.error === 'refresh')
    return retry(operation, 'TRANSPORT', 'Reddit request failed');
  if (exchange.status === 429)
    return retry(operation, 'RATE_LIMIT', 'Reddit rate limited the request', exchange.retryAfterMs);
  if (exchange.status === 408 || exchange.status >= 500)
    return retry(operation, 'AVAILABILITY', 'Reddit is temporarily unavailable', exchange.retryAfterMs);
  if (exchange.error === 'tooLarge')
    return branch(operation, empty, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'Reddit response exceeded the configured limit');
  if (subredditScoped && missing) {
    const kind = subredditUnavailableFailureKind(exchange);
    if (kind) return branch(operation, empty, missing, kind, 'Reddit subreddit is unavailable');
  }
  if (exchange.status === 404 && missing)
    return branch(operation, empty, missing, 'NOT_FOUND', 'Reddit resource was not found');
  if (exchange.status !== 200)
    return branch(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `Reddit rejected HTTP ${exchange.status}`);
  const invalid = () => branch(operation, empty, 'invalidResponse', 'PROTOCOL', 'Reddit returned invalid resource JSON');
  let document: unknown;
  try { document = JSON.parse(Buffer.from(exchange.body).toString('utf8')) as unknown; }
  catch { return invalid(); }
  const value = decode(document);
  return value === undefined ? invalid() : newQueryBranch(success, value);
}

function pageQuery(limit = 0, after = ''): Record<string, string[]> | undefined {
  if (!Number.isInteger(limit) || limit < 0 || limit > 100 || (after && !after.startsWith('t5_'))) return undefined;
  return { limit: [String(limit || 25)], raw_json: ['1'], ...(after ? { after: [after] } : {}) };
}

const text = z.string().nullish().transform(value => value ?? '');
const integer = z.int().nullish().transform(value => value ?? 0);
const userSchema = z.object({
  kind: z.literal('t2'),
  data: z.object({ name: z.string(), id: z.string().min(1).regex(/^[^/?#]+$/), comment_karma: integer, link_karma: integer }),
});
const subredditSchema = z.object({
  name: z.string().startsWith('t5_'), display_name: z.string().min(1), title: text,
  public_description: text, subscribers: integer, url: z.string().startsWith('/r/').regex(/^[^\0\r\n]+$/),
});
const subredditAboutSchema = z.object({ kind: z.literal('t5'), data: subredditSchema });
const subredditPageSchema = z.object({
  kind: z.literal('Listing'),
  data: z.object({
    after: text.refine(after => !after || after.startsWith('t5_')),
    children: z.array(subredditAboutSchema).max(100),
  }),
});
const rulesSchema = z.object({
  rules: z.array(z.object({
    short_name: z.string().min(1), description: text, kind: z.enum(['all', 'link', 'comment']), violation_reason: text,
  })),
});
const listingSchema = z.object({ kind: z.literal('Listing') });
const commentSchema = z.object({
  name: text, parent_id: text, author: text, body: text, permalink: text, score: integer,
});
const commentsSchema = z.tuple([
  listingSchema,
  listingSchema.extend({
    data: z.object({
      children: z.array(z.object({ kind: z.string(), data: commentSchema.nullish() })).max(100),
    }),
  }),
]);

function decodeUser(body: unknown, expectedName: string): UserProfile | undefined {
  const parsed = userSchema.safeParse(body);
  if (!parsed.success || parsed.data.data.name.toLowerCase() !== expectedName.toLowerCase()) return undefined;
  const { name, id, comment_karma, link_karma } = parsed.data.data;
  return { name, id: 't2_' + id, commentKarma: comment_karma, linkKarma: link_karma,
    profileUrl: redditWebOrigin + '/user/' + encodeURIComponent(name) };
}

function projectSubreddit(data: z.infer<typeof subredditSchema>): Subreddit {
  return { id: data.name, name: data.display_name, title: data.title, subscribers: data.subscribers,
    url: redditWebOrigin + data.url, ...(data.public_description ? { description: data.public_description } : {}) };
}

function decodeSubredditAbout(body: unknown, expectedName: string): Subreddit | undefined {
  const parsed = subredditAboutSchema.safeParse(body);
  if (!parsed.success || parsed.data.data.display_name.toLowerCase() !== expectedName.toLowerCase()) return undefined;
  return projectSubreddit(parsed.data.data);
}

function decodeSubredditPage(body: unknown, limit: number): SubredditPage | undefined {
  const parsed = subredditPageSchema.safeParse(body);
  if (!parsed.success || parsed.data.data.children.length > limit) return undefined;
  const { children, after } = parsed.data.data;
  return { subreddits: children.map(child => projectSubreddit(child.data)), ...(after ? { after } : {}) };
}

function decodeRules(body: unknown): SubredditRules | undefined {
  const parsed = rulesSchema.safeParse(body);
  if (!parsed.success) return undefined;
  const rules: SubredditRule[] = parsed.data.rules.map(rule => ({
    shortName: rule.short_name, kind: rule.kind,
    ...(rule.description ? { description: rule.description } : {}),
    ...(rule.violation_reason ? { violationReason: rule.violation_reason } : {}),
  }));
  return { rules };
}

function decodeCommentPage(body: unknown, expectedPost: string, limit: number): CommentPage | undefined {
  const parsed = commentsSchema.safeParse(body);
  if (!parsed.success || parsed.data[1].data.children.length > limit) return undefined;
  const comments: Comment[] = [];
  for (const child of parsed.data[1].data.children) {
    if (child.kind === 'more') continue;
    const data = child.data;
    if (child.kind !== 't1' || !data || !data.name.startsWith('t1_') ||
      data.parent_id !== expectedPost || !data.permalink.startsWith('/r/')) return undefined;
    comments.push({
      id: data.name, parentId: data.parent_id, author: data.author, body: data.body,
      permalink: redditWebOrigin + data.permalink, score: data.score,
    });
  }
  return { comments };
}
