// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { expect, it, vi } from 'vitest';
import type { Call } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import {
  CredentialMaterial,
  InMemoryObjectStore,
  LoadedProject,
} from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../src/project.js';

const key = { connectorId: 'spotify', connectionName: 'spotify-playlist-reader' };
const artistId = '0OdUWJ0sBjDrqHygGUXeCF';
const reference = { provider: 'spotify', name: key.connectionName };
const materials = {
  oauth_client_id: 'example-id',
  oauth_client_secret: 'example-secret',
  refresh_token: 'first-refresh',
  access_token: 'previous',
};

class CatalogAuthorization {
  readonly events: string[] = [];
  constructor(
    private readonly project: LoadedProject,
    private readonly expired: boolean,
    private readonly oversized: boolean,
    private readonly rejectReplacement: boolean,
  ) {}
  async send(request: ProviderRequest) {
    expect(request.url).toBe('https://api.spotify.com/v1/artists/' + artistId);
    if (request.headers?.Authorization === 'Bearer previous') {
      if (this.expired) {
        const { connection, material } = await this.project.connections.readCredentialMaterial(key);
        await this.project.connections.replaceCredential(
          key,
          connection.revision,
          new CredentialMaterial(material.credentials, new Date(Date.now() - 1000), 'oauth2'),
        );
      }
      this.events.push('reject');
      if (this.oversized) throw new BodyTooLargeError(401, {});
      return { status: 401, headers: {}, body: new Uint8Array() };
    }
    expect(request.headers?.Authorization).toBe('Bearer replacement');
    this.events.push('read');
    return {
      status: this.rejectReplacement ? 401 : 200,
      headers: {},
      body: Buffer.from(JSON.stringify({ id: artistId, name: 'Artist' })),
    };
  }
  async fetchToken(url: URL | string, options: RequestInit) {
    expect(String(url)).toBe('https://accounts.spotify.com/api/token');
    expect(options.method).toBe('POST');
    expect(new URLSearchParams(String(options.body)).get('refresh_token')).toBe('first-refresh');
    this.events.push('renew');
    return Response.json({
      access_token: 'replacement',
      refresh_token: 'new-refresh',
      scope: 'playlist-read-private',
      expires_in: 3600,
      token_type: 'Bearer',
    });
  }
}

it.each([
  { expired: true, oversized: false, rejected: false, branch: 'found', events: ['reject', 'renew', 'read'] },
  {
    expired: true,
    oversized: false,
    rejected: true,
    branch: 'authorizationRevoked',
    events: ['reject', 'renew', 'read'],
  },
  { expired: false, oversized: false, rejected: false, branch: 'authorizationRevoked', events: ['reject'] },
  { expired: true, oversized: true, rejected: false, branch: 'invalidResponse', events: ['reject'] },
])(
  'classifies a rejected project credential as $branch (expired=$expired, oversized=$oversized)',
  async (row) => {
    const project = new LoadedProject(
      {
        schemaVersion: 'connectors.dex.dev/project-configuration/v1alpha2',
        scope: { kind: 'live', projectId: 'spotify-tests' },
        revision: 1,
        operationConfigurations: [],
        triggerBindings: [],
        connections: [{ ...key, modulePath: 'spotify', provider: 'spotify', configuration: {} }],
      },
      undefined,
      new InMemoryObjectStore(),
      undefined,
      undefined,
    );
    await project.connections.replaceCredential(
      key,
      0,
      new CredentialMaterial(materials, undefined, 'oauth2'),
    );
    const exchange = new CatalogAuthorization(project, row.expired, row.oversized, row.rejected);
    vi.stubGlobal('fetch', exchange.fetchToken.bind(exchange));
    try {
      const connection = newProjectConnection(project, key.connectionName, {
        send: exchange.send.bind(exchange),
      });
      const call: Call = {
        id: randomUUID(),
        connection: reference,
        operation: { connectorId: 'spotify', operationId: 'getArtist' },
        context: {
          flowId: 'spotify-catalog',
          cancellationSignal: new AbortController().signal,
        } as Call['context'],
        reportProgress() {},
        writeText() {},
        hasProgressStream: () => false,
        hasTextStream: () => false,
      };
      const result = await connection.operations.getArtist().invoke(call, { artistId });
      expect(result.kind === 'branch' && result.branch).toBe(row.branch);
      expect(exchange.events).toEqual(row.events);
      const { material } = await project.connections.readCredentialMaterial(key);
      expect(material.credentials.access_token).toBe(
        row.events.includes('renew') ? 'replacement' : 'previous',
      );
      expect(material.credentials.refresh_token).toBe(
        row.events.includes('renew') ? 'new-refresh' : 'first-refresh',
      );
    } finally {
      vi.unstubAllGlobals();
    }
  },
);
