// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCreateAttributeStep,
  newCreateContactStep,
  newCreateSenderStep,
  newDeleteAttributeStep,
  newDeleteContactStep,
  newDeleteSenderStep,
  newListAttributesStep,
  newListContactsStep,
  newListSendersStep,
  newSendEmailStep,
  newSendTemplateEmailStep,
  newUpdateAttributeStep,
  newUpdateContactStep,
  newUpdateSenderStep,
  type AttributeChangeResult,
  type AttributesList,
  type Connection,
  type ContactChangeResult,
  type ContactWriteResult,
  type ContactsList,
  type CreateAttributeInput,
  type CreateContactInput,
  type CreateSenderInput,
  type DeleteAttributeInput,
  type DeleteContactInput,
  type DeleteSenderInput,
  type EmailSendResult,
  type ListAttributesInput,
  type ListContactsInput,
  type ListSendersInput,
  type SendEmailInput,
  type SendTemplateEmailInput,
  type SenderChangeResult,
  type SendersList,
  type UpdateAttributeInput,
  type UpdateContactInput,
  type UpdateSenderInput,
} from '@superdurable/connector-brevo';

const ConnectionName = 'brevo-contacts';


/** Create a contact by email without updating an existing contact. */
export class CreateContactFlow implements Flow<CreateContactInput> {
  private readonly completed = new CreateContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoCreateContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateContactInput> {
    const operation = newCreateContactStep<CreateContactInput>({
      stepType: 'BrevoCreateContact',
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "Create a contact by email without updating an existing contact." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the created result."
class CreateContactCompleted implements Step<MutationResult<ContactWriteResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactWriteResult>>();
  getStepType(): string { return 'BrevoCreateContactCompleted'; }
  execute(_context: Context, result: MutationResult<ContactWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of contact IDs and emails. */
export class ListContactsFlow implements Flow<ListContactsInput> {
  private readonly completed = new ListContactsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoListContactsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListContactsInput> {
    const operation = newListContactsStep<ListContactsInput>({
      stepType: 'BrevoListContacts',
      inputCodec: exactIntegerJSONCodec<ListContactsInput>(),
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "List one page of contact IDs and emails." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the listed result."
class ListContactsCompleted implements Step<QueryResult<ContactsList>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ContactsList>>();
  getStepType(): string { return 'BrevoListContactsCompleted'; }
  execute(_context: Context, result: QueryResult<ContactsList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set absolute attributes on a contact identified by email. */
export class UpdateContactFlow implements Flow<UpdateContactInput> {
  private readonly completed = new UpdateContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoUpdateContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateContactInput> {
    const operation = newUpdateContactStep<UpdateContactInput>({
      stepType: 'BrevoUpdateContact',
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "Set absolute attributes on a contact identified by email." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the updated result."
class UpdateContactCompleted implements Step<MutationResult<ContactChangeResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactChangeResult>>();
  getStepType(): string { return 'BrevoUpdateContactCompleted'; }
  execute(_context: Context, result: MutationResult<ContactChangeResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a contact identified by email. */
export class DeleteContactFlow implements Flow<DeleteContactInput> {
  private readonly completed = new DeleteContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoDeleteContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteContactInput> {
    const operation = newDeleteContactStep<DeleteContactInput>({
      stepType: 'BrevoDeleteContact',
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "Delete a contact identified by email." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the deleted result."
class DeleteContactCompleted implements Step<MutationResult<ContactChangeResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactChangeResult>>();
  getStepType(): string { return 'BrevoDeleteContactCompleted'; }
  execute(_context: Context, result: MutationResult<ContactChangeResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List contact attribute names, categories, and types. */
export class ListAttributesFlow implements Flow<ListAttributesInput> {
  private readonly completed = new ListAttributesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoListAttributesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListAttributesInput> {
    const operation = newListAttributesStep<ListAttributesInput>({
      stepType: 'BrevoListAttributes',
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "List contact attribute names, categories, and types." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the listed result."
class ListAttributesCompleted implements Step<QueryResult<AttributesList>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<AttributesList>>();
  getStepType(): string { return 'BrevoListAttributesCompleted'; }
  execute(_context: Context, result: QueryResult<AttributesList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a contact attribute with its type, options, or formula. */
export class CreateAttributeFlow implements Flow<CreateAttributeInput> {
  private readonly completed = new CreateAttributeCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoCreateAttributeTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateAttributeInput> {
    const operation = newCreateAttributeStep<CreateAttributeInput>({
      stepType: 'BrevoCreateAttribute',
      inputCodec: exactIntegerJSONCodec<CreateAttributeInput>(),
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "Create a contact attribute with its type, options, or formula." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the created result."
class CreateAttributeCompleted implements Step<MutationResult<AttributeChangeResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<AttributeChangeResult>>();
  getStepType(): string { return 'BrevoCreateAttributeCompleted'; }
  execute(_context: Context, result: MutationResult<AttributeChangeResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a contact attribute's choices or formula. */
export class UpdateAttributeFlow implements Flow<UpdateAttributeInput> {
  private readonly completed = new UpdateAttributeCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoUpdateAttributeTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateAttributeInput> {
    const operation = newUpdateAttributeStep<UpdateAttributeInput>({
      stepType: 'BrevoUpdateAttribute',
      inputCodec: exactIntegerJSONCodec<UpdateAttributeInput>(),
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "Replace a contact attribute's choices or formula." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the updated result."
class UpdateAttributeCompleted implements Step<MutationResult<AttributeChangeResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<AttributeChangeResult>>();
  getStepType(): string { return 'BrevoUpdateAttributeCompleted'; }
  execute(_context: Context, result: MutationResult<AttributeChangeResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a contact attribute by category and name. */
export class DeleteAttributeFlow implements Flow<DeleteAttributeInput> {
  private readonly completed = new DeleteAttributeCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoDeleteAttributeTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteAttributeInput> {
    const operation = newDeleteAttributeStep<DeleteAttributeInput>({
      stepType: 'BrevoDeleteAttribute',
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "Delete a contact attribute by category and name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the deleted result."
class DeleteAttributeCompleted implements Step<MutationResult<AttributeChangeResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<AttributeChangeResult>>();
  getStepType(): string { return 'BrevoDeleteAttributeCompleted'; }
  execute(_context: Context, result: MutationResult<AttributeChangeResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List email sender IDs, names, addresses, and active status. */
export class ListSendersFlow implements Flow<ListSendersInput> {
  private readonly completed = new ListSendersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoListSendersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSendersInput> {
    const operation = newListSendersStep<ListSendersInput>({
      stepType: 'BrevoListSenders',
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "List email sender IDs, names, addresses, and active status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the listed result."
class ListSendersCompleted implements Step<QueryResult<SendersList>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SendersList>>();
  getStepType(): string { return 'BrevoListSendersCompleted'; }
  execute(_context: Context, result: QueryResult<SendersList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an email sender. Brevo sends an address verification message. */
export class CreateSenderFlow implements Flow<CreateSenderInput> {
  private readonly completed = new CreateSenderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoCreateSenderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateSenderInput> {
    const operation = newCreateSenderStep<CreateSenderInput>({
      stepType: 'BrevoCreateSender',
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "Create an email sender. Brevo sends an address verification message." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the created result."
class CreateSenderCompleted implements Step<MutationResult<SenderChangeResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SenderChangeResult>>();
  getStepType(): string { return 'BrevoCreateSenderCompleted'; }
  execute(_context: Context, result: MutationResult<SenderChangeResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set an existing sender's display name. */
export class UpdateSenderFlow implements Flow<UpdateSenderInput> {
  private readonly completed = new UpdateSenderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoUpdateSenderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateSenderInput> {
    const operation = newUpdateSenderStep<UpdateSenderInput>({
      stepType: 'BrevoUpdateSender',
      inputCodec: exactIntegerJSONCodec<UpdateSenderInput>(),
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "Set an existing sender's display name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the updated result."
class UpdateSenderCompleted implements Step<MutationResult<SenderChangeResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SenderChangeResult>>();
  getStepType(): string { return 'BrevoUpdateSenderCompleted'; }
  execute(_context: Context, result: MutationResult<SenderChangeResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete an email sender by numeric ID. */
export class DeleteSenderFlow implements Flow<DeleteSenderInput> {
  private readonly completed = new DeleteSenderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoDeleteSenderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteSenderInput> {
    const operation = newDeleteSenderStep<DeleteSenderInput>({
      stepType: 'BrevoDeleteSender',
      inputCodec: exactIntegerJSONCodec<DeleteSenderInput>(),
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "Delete an email sender by numeric ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the deleted result."
class DeleteSenderCompleted implements Step<MutationResult<SenderChangeResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SenderChangeResult>>();
  getStepType(): string { return 'BrevoDeleteSenderCompleted'; }
  execute(_context: Context, result: MutationResult<SenderChangeResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Send one transactional email with inline text or HTML content. */
export class SendEmailFlow implements Flow<SendEmailInput> {
  private readonly completed = new SendEmailCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoSendEmailTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendEmailInput> {
    const operation = newSendEmailStep<SendEmailInput>({
      stepType: 'BrevoSendEmail',
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "Send one transactional email with inline text or HTML content." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the sent result."
class SendEmailCompleted implements Step<MutationResult<EmailSendResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<EmailSendResult>>();
  getStepType(): string { return 'BrevoSendEmailCompleted'; }
  execute(_context: Context, result: MutationResult<EmailSendResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Send one transactional email from a configured Brevo template. */
export class SendTemplateEmailFlow implements Flow<SendTemplateEmailInput> {
  private readonly completed = new SendTemplateEmailCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrevoSendTemplateEmailTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendTemplateEmailInput> {
    const operation = newSendTemplateEmailStep<SendTemplateEmailInput>({
      stepType: 'BrevoSendTemplateEmail',
      inputCodec: exactIntegerJSONCodec<SendTemplateEmailInput>(),
      annotations: { groupId: 'brevo', groupLabel: 'Brevo',
        explanation: "Send one transactional email from a configured Brevo template." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:brevo group-label:"Brevo"
// dex:explanation text:"Return the sent result."
class SendTemplateEmailCompleted implements Step<MutationResult<EmailSendResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<EmailSendResult>>();
  getStepType(): string { return 'BrevoSendTemplateEmailCompleted'; }
  execute(_context: Context, result: MutationResult<EmailSendResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}
