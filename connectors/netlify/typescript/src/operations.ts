// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, type Call, type Mutation, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import type { GetSiteInput, GetDeployInput, DeleteSiteInput, CancelDeployInput, DeletedSite, ListSitesInput, SitesPage, ListDeploysInput, DeploysPage, Site, Deploy } from './generated/models.js';
import { GetSiteDefinition, GetDeployDefinition, DeleteSiteDefinition, CancelDeployDefinition, ListSitesDefinition, ListDeploysDefinition } from './generated/definitions.js';
import { emptySites, emptyDeploys, type NetlifyClient } from './client.js';

/** List sites visible to a Netlify token. */
export class ListSitesOperation implements Query<ListSitesInput, SitesPage> {
  /** Bind a validated client. */ constructor(private readonly client: NetlifyClient) {}
  /** Return the manifest operation definition. */ definition() { return ListSitesDefinition; }
  /** Read and decode one provider page. */
  invoke(call: Call, input: ListSitesInput): Promise<QueryAttempt<SitesPage>> {
    void input;
    return this.client.query(call, 'listSites', '/sites', emptySites, false, body => ({ sites: decodeArray(body, decodeSite) }));
  }
}
/** List deploys for a Netlify site. */
export class ListDeploysOperation implements Query<ListDeploysInput, DeploysPage> {
  /** Bind a validated client. */ constructor(private readonly client: NetlifyClient) {}
  /** Return the manifest operation definition. */ definition() { return ListDeploysDefinition; }
  /** Validate the site and read its deploy page. */
  invoke(call: Call, input: ListDeploysInput): Promise<QueryAttempt<DeploysPage>> {
    if (!input.siteId?.trim()) return Promise.resolve(newQueryValidation());
    return this.client.query(call, 'listDeploys', `/sites/${goPathEscape(input.siteId)}/deploys`, emptyDeploys, true, body => ({ deploys: decodeArray(body, decodeDeploy) }));
  }
}

/** Invoke Netlify's getSite operation. */
export class GetSiteOperation implements Query<GetSiteInput, Site> {
  /** Bind a validated client. */
  constructor(private readonly client: NetlifyClient) {}
  /** Return the manifest operation definition. */
  definition() { return GetSiteDefinition; }
  /** Validate resource identifiers and classify one provider response. */
  async invoke(call: Call, input: GetSiteInput): Promise<QueryAttempt<Site>> {
    if (!input.siteId?.trim()) {
      return newQueryBranch('defect', emptySite, {}, {
        kind: 'VALIDATION', provider: 'netlify', operation: 'getSite', message: 'siteId is required',
      });
    }
    return this.client.request(call, 'getSite', `/sites/${goPathEscape(input.siteId)}`, emptySite, true, body => readSite(body), 'GET', 200, 'found');
  }
}

/** Invoke Netlify's getDeploy operation. */
export class GetDeployOperation implements Query<GetDeployInput, Deploy> {
  /** Bind a validated client. */
  constructor(private readonly client: NetlifyClient) {}
  /** Return the manifest operation definition. */
  definition() { return GetDeployDefinition; }
  /** Validate resource identifiers and classify one provider response. */
  async invoke(call: Call, input: GetDeployInput): Promise<QueryAttempt<Deploy>> {
    if (!input.siteId?.trim() || !input.deployId?.trim()) {
      return newQueryBranch('defect', emptyDeploy, {}, {
        kind: 'VALIDATION', provider: 'netlify', operation: 'getDeploy', message: 'siteId and deployId are required',
      });
    }
    return this.client.request(call, 'getDeploy', `/sites/${goPathEscape(input.siteId)}/deploys/${goPathEscape(input.deployId)}`, emptyDeploy, true, body => readDeploy(body), 'GET', 200, 'found');
  }
}

/** Invoke Netlify's deleteSite operation. */
export class DeleteSiteOperation implements Mutation<DeleteSiteInput, DeletedSite> {
  /** Bind a validated client. */
  constructor(private readonly client: NetlifyClient) {}
  /** Return the manifest operation definition. */
  definition() { return DeleteSiteDefinition; }
  /** Use the stable Dex call identity for repeated attempts. */
  idempotencyKey(callId: string) { return callId; }
  /** Validate resource identifiers and classify one provider response. */
  async invoke(call: Call, input: DeleteSiteInput): Promise<QueryAttempt<DeletedSite>> {
    if (!input.siteId?.trim()) {
      return newQueryBranch('defect', { siteId: '' }, {}, {
        kind: 'VALIDATION', provider: 'netlify', operation: 'deleteSite', message: 'siteId is required',
      });
    }
    return this.client.request(call, 'deleteSite', `/sites/${goPathEscape(input.siteId)}`, { siteId: '' }, true, body => {
      if (body.length) throw new Error('expected empty receipt');
      return { siteId: input.siteId };
    }, 'DELETE', 204, 'deleted');
  }
}

/** Invoke Netlify's cancelDeploy operation. */
export class CancelDeployOperation implements Mutation<CancelDeployInput, Deploy> {
  /** Bind a validated client. */
  constructor(private readonly client: NetlifyClient) {}
  /** Return the manifest operation definition. */
  definition() { return CancelDeployDefinition; }
  /** Use the stable Dex call identity for repeated attempts. */
  idempotencyKey(callId: string) { return callId; }
  /** Validate resource identifiers and classify one provider response. */
  async invoke(call: Call, input: CancelDeployInput): Promise<QueryAttempt<Deploy>> {
    if (!input.deployId?.trim()) {
      return newQueryBranch('defect', emptyDeploy, {}, {
        kind: 'VALIDATION', provider: 'netlify', operation: 'cancelDeploy', message: 'deployId is required',
      });
    }
    return this.client.request(call, 'cancelDeploy', `/deploys/${goPathEscape(input.deployId)}/cancel`, emptyDeploy, true, body => readDeploy(body), 'POST', 201, 'cancelled');
  }
}

const emptySite: Site = { id: '', name: '', url: '', admin_url: '' };
const emptyDeploy: Deploy = { id: '', site_id: '', state: '', url: '' };

function readSite(body: Uint8Array): Site {
  const site = decodeSite(JSON.parse(Buffer.from(body).toString('utf8')));
  if (!site.id) throw new Error('missing site ID');
  return site;
}

function readDeploy(body: Uint8Array): Deploy {
  const document = object(JSON.parse(Buffer.from(body).toString('utf8')));
  const deploy = decodeDeploy(document);
  if (!deploy.id || document.error != null) throw new Error('invalid deploy receipt');
  return deploy;
}

function newQueryValidation(): QueryAttempt<DeploysPage> {
  const failure = { kind: 'VALIDATION' as const, provider: 'netlify', operation: 'listDeploys', message: 'siteId is required' };
  return newQueryBranch('defect', emptyDeploys, {}, failure);
}
function goPathEscape(value: string): string { return encodeURIComponent(value).replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`).replace(/%(?:24|26|2B|3A|3D|40)/g, escape => String.fromCharCode(Number.parseInt(escape.slice(1), 16))); }
function decodeArray<Item>(body: Uint8Array, decode: (value: unknown) => Item): Item[] {
  const document: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
  if (!Array.isArray(document)) throw new Error('expected array');
  return document.map(decode);
}
function object(value: unknown): Record<string, unknown> {
  if (value === null) return {};
  if (typeof value !== 'object' || Array.isArray(value)) throw new Error('expected object');
  return value as Record<string, unknown>;
}
function field(value: Record<string, unknown>, name: string): string {
  const selected = value[name];
  if (selected === undefined || selected === null) return '';
  if (typeof selected !== 'string') throw new Error('expected string');
  return selected;
}
function decodeSite(value: unknown): Site {
  const source = object(value);
  return { id: field(source, 'id'), name: field(source, 'name'), url: field(source, 'url'), admin_url: field(source, 'admin_url') };
}
function decodeDeploy(value: unknown): Deploy {
  const source = object(value);
  return { id: field(source, 'id'), site_id: field(source, 'site_id'), state: field(source, 'state'), url: field(source, 'url') };
}
