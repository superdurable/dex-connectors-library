// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, test } from 'vitest';
import { newConnection, newConnectionWithOperations } from '../src/index.js';
import { Mock } from '../src/mock.js';

test('email-only applications retain their connection bindings', () => {
  const mock = new Mock('customerio');
  const reference = mock.connection().reference;
  const email = { getCustomersByEmail: () => mock.getCustomersByEmail() };
  expect(newConnection(email, reference).operations.getCustomersByEmail()).toBe(mock.getCustomersByEmail());
  const operations = { ...email, getCampaign: () => mock.getCampaign() };
  expect(newConnectionWithOperations(operations, reference).operations.getCampaign()).toBe(
    mock.getCampaign(),
  );
});
