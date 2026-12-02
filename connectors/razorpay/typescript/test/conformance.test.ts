// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { RazorpayClient } from '../src/client.js';
import { GetPaymentInputSchema, ListPaymentLinksInputSchema, GetPaymentLinkInputSchema, CreatePaymentLinkInputSchema, CancelPaymentLinkInputSchema, ListRefundsInputSchema, GetRefundInputSchema, CreateNormalRefundInputSchema, ListPaymentsInputSchema, CapturePaymentInputSchema, ListOrdersInputSchema, GetOrderInputSchema, CreateOrderInputSchema, type CancelPaymentLinkInput, type CapturePaymentInput, type CreateNormalRefundInput, type CreateOrderInput, type CreatePaymentLinkInput, type OrderSummary, type PaymentLinkSummary, type PaymentStatus, type RefundStatus } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/razorpay/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'razorpay', name: 'razorpay' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeRazorpay, '/api'));

async function invokeRazorpay(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { keyId: SecretString; keySecret: SecretString }]> = [[connection, { keyId: new SecretString('rzp_test_1234567890'), keySecret: new SecretString('sample-razorpay-secret') }]];
  const client = new RazorpayClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'razorpay', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  switch (scenario.operation) {
    case 'getPayment': return client.getPayment().invoke(call, GetPaymentInputSchema.parse(scenario.input));
    case 'listPaymentLinks': return client.listPaymentLinks().invoke(call, ListPaymentLinksInputSchema.parse(scenario.input));
    case 'getPaymentLink': return client.getPaymentLink().invoke(call, GetPaymentLinkInputSchema.parse(scenario.input));
    case 'createPaymentLink': {
      const input = CreatePaymentLinkInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.createPaymentLink(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<CreatePaymentLinkInput, PaymentLinkSummary>, call, input),
        error => error instanceof RetryError);
    }
    case 'cancelPaymentLink': {
      const input = CancelPaymentLinkInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.cancelPaymentLink(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<CancelPaymentLinkInput, PaymentLinkSummary>, call, input),
        error => error instanceof RetryError);
    }
    case 'listRefunds': return client.listRefunds().invoke(call, ListRefundsInputSchema.parse(scenario.input));
    case 'getRefund': return client.getRefund().invoke(call, GetRefundInputSchema.parse(scenario.input));
    case 'createNormalRefund': {
      const input = CreateNormalRefundInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.createNormalRefund(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<CreateNormalRefundInput, RefundStatus>, call, input),
        error => error instanceof RetryError);
    }
    case 'listPayments': return client.listPayments().invoke(call, ListPaymentsInputSchema.parse(scenario.input));
    case 'capturePayment': {
      const input = CapturePaymentInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.capturePayment(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<CapturePaymentInput, PaymentStatus>, call, input),
        error => error instanceof RetryError);
    }
    case 'listOrders': return client.listOrders().invoke(call, ListOrdersInputSchema.parse(scenario.input));
    case 'getOrder': return client.getOrder().invoke(call, GetOrderInputSchema.parse(scenario.input));
    case 'createOrder': {
      const input = CreateOrderInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.createOrder(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<CreateOrderInput, OrderSummary>, call, input),
        error => error instanceof RetryError);
    }
    default: throw new Error(`unknown Razorpay operation ${scenario.operation}`);
  }
}
