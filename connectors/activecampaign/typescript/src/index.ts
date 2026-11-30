// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export {
  ActiveCampaignClient,
  ListAccountsOperation,
  GetAccountOperation,
  ListTagsOperation,
  GetTagOperation,
  ListListsOperation,
  GetListOperation,
  ListDealNotesOperation,
  GetDealNoteOperation,
  UpdateAccountOperation,
  UpdateAccountContactOperation,
  UpdateConnectionOperation,
  UpdateContactOperation,
  SyncContactOperation,
  UpdateDealOperation,
  UpdateDealNoteOperation,
  UpdateEcommerceCustomerOperation,
  UpdateTagOperation,
  CreateAccountOperation,
  CreateAccountContactOperation,
  CreateConnectionOperation,
  CreateDealOperation,
  CreateDealNoteOperation,
  CreateEcommerceCustomerOperation,
  CreateTagOperation,
  UpsertEcommerceOrderOperation,
  ApplyTagToContactOperation,
  RemoveTagFromContactOperation,
  SubscribeContactToListOperation,
  UnsubscribeContactFromListOperation,
  DeleteAccountOperation,
  DeleteAccountContactOperation,
  DeleteConnectionOperation,
  DeleteDealOperation,
  DeleteEcommerceCustomerOperation,
  DeleteTagOperation,
  ListDealsOperation,
  GetDealOperation,
  ListEcommerceCustomersOperation,
  GetEcommerceCustomerOperation,
  ListEcommerceOrdersOperation,
  GetEcommerceOrderOperation,
  ListEcommerceOrderProductsOperation,
  GetEcommerceOrderProductOperation,
  ListProductsForEcommerceOrderOperation,
  ListAccountContactsOperation,
  GetAccountContactOperation,
  ListContactListMembershipsOperation,
  ListContactTagsOperation,
  ListConnectionsOperation,
  GetConnectionOperation,
  GetContactOperation,
  ListContactsOperation,
  type ActiveCampaignClientOptions,
} from './client.js';

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection, type Operations } from './generated/connection.js';

type ContactOperations = Pick<Operations, 'listContacts' | 'getContact'> & Partial<Operations>;

/** Bind a provider client or the operations implemented by a scripted client. */
export function newConnection(client: ContactOperations, reference: ConnectionRef): Connection {
  return newConnectionWithOperations(client, reference);
}

/** Bind scripted operations, including connections with only the two original contact Queries. */
export function newConnectionWithOperations(
  operations: ContactOperations,
  reference: ConnectionRef,
): Connection {
  if (
    !operations ||
    typeof operations.listContacts !== 'function' ||
    typeof operations.getContact !== 'function'
  )
    throw new TypeError('ActiveCampaign contact operations are required');
  if (
    operations.listAccounts &&
    operations.getAccount &&
    operations.listTags &&
    operations.getTag &&
    operations.listLists &&
    operations.getList &&
    operations.listDealNotes &&
    operations.getDealNote &&
    operations.listAccountContacts &&
    operations.getAccountContact &&
    operations.listContactListMemberships &&
    operations.listContactTags &&
    operations.listConnections &&
    operations.getConnection &&
    operations.listDeals &&
    operations.getDeal &&
    operations.listEcommerceCustomers &&
    operations.getEcommerceCustomer &&
    operations.listEcommerceOrders &&
    operations.getEcommerceOrder &&
    operations.listEcommerceOrderProducts &&
    operations.getEcommerceOrderProduct &&
    operations.listProductsForEcommerceOrder &&
    operations.deleteAccount &&
    operations.deleteAccountContact &&
    operations.deleteConnection &&
    operations.deleteDeal &&
    operations.deleteEcommerceCustomer &&
    operations.deleteTag &&
    operations.updateAccount &&
    operations.updateAccountContact &&
    operations.updateConnection &&
    operations.updateContact &&
    operations.syncContact &&
    operations.updateDeal &&
    operations.updateDealNote &&
    operations.updateEcommerceCustomer &&
    operations.updateTag &&
    operations.createAccount &&
    operations.createAccountContact &&
    operations.createConnection &&
    operations.createDeal &&
    operations.createDealNote &&
    operations.createEcommerceCustomer &&
    operations.createTag &&
    operations.upsertEcommerceOrder &&
    operations.applyTagToContact &&
    operations.removeTagFromContact &&
    operations.subscribeContactToList &&
    operations.unsubscribeContactFromList
  )
    return new Connection(reference, operations as Operations);
  return new Connection(reference, {
    listContacts: () => operations.listContacts(),
    getContact: () => operations.getContact(),
    listAccounts: () => {
      if (!operations.listAccounts)
        throw new TypeError('listAccounts is not bound to this ActiveCampaign connection');
      return operations.listAccounts();
    },
    getAccount: () => {
      if (!operations.getAccount)
        throw new TypeError('getAccount is not bound to this ActiveCampaign connection');
      return operations.getAccount();
    },
    listTags: () => {
      if (!operations.listTags)
        throw new TypeError('listTags is not bound to this ActiveCampaign connection');
      return operations.listTags();
    },
    getTag: () => {
      if (!operations.getTag) throw new TypeError('getTag is not bound to this ActiveCampaign connection');
      return operations.getTag();
    },
    listLists: () => {
      if (!operations.listLists)
        throw new TypeError('listLists is not bound to this ActiveCampaign connection');
      return operations.listLists();
    },
    getList: () => {
      if (!operations.getList) throw new TypeError('getList is not bound to this ActiveCampaign connection');
      return operations.getList();
    },
    listDealNotes: () => {
      if (!operations.listDealNotes)
        throw new TypeError('listDealNotes is not bound to this ActiveCampaign connection');
      return operations.listDealNotes();
    },
    listAccountContacts: () => {
      if (!operations.listAccountContacts)
        throw new TypeError('listAccountContacts is not bound to this ActiveCampaign connection');
      return operations.listAccountContacts();
    },
    getAccountContact: () => {
      if (!operations.getAccountContact)
        throw new TypeError('getAccountContact is not bound to this ActiveCampaign connection');
      return operations.getAccountContact();
    },
    listContactListMemberships: () => {
      if (!operations.listContactListMemberships)
        throw new TypeError('listContactListMemberships is not bound to this ActiveCampaign connection');
      return operations.listContactListMemberships();
    },
    listContactTags: () => {
      if (!operations.listContactTags)
        throw new TypeError('listContactTags is not bound to this ActiveCampaign connection');
      return operations.listContactTags();
    },
    listConnections: () => {
      if (!operations.listConnections)
        throw new TypeError('listConnections is not bound to this ActiveCampaign connection');
      return operations.listConnections();
    },
    getConnection: () => {
      if (!operations.getConnection)
        throw new TypeError('getConnection is not bound to this ActiveCampaign connection');
      return operations.getConnection();
    },
    listDeals: () => {
      if (!operations.listDeals)
        throw new TypeError('listDeals is not bound to this ActiveCampaign connection');
      return operations.listDeals();
    },
    getDeal: () => {
      if (!operations.getDeal) throw new TypeError('getDeal is not bound to this ActiveCampaign connection');
      return operations.getDeal();
    },
    listEcommerceCustomers: () => {
      if (!operations.listEcommerceCustomers)
        throw new TypeError('listEcommerceCustomers is not bound to this ActiveCampaign connection');
      return operations.listEcommerceCustomers();
    },
    getEcommerceCustomer: () => {
      if (!operations.getEcommerceCustomer)
        throw new TypeError('getEcommerceCustomer is not bound to this ActiveCampaign connection');
      return operations.getEcommerceCustomer();
    },
    listEcommerceOrders: () => {
      if (!operations.listEcommerceOrders)
        throw new TypeError('listEcommerceOrders is not bound to this ActiveCampaign connection');
      return operations.listEcommerceOrders();
    },
    getEcommerceOrder: () => {
      if (!operations.getEcommerceOrder)
        throw new TypeError('getEcommerceOrder is not bound to this ActiveCampaign connection');
      return operations.getEcommerceOrder();
    },
    listEcommerceOrderProducts: () => {
      if (!operations.listEcommerceOrderProducts)
        throw new TypeError('listEcommerceOrderProducts is not bound to this ActiveCampaign connection');
      return operations.listEcommerceOrderProducts();
    },
    getEcommerceOrderProduct: () => {
      if (!operations.getEcommerceOrderProduct)
        throw new TypeError('getEcommerceOrderProduct is not bound to this ActiveCampaign connection');
      return operations.getEcommerceOrderProduct();
    },
    listProductsForEcommerceOrder: () => {
      if (!operations.listProductsForEcommerceOrder)
        throw new TypeError('listProductsForEcommerceOrder is not bound to this ActiveCampaign connection');
      return operations.listProductsForEcommerceOrder();
    },
    deleteAccount: () => {
      if (!operations.deleteAccount)
        throw new TypeError('deleteAccount is not bound to this ActiveCampaign connection');
      return operations.deleteAccount();
    },
    deleteAccountContact: () => {
      if (!operations.deleteAccountContact)
        throw new TypeError('deleteAccountContact is not bound to this ActiveCampaign connection');
      return operations.deleteAccountContact();
    },
    deleteConnection: () => {
      if (!operations.deleteConnection)
        throw new TypeError('deleteConnection is not bound to this ActiveCampaign connection');
      return operations.deleteConnection();
    },
    deleteDeal: () => {
      if (!operations.deleteDeal)
        throw new TypeError('deleteDeal is not bound to this ActiveCampaign connection');
      return operations.deleteDeal();
    },
    deleteEcommerceCustomer: () => {
      if (!operations.deleteEcommerceCustomer)
        throw new TypeError('deleteEcommerceCustomer is not bound to this ActiveCampaign connection');
      return operations.deleteEcommerceCustomer();
    },
    deleteTag: () => {
      if (!operations.deleteTag)
        throw new TypeError('deleteTag is not bound to this ActiveCampaign connection');
      return operations.deleteTag();
    },
    updateAccount: () => {
      if (!operations.updateAccount)
        throw new TypeError('updateAccount is not bound to this ActiveCampaign connection');
      return operations.updateAccount();
    },
    updateAccountContact: () => {
      if (!operations.updateAccountContact)
        throw new TypeError('updateAccountContact is not bound to this ActiveCampaign connection');
      return operations.updateAccountContact();
    },
    updateConnection: () => {
      if (!operations.updateConnection)
        throw new TypeError('updateConnection is not bound to this ActiveCampaign connection');
      return operations.updateConnection();
    },
    updateContact: () => {
      if (!operations.updateContact)
        throw new TypeError('updateContact is not bound to this ActiveCampaign connection');
      return operations.updateContact();
    },
    syncContact: () => {
      if (!operations.syncContact)
        throw new TypeError('syncContact is not bound to this ActiveCampaign connection');
      return operations.syncContact();
    },
    updateDeal: () => {
      if (!operations.updateDeal)
        throw new TypeError('updateDeal is not bound to this ActiveCampaign connection');
      return operations.updateDeal();
    },
    updateDealNote: () => {
      if (!operations.updateDealNote)
        throw new TypeError('updateDealNote is not bound to this ActiveCampaign connection');
      return operations.updateDealNote();
    },
    updateEcommerceCustomer: () => {
      if (!operations.updateEcommerceCustomer)
        throw new TypeError('updateEcommerceCustomer is not bound to this ActiveCampaign connection');
      return operations.updateEcommerceCustomer();
    },
    updateTag: () => {
      if (!operations.updateTag)
        throw new TypeError('updateTag is not bound to this ActiveCampaign connection');
      return operations.updateTag();
    },
    createAccount: () => {
      if (!operations.createAccount)
        throw new TypeError('createAccount is not bound to this ActiveCampaign connection');
      return operations.createAccount();
    },
    createAccountContact: () => {
      if (!operations.createAccountContact)
        throw new TypeError('createAccountContact is not bound to this ActiveCampaign connection');
      return operations.createAccountContact();
    },
    createConnection: () => {
      if (!operations.createConnection)
        throw new TypeError('createConnection is not bound to this ActiveCampaign connection');
      return operations.createConnection();
    },
    createDeal: () => {
      if (!operations.createDeal)
        throw new TypeError('createDeal is not bound to this ActiveCampaign connection');
      return operations.createDeal();
    },
    createDealNote: () => {
      if (!operations.createDealNote)
        throw new TypeError('createDealNote is not bound to this ActiveCampaign connection');
      return operations.createDealNote();
    },
    createEcommerceCustomer: () => {
      if (!operations.createEcommerceCustomer)
        throw new TypeError('createEcommerceCustomer is not bound to this ActiveCampaign connection');
      return operations.createEcommerceCustomer();
    },
    createTag: () => {
      if (!operations.createTag)
        throw new TypeError('createTag is not bound to this ActiveCampaign connection');
      return operations.createTag();
    },
    upsertEcommerceOrder: () => {
      if (!operations.upsertEcommerceOrder)
        throw new TypeError('upsertEcommerceOrder is not bound to this ActiveCampaign connection');
      return operations.upsertEcommerceOrder();
    },

    applyTagToContact: () => {
      if (!operations.applyTagToContact)
        throw new TypeError('applyTagToContact is not bound to this ActiveCampaign connection');
      return operations.applyTagToContact();
    },

    removeTagFromContact: () => {
      if (!operations.removeTagFromContact)
        throw new TypeError('removeTagFromContact is not bound to this ActiveCampaign connection');
      return operations.removeTagFromContact();
    },

    subscribeContactToList: () => {
      if (!operations.subscribeContactToList)
        throw new TypeError('subscribeContactToList is not bound to this ActiveCampaign connection');
      return operations.subscribeContactToList();
    },

    unsubscribeContactFromList: () => {
      if (!operations.unsubscribeContactFromList)
        throw new TypeError('unsubscribeContactFromList is not bound to this ActiveCampaign connection');
      return operations.unsubscribeContactFromList();
    },
    getDealNote: () => {
      if (!operations.getDealNote)
        throw new TypeError('getDealNote is not bound to this ActiveCampaign connection');
      return operations.getDealNote();
    },
  });
}
