// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import {
  answerRecordedRequest,
  loadScenarios,
  ExchangeRecorder,
} from '../../../../../conformance/runners/typescript/connector_scenarios.js';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import {
  NetlifyClient,
  newConnection,
  type Connection,
  GetSiteInputSchema,
  GetDeployInputSchema,
  DeleteSiteInputSchema,
  CancelDeployInputSchema,
} from '../../src/index.js';
import { GetSiteFlow } from '../../examples/netlify-lookup/flow/getSite.js';
import { GetDeployFlow } from '../../examples/netlify-lookup/flow/getDeploy.js';
import { DeleteSiteFlow } from '../../examples/netlify-lookup/flow/deleteSite.js';
import { CancelDeployFlow } from '../../examples/netlify-lookup/flow/cancelDeploy.js';

const scenarios = loadScenarios(
  new URL('../../../../../conformance/connectors/netlify/scenarios.json', import.meta.url),
);
function bindExample<I>(
  FlowType: new (connection: Connection) => Flow<I>,
  schema: { parse(value: unknown): I },
) {
  return (connection: Connection) => {
    const flow = new FlowType(connection);
    return {
      flow,
      start: (client: Client, id: string, value: unknown) => client.startFlow(flow, id, schema.parse(value)),
    };
  };
}

const flows = {
  getSite: bindExample(GetSiteFlow, GetSiteInputSchema),
  getDeploy: bindExample(GetDeployFlow, GetDeployInputSchema),
  deleteSite: bindExample(DeleteSiteFlow, DeleteSiteInputSchema),
  cancelDeploy: bindExample(CancelDeployFlow, CancelDeployInputSchema),
};
it.each(Object.entries(flows))(
  'runs %s through a real Dex Worker',
  async (operation, bind) => {
    const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
    if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running Dex service');
    const scenario = scenarios.find(row => row.name === operation + '-success');
    if (!scenario) throw new Error('missing successful Go recording');
    const recorder = new ExchangeRecorder(scenario, '');
    const provider = new NetlifyClient(
      { baseUrl: 'http://127.0.0.1:8848' },
      {
        resolve: async () => ({
          accessToken: new SecretString('test-accesstoken'),
        }),
      },
      {
        send: (request) =>
          answerRecordedRequest(recorder, request, (before) => new ProviderTransportError(before)),
      },
    );
    const { flow, start } = bind(newConnection(provider, { provider: 'netlify', name: 'netlify' }));
    const registry = new Registry([flow]);
    const directory = await mkdtemp(join(tmpdir(), 'netlify-ts-'));
    const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
    const worker = new Worker(registry, cache, { serverAddress: address });
    const client = new Client(registry, cache, { serverAddress: address });
    try {
      await worker.start();
      await worker.waitPullRegistered({ timeoutMs: 30000 });
      const id = 'netlify-' + randomUUID();
      await start(client, id, scenario.input);
      const result = await client.waitForFlow(id, 30000);
      expect(result.status, result.errorMessage).toBe('completed');
      expect(result.singleOutput()).toEqual(scenario.expected.output);
      recorder.finish();
    } finally {
      await client.close();
      await worker.close();
      cache.close();
      await rm(directory, { recursive: true, force: true });
    }
  },
  60000,
);
