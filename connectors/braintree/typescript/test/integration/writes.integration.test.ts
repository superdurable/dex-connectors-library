// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, loadScenarios, type RecordedRequest, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';
import * as braintree from '../../src/index.js';
import { ConnectionName } from '../../examples/transaction-read/flow.js';
import * as limitedFlows from '../../examples/transaction-read/limited-flows.js';
import * as flows from '../../examples/transaction-read/write-flows.js';

it('runs Braintree writes and validates provider keys through Dex', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/braintree/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let activeScenario: Scenario;
  let recorder: ExchangeRecorder | undefined;
  const reference = { provider: 'braintree', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { publicKey: 'sample-public-key', privateKey: new SecretString('sample-private-key') }]]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-braintree-writes-'));
  await writeFile(join(directory, 'sample.pdf'), '%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF\n');
  const provider = new braintree.BraintreeClient({ baseUrl: 'http://127.0.0.1:8848', evidenceDirectory: directory }, credentials, {
    send: async request => {
      recorder ??= new ExchangeRecorder(await withFlowCallID(activeScenario, request), '');
      return answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
    },
  });
  const connection = braintree.newConnection(provider, reference);
  const deleteDisputeEvidence = new flows.DeleteDisputeEvidenceFlow(connection);
  const chargePaymentMethod = new flows.ChargePaymentMethodFlow(connection);
  const captureTransaction = new flows.CaptureTransactionFlow(connection);
  const voidTransaction = new flows.VoidTransactionFlow(connection);
  const refundTransaction = new flows.RefundTransactionFlow(connection);
  const deletePaymentMethodFromVault = new flows.DeletePaymentMethodFromVaultFlow(connection);
  const updateCustomer = new flows.UpdateCustomerFlow(connection);
  const deleteCustomer = new flows.DeleteCustomerFlow(connection);
  const acceptDispute = new limitedFlows.AcceptDisputeFlow(connection);
  const createDisputeTextEvidence = new limitedFlows.CreateDisputeTextEvidenceFlow(connection);
  const createDisputeFileEvidence = new limitedFlows.CreateDisputeFileEvidenceFlow(connection);
  const finalizeDispute = new limitedFlows.FinalizeDisputeFlow(connection);
  const vaultPaymentMethod = new limitedFlows.VaultPaymentMethodFlow(connection);
  const updateCreditCardCardholderName = new limitedFlows.UpdateCreditCardCardholderNameFlow(connection);
  const updateCreditCardExpirationDate = new limitedFlows.UpdateCreditCardExpirationDateFlow(connection);
  const updateCreditCardBillingAddress = new limitedFlows.UpdateCreditCardBillingAddressFlow(connection);
  const createCustomer = new limitedFlows.CreateCustomerFlow(connection);
  const registry = new Registry([
    deleteDisputeEvidence,
    chargePaymentMethod,
    captureTransaction,
    voidTransaction,
    refundTransaction,
    deletePaymentMethodFromVault,
    updateCustomer,
    deleteCustomer,
    acceptDispute,
    createDisputeTextEvidence,
    createDisputeFileEvidence,
    finalizeDispute,
    vaultPaymentMethod,
    updateCreditCardCardholderName,
    updateCreditCardExpirationDate,
    updateCreditCardBillingAddress,
    createCustomer,
  ]);
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(deleteDisputeEvidence, braintree.DeleteDisputeEvidenceInputSchema.parse, byName.get('deleteDisputeEvidence-success')!);
    await verify(chargePaymentMethod, braintree.ChargePaymentMethodInputSchema.parse, byName.get('chargePaymentMethod-success')!);
    await verify(captureTransaction, braintree.CaptureTransactionInputSchema.parse, byName.get('captureTransaction-success')!);
    await verify(voidTransaction, braintree.GetTransactionInputSchema.parse, byName.get('voidTransaction-success')!);
    await verify(refundTransaction, braintree.RefundTransactionInputSchema.parse, byName.get('refundTransaction-success')!);
    await verify(deletePaymentMethodFromVault, braintree.GetPaymentMethodInputSchema.parse, byName.get('deletePaymentMethodFromVault-success')!);
    await verify(updateCustomer, braintree.UpdateCustomerInputSchema.parse, byName.get('updateCustomer-success')!);
    await verify(deleteCustomer, braintree.GetCustomerInputSchema.parse, byName.get('deleteCustomer-success')!);
    await verify(chargePaymentMethod, braintree.ChargePaymentMethodInputSchema.parse, byName.get('chargePaymentMethod-serverFailureThenSuccess')!);
    await verify(captureTransaction, braintree.CaptureTransactionInputSchema.parse, byName.get('captureTransaction-serverFailureThenSuccess')!);
    await verify(voidTransaction, braintree.GetTransactionInputSchema.parse, byName.get('voidTransaction-serverFailureThenSuccess')!);
    await verify(refundTransaction, braintree.RefundTransactionInputSchema.parse, byName.get('refundTransaction-serverFailureThenSuccess')!);
    await verify(captureTransaction, braintree.CaptureTransactionInputSchema.parse, byName.get('captureTransaction-full-amount')!);
    await verify(refundTransaction, braintree.RefundTransactionInputSchema.parse, byName.get('refundTransaction-full-amount')!);
    await verify(updateCustomer, braintree.UpdateCustomerInputSchema.parse, byName.get('updateCustomer-clears-contact-fields')!);
    await verify(acceptDispute, braintree.GetDisputeInputSchema.parse, byName.get('acceptDispute-success')!);
    await verify(createDisputeTextEvidence, braintree.CreateDisputeTextEvidenceInputSchema.parse, byName.get('createDisputeTextEvidence-success')!);
    await verify(createDisputeFileEvidence, braintree.CreateDisputeFileEvidenceInputSchema.parse, byName.get('createDisputeFileEvidence-success')!);
    await verify(finalizeDispute, braintree.GetDisputeInputSchema.parse, byName.get('finalizeDispute-success')!);
    await verify(vaultPaymentMethod, braintree.VaultPaymentMethodInputSchema.parse, byName.get('vaultPaymentMethod-success')!);
    await verify(updateCreditCardCardholderName, braintree.UpdateCreditCardCardholderNameInputSchema.parse, byName.get('updateCreditCardCardholderName-success')!);
    await verify(updateCreditCardExpirationDate, braintree.UpdateCreditCardExpirationDateInputSchema.parse, byName.get('updateCreditCardExpirationDate-success')!);
    await verify(updateCreditCardBillingAddress, braintree.UpdateCreditCardBillingAddressInputSchema.parse, byName.get('updateCreditCardBillingAddress-success')!);
    await verify(createCustomer, braintree.CreateCustomerInputSchema.parse, byName.get('createCustomer-success')!);
    await verify(acceptDispute, braintree.GetDisputeInputSchema.parse, byName.get('acceptDispute-unknownThenConfirmed')!);
    await verify(createCustomer, braintree.CreateCustomerInputSchema.parse, byName.get('createCustomer-unavailableThenSuccess')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    activeScenario = scenario;
    recorder = undefined;
    const id = `braintree-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    const activeRecorder = recorder as ExchangeRecorder | undefined;
    if (!activeRecorder) throw new Error('Braintree Flow sent no request');
    activeRecorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);

async function withFlowCallID(scenario: Scenario, request: RecordedRequest): Promise<Scenario> {
  const body = Buffer.from(request.body ?? '');
  const headers = Object.entries(request.headers ?? {});
  const contentType = headers.find(([name]) => name.toLowerCase() === 'content-type')?.[1];
  let operations = body.toString('utf8');
  if (typeof contentType === 'string' && contentType.startsWith('multipart/')) {
    const form = await new Response(new Uint8Array(body), { headers: { 'Content-Type': contentType } }).formData();
    operations = String(form.get('operations'));
  }
  const id = (JSON.parse(operations) as { variables: { input: { clientMutationId: string } } }).variables.input.clientMutationId;
  expect(id).toMatch(/^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/);
  const fixture = structuredClone(scenario);
  for (const exchange of fixture.exchanges) {
    const requestBody = exchange.requestBody as {
      $multipart?: { bodyBase64: string }[];
      variables?: { input?: Record<string, unknown> };
    };
    if (requestBody.$multipart) {
      const part = requestBody.$multipart[0];
      if (!part) throw new Error('Braintree fixture has no multipart operations');
      const operations = JSON.parse(Buffer.from(part.bodyBase64, 'base64').toString('utf8')) as {
        variables: { input: Record<string, unknown> };
      };
      replaceProviderCallID(operations.variables.input, id);
      part.bodyBase64 = Buffer.from(JSON.stringify(operations)).toString('base64');
    } else if (requestBody.variables?.input) {
      replaceProviderCallID(requestBody.variables.input, id);
    }
  }
  return fixture;
}

function replaceProviderCallID(input: Record<string, unknown>, id: string): void {
  if ('apiRequestKey' in input) input.apiRequestKey = id;
  input.clientMutationId = id;
}
