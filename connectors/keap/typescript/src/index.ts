// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection, newConnection, newConnectionWithOperations } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export { KeapClient, GetContactOperation, type KeapClientOptions } from './client.js';
export {
  ListContactsOperation,
  GetCompanyOperation,
  ListCompaniesOperation,
  GetContactNoteOperation,
  ListContactNotesOperation,
  ListContactTagsOperation,
  GetOrderOperation,
  ListOrdersOperation,
  GetProductOperation,
  ListProductsOperation,
  ListEmailsOperation,
  ListFilesOperation,
} from './queries.js';
export {
  UpsertContactOperation,
  DeleteContactOperation,
  UpdateCompanyOperation,
  DeleteCompanyOperation,
  UpdateContactNoteOperation,
  DeleteContactNoteOperation,
  ApplyContactTagOperation,
  RemoveContactTagOperation,
  UpdateOrderTitleOperation,
  DeleteOrderOperation,
  UpdateProductOperation,
  DeleteProductOperation,
  DeleteEmailRecordOperation,
  DeleteFileOperation,
} from './mutations.js';
export {
  CreateCompanyOperation,
  CreateContactNoteOperation,
  CreateOrderOperation,
  CreateProductOperation,
  CreateEmailRecordOperation,
  SendEmailOperation,
} from './limited.js';
