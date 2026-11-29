// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { newConnectionWithOperations } from '../src/index.js';
import { Mock } from '../src/mock.js';
import { ContactInspectionFlow } from '../examples/contact-inspection/flow.js';

it('keeps contact-only scripted connections usable by existing Flows', () => {
  const original = new Mock('activecampaign').connection().operations;
  const connection = newConnectionWithOperations(
    {
      listContacts: () => original.listContacts(),
      getContact: () => original.getContact(),
    },
    { provider: 'activecampaign', name: 'activecampaign' },
  );
  expect(connection.operations.getContact()).toBe(original.getContact());
  expect(new ContactInspectionFlow(connection).getFlowType()).toBe('ActiveCampaignContactInspection');
  expect(() => connection.operations.getAccount()).toThrow('getAccount is not bound');
});

it('binds one membership operation on an existing contact-only connection', () => {
  const original = new Mock('activecampaign').connection().operations;
  const connection = newConnectionWithOperations(
    {
      listContacts: () => original.listContacts(),
      getContact: () => original.getContact(),
      subscribeContactToList: () => original.subscribeContactToList(),
    },
    { provider: 'activecampaign', name: 'activecampaign' },
  );
  expect(connection.operations.subscribeContactToList()).toBe(original.subscribeContactToList());
  expect(() => connection.operations.unsubscribeContactFromList()).toThrow('unsubscribeContactFromList is not bound');
});
