// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CompanyNameInput,
  type CompanyProfile,
  type ContactNote,
  type CreateContactNoteInput,
  type CreateEmailRecordInput,
  type CreateOrderInput,
  type CreateProductInput,
  type EmailRecord,
  type EmailSendReceipt,
  type OrderProfile,
  type ProductProfile,
  type SendEmailInput,
  newCreateCompanyStep,
  newCreateContactNoteStep,
  newCreateOrderStep,
  newCreateProductStep,
  newCreateEmailRecordStep,
  newSendEmailStep,
} from '@superdurable/connector-keap';

const ConnectionName = 'keap';


/** Create a Keap company with a bounded resend budget. */
export class CreateCompanyFlow implements Flow<CompanyNameInput> {
  private readonly completed = new CreateCompanyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapCreateCompanyTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<CompanyNameInput> {
    const operation = newCreateCompanyStep<CompanyNameInput>({
      stepType: 'KeapCreateCompany',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Create a Keap company with a bounded resend budget." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class CreateCompanyCompleted implements Step<MutationResult<CompanyProfile>> {
  getStepType(): string { return 'KeapCreateCompanyCompleted'; }
  execute(context: Context, result: MutationResult<CompanyProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Add a note to a Keap contact with bounded sends. */
export class CreateContactNoteFlow implements Flow<CreateContactNoteInput> {
  private readonly completed = new CreateContactNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapCreateContactNoteTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<CreateContactNoteInput> {
    const operation = newCreateContactNoteStep<CreateContactNoteInput>({
      stepType: 'KeapCreateContactNote',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Add a note to a Keap contact with bounded sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class CreateContactNoteCompleted implements Step<MutationResult<ContactNote>> {
  getStepType(): string { return 'KeapCreateContactNoteCompleted'; }
  execute(context: Context, result: MutationResult<ContactNote>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create an order with one product and bounded sends. */
export class CreateOrderFlow implements Flow<CreateOrderInput> {
  private readonly completed = new CreateOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapCreateOrderTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<CreateOrderInput> {
    const operation = newCreateOrderStep<CreateOrderInput>({
      stepType: 'KeapCreateOrder',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Create an order with one product and bounded sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class CreateOrderCompleted implements Step<MutationResult<OrderProfile>> {
  getStepType(): string { return 'KeapCreateOrderCompleted'; }
  execute(context: Context, result: MutationResult<OrderProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a Keap product with bounded sends. */
export class CreateProductFlow implements Flow<CreateProductInput> {
  private readonly completed = new CreateProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapCreateProductTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<CreateProductInput> {
    const operation = newCreateProductStep<CreateProductInput>({
      stepType: 'KeapCreateProduct',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Create a Keap product with bounded sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class CreateProductCompleted implements Step<MutationResult<ProductProfile>> {
  getStepType(): string { return 'KeapCreateProductCompleted'; }
  execute(context: Context, result: MutationResult<ProductProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Record an email that was already sent outside Keap. */
export class CreateEmailRecordFlow implements Flow<CreateEmailRecordInput> {
  private readonly completed = new CreateEmailRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapCreateEmailRecordTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<CreateEmailRecordInput> {
    const operation = newCreateEmailRecordStep<CreateEmailRecordInput>({
      stepType: 'KeapCreateEmailRecord',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Record an email that was already sent outside Keap." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class CreateEmailRecordCompleted implements Step<MutationResult<EmailRecord>> {
  getStepType(): string { return 'KeapCreateEmailRecordCompleted'; }
  execute(context: Context, result: MutationResult<EmailRecord>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Send one email to one Keap contact with bounded sends. */
export class SendEmailFlow implements Flow<SendEmailInput> {
  private readonly completed = new SendEmailCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapSendEmailTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<SendEmailInput> {
    const operation = newSendEmailStep<SendEmailInput>({
      stepType: 'KeapSendEmail',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Send one email to one Keap contact with bounded sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class SendEmailCompleted implements Step<MutationResult<EmailSendReceipt>> {
  getStepType(): string { return 'KeapSendEmailCompleted'; }
  execute(context: Context, result: MutationResult<EmailSendReceipt>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
