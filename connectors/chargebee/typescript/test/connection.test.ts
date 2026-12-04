// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { expect, it } from 'vitest';
import { SubscriptionInspectionFlow } from '../examples/subscription-inspection/flow.js';
import { newConnection, newConnectionWithOperations } from '../src/index.js';
import { Mock } from '../src/mock.js';

it('keeps subscription-only injected operations usable by the existing Flow', () => {
  const sample = new Mock('chargebee').connection();
  const operations = { getSubscription: () => sample.operations.getSubscription() };
  for (const bind of [newConnection, newConnectionWithOperations]) {
    const connection = bind(operations, sample.reference);
    expect(connection.operations).toBe(operations);
    new Registry([new SubscriptionInspectionFlow(connection)]);
  }
});
