// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  goTo,
  gracefulComplete,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  exactIntegerJSONCodec,
  type CreateAccountInput,
  newCreateAccountStep,
  type CreateAccountContactInput,
  newCreateAccountContactStep,
  type CreateConnectionInput,
  newCreateConnectionStep,
  type CreateDealInput,
  newCreateDealStep,
  type CreateDealNoteInput,
  newCreateDealNoteStep,
  type CreateEcommerceCustomerInput,
  newCreateEcommerceCustomerStep,
  type CreateTagInput,
  newCreateTagStep,
} from '@superdurable/connector-activecampaign';

/** Supply exactly one creation input. */
export interface CreationRequest {
  createAccount?: CreateAccountInput;
  createAccountContact?: CreateAccountContactInput;
  createConnection?: CreateConnectionInput;
  createDeal?: CreateDealInput;
  createDealNote?: CreateDealNoteInput;
  createEcommerceCustomer?: CreateEcommerceCustomerInput;
  createTag?: CreateTagInput;
}
const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Select the creation Step from the populated request field."
class SelectCreation implements Step<CreationRequest> {
  readonly inputCodec = exactIntegerJSONCodec<CreationRequest>();
  getStepType(): string {
    return 'SelectCreation';
  }
  execute(_context: Context, input: CreationRequest): StepDecision {
    if (Object.values(input).filter((value) => value != null).length !== 1)
      throw new Error('supply exactly one creation input');
    if (input.createAccount) return goTo(new StepRef('CreateAccount'), input.createAccount);
    if (input.createAccountContact)
      return goTo(new StepRef('CreateAccountContact'), input.createAccountContact);
    if (input.createConnection) return goTo(new StepRef('CreateConnection'), input.createConnection);
    if (input.createDeal) return goTo(new StepRef('CreateDeal'), input.createDeal);
    if (input.createDealNote) return goTo(new StepRef('CreateDealNote'), input.createDealNote);
    if (input.createEcommerceCustomer)
      return goTo(new StepRef('CreateEcommerceCustomer'), input.createEcommerceCustomer);
    if (input.createTag) return goTo(new StepRef('CreateTag'), input.createTag);
    throw new Error('missing creation input');
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Return the provider-confirmed resource ID and Dex call identity."
class ReturnCreationReceipt implements Step<MutationResult<unknown>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<unknown>>();
  getStepType(): string {
    return 'ReturnCreationReceipt';
  }
  execute(_context: Context, result: MutationResult<unknown>): StepDecision {
    return gracefulComplete(result.receipt);
  }
}

/** Create a CRM record and return its provider receipt. */
export class ResourceCreationFlow implements Flow<CreationRequest> {
  private readonly start = new SelectCreation();
  private readonly complete = new ReturnCreationReceipt();
  private readonly createAccount;
  private readonly createAccountContact;
  private readonly createConnection;
  private readonly createDeal;
  private readonly createDealNote;
  private readonly createEcommerceCustomer;
  private readonly createTag;
  /** Bind each operation to the project's ActiveCampaign connection. */
  constructor(connection: Connection) {
    this.createAccount = newCreateAccountStep<CreateAccountInput>({
      stepType: 'CreateAccount',
      inputCodec: exactIntegerJSONCodec<CreateAccountInput>(),
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      created: new StepRef('ReturnCreationReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Create a named CRM account.',
      },
    });
    this.createAccountContact = newCreateAccountContactStep<CreateAccountContactInput>({
      stepType: 'CreateAccountContact',
      inputCodec: exactIntegerJSONCodec<CreateAccountContactInput>(),
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      created: new StepRef('ReturnCreationReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Associate a contact with an account.',
      },
    });
    this.createConnection = newCreateConnectionStep<CreateConnectionInput>({
      stepType: 'CreateConnection',
      inputCodec: exactIntegerJSONCodec<CreateConnectionInput>(),
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      created: new StepRef('ReturnCreationReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Create an ecommerce store connection.',
      },
    });
    this.createDeal = newCreateDealStep<CreateDealInput>({
      stepType: 'CreateDeal',
      inputCodec: exactIntegerJSONCodec<CreateDealInput>(),
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      created: new StepRef('ReturnCreationReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Create a deal in the selected pipeline stage.',
      },
    });
    this.createDealNote = newCreateDealNoteStep<CreateDealNoteInput>({
      stepType: 'CreateDealNote',
      inputCodec: exactIntegerJSONCodec<CreateDealNoteInput>(),
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      created: new StepRef('ReturnCreationReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Attach a note to the selected deal.',
      },
    });
    this.createEcommerceCustomer = newCreateEcommerceCustomerStep<CreateEcommerceCustomerInput>({
      stepType: 'CreateEcommerceCustomer',
      inputCodec: exactIntegerJSONCodec<CreateEcommerceCustomerInput>(),
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      created: new StepRef('ReturnCreationReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Create a customer for an ecommerce connection.',
      },
    });
    this.createTag = newCreateTagStep<CreateTagInput>({
      stepType: 'CreateTag',
      inputCodec: exactIntegerJSONCodec<CreateTagInput>(),
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      created: new StepRef('ReturnCreationReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Create a contact tag.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignResourceCreationTypeScript';
  }
  /** Register the operation routes and receipt Step. */
  getSteps(): StepList<CreationRequest> {
    return StepList.startStep(this.start).otherSteps(
      this.createAccount,
      this.createAccountContact,
      this.createConnection,
      this.createDeal,
      this.createDealNote,
      this.createEcommerceCustomer,
      this.createTag,
      this.complete,
    );
  }
  /** The selected Step receives the typed provider request. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
