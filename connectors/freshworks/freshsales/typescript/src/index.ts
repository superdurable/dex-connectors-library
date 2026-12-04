// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection, newConnection, newConnectionWithOperations } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export { FreshsalesClient, GetContactOperation, ListContactViewsOperation, type FreshsalesClientOptions } from './client.js';
export {
  ListContactsOperation,
  ListAccountViewsOperation,
  GetAccountOperation,
  ListAccountsOperation,
  ListDealViewsOperation,
  GetDealOperation,
  ListDealsOperation,
  GetAppointmentOperation,
  ListAppointmentsOperation,
  GetSalesActivityOperation,
  ListSalesActivitiesOperation,
} from './queries.js';
export {
  UpdateContactOperation,
  DeleteContactOperation,
  UpdateAccountOperation,
  DeleteAccountOperation,
  UpdateDealOperation,
  DeleteDealOperation,
  UpdateNoteOperation,
  DeleteNoteOperation,
  UpdateAppointmentOperation,
  DeleteAppointmentOperation,
  UpdateSalesActivityOperation,
  DeleteSalesActivityOperation,
} from './mutations.js';
export {
  CreateContactOperation,
  CreateAccountOperation,
  CreateDealOperation,
  CreateNoteOperation,
  CreateAppointmentOperation,
  CreateSalesActivityOperation,
} from './limited.js';
