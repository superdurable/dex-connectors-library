// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { expect, it } from 'vitest';
import { UserPropertiesFlow } from '../examples/user-properties/flow.js';
import { newConnection, newConnectionWithOperations } from '../src/index.js';
import { Mock } from '../src/mock.js';

it('binds a scripted client that implements only the original user-property mutation', () => {
  const mock = new Mock('heap').connection();
  const operations = { setUserProperties: () => mock.operations.setUserProperties() };
  for (const bind of [newConnection, newConnectionWithOperations]) {
    const connection = bind(operations, mock.reference);
    expect(() => new Registry([new UserPropertiesFlow(connection)])).not.toThrow();
    expect(() => connection.operations.trackEvent()).toThrow(/trackEvent is not bound/);
  }
});
