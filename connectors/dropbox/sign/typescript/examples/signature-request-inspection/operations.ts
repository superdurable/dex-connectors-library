// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListSignatureRequestsStep,
  type ListSignatureRequestsInput,
  type SignatureRequestPage,
  newSendSignatureRequestStep,
  type SendSignatureRequestInput,
  type SignatureRequestStatus,
  newSendSignatureRequestWithTemplateStep,
  type SendSignatureRequestWithTemplateInput,
  newCancelIncompleteSignatureRequestStep,
  type GetSignatureRequestInput,
  type CancellationQueued,
  newRemindSignatureRequestStep,
  type RemindSignatureRequestInput,
  newUpdateSignerNameStep,
  type UpdateSignerNameInput,
  type UpdatedSignerName,
  newListTemplatesStep,
  type ListTemplatesInput,
  type TemplatesPage,
  newGetTemplateStep,
  type TemplateIdentityInput,
  type TemplateMetadata,
  newDeleteTemplateStep,
  type DeletedTemplate,
} from '@superdurable/connector-dropbox-sign';

const ConnectionName = 'dropbox-sign';


/** List one page of Dropbox Sign signature requests. */
export class ListSignatureRequestsFlow implements Flow<ListSignatureRequestsInput> {
  private readonly completed = new ListSignatureRequestsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxSignListSignatureRequestsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSignatureRequestsInput> {
    const operation = newListSignatureRequestsStep<ListSignatureRequestsInput>({
      stepType: 'DropboxSignListSignatureRequests',
      annotations: { groupId: 'dropbox-sign', groupLabel: 'Dropbox Sign',
        explanation: 'List one page of Dropbox Sign signature requests.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
// dex:explanation text:"Return the listed result."
class ListSignatureRequestsCompleted implements Step<QueryResult<SignatureRequestPage>> {
  readonly inputCodec = jsonCodec<QueryResult<SignatureRequestPage>>();
  getStepType(): string { return 'DropboxSignListSignatureRequestsCompleted'; }
  execute(_context: Context, result: QueryResult<SignatureRequestPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Send public documents to the selected signers. */
export class SendSignatureRequestFlow implements Flow<SendSignatureRequestInput> {
  private readonly completed = new SendSignatureRequestCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxSignSendSignatureRequestTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendSignatureRequestInput> {
    const operation = newSendSignatureRequestStep<SendSignatureRequestInput>({
      stepType: 'DropboxSignSendSignatureRequest',
      annotations: { groupId: 'dropbox-sign', groupLabel: 'Dropbox Sign',
        explanation: 'Send public documents to the selected signers.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
// dex:explanation text:"Return the sent result."
class SendSignatureRequestCompleted implements Step<MutationResult<SignatureRequestStatus>> {
  readonly inputCodec = jsonCodec<MutationResult<SignatureRequestStatus>>();
  getStepType(): string { return 'DropboxSignSendSignatureRequestCompleted'; }
  execute(_context: Context, result: MutationResult<SignatureRequestStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Send a Dropbox Sign request using templates. */
export class SendSignatureRequestWithTemplateFlow implements Flow<SendSignatureRequestWithTemplateInput> {
  private readonly completed = new SendSignatureRequestWithTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxSignSendSignatureRequestWithTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendSignatureRequestWithTemplateInput> {
    const operation = newSendSignatureRequestWithTemplateStep<SendSignatureRequestWithTemplateInput>({
      stepType: 'DropboxSignSendSignatureRequestWithTemplate',
      annotations: { groupId: 'dropbox-sign', groupLabel: 'Dropbox Sign',
        explanation: 'Send a Dropbox Sign request using templates.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
// dex:explanation text:"Return the sent result."
class SendSignatureRequestWithTemplateCompleted implements Step<MutationResult<SignatureRequestStatus>> {
  readonly inputCodec = jsonCodec<MutationResult<SignatureRequestStatus>>();
  getStepType(): string { return 'DropboxSignSendSignatureRequestWithTemplateCompleted'; }
  execute(_context: Context, result: MutationResult<SignatureRequestStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Queue cancellation of an incomplete signature request. */
export class CancelIncompleteSignatureRequestFlow implements Flow<GetSignatureRequestInput> {
  private readonly completed = new CancelIncompleteSignatureRequestCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxSignCancelIncompleteSignatureRequestTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetSignatureRequestInput> {
    const operation = newCancelIncompleteSignatureRequestStep<GetSignatureRequestInput>({
      stepType: 'DropboxSignCancelIncompleteSignatureRequest',
      annotations: { groupId: 'dropbox-sign', groupLabel: 'Dropbox Sign',
        explanation: 'Queue cancellation of an incomplete signature request.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      queued: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
// dex:explanation text:"Return the queued result."
class CancelIncompleteSignatureRequestCompleted implements Step<MutationResult<CancellationQueued>> {
  readonly inputCodec = jsonCodec<MutationResult<CancellationQueued>>();
  getStepType(): string { return 'DropboxSignCancelIncompleteSignatureRequestCompleted'; }
  execute(_context: Context, result: MutationResult<CancellationQueued>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remind one signer about an open request. */
export class RemindSignatureRequestFlow implements Flow<RemindSignatureRequestInput> {
  private readonly completed = new RemindSignatureRequestCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxSignRemindSignatureRequestTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<RemindSignatureRequestInput> {
    const operation = newRemindSignatureRequestStep<RemindSignatureRequestInput>({
      stepType: 'DropboxSignRemindSignatureRequest',
      annotations: { groupId: 'dropbox-sign', groupLabel: 'Dropbox Sign',
        explanation: 'Remind one signer about an open request.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      reminded: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
// dex:explanation text:"Return the reminded result."
class RemindSignatureRequestCompleted implements Step<MutationResult<SignatureRequestStatus>> {
  readonly inputCodec = jsonCodec<MutationResult<SignatureRequestStatus>>();
  getStepType(): string { return 'DropboxSignRemindSignatureRequestCompleted'; }
  execute(_context: Context, result: MutationResult<SignatureRequestStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the display name of one signer. */
export class UpdateSignerNameFlow implements Flow<UpdateSignerNameInput> {
  private readonly completed = new UpdateSignerNameCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxSignUpdateSignerNameTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateSignerNameInput> {
    const operation = newUpdateSignerNameStep<UpdateSignerNameInput>({
      stepType: 'DropboxSignUpdateSignerName',
      annotations: { groupId: 'dropbox-sign', groupLabel: 'Dropbox Sign',
        explanation: 'Replace the display name of one signer.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
// dex:explanation text:"Return the updated result."
class UpdateSignerNameCompleted implements Step<MutationResult<UpdatedSignerName>> {
  readonly inputCodec = jsonCodec<MutationResult<UpdatedSignerName>>();
  getStepType(): string { return 'DropboxSignUpdateSignerNameCompleted'; }
  execute(_context: Context, result: MutationResult<UpdatedSignerName>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of Dropbox Sign templates. */
export class ListTemplatesFlow implements Flow<ListTemplatesInput> {
  private readonly completed = new ListTemplatesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxSignListTemplatesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTemplatesInput> {
    const operation = newListTemplatesStep<ListTemplatesInput>({
      stepType: 'DropboxSignListTemplates',
      annotations: { groupId: 'dropbox-sign', groupLabel: 'Dropbox Sign',
        explanation: 'List one page of Dropbox Sign templates.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
// dex:explanation text:"Return the listed result."
class ListTemplatesCompleted implements Step<QueryResult<TemplatesPage>> {
  readonly inputCodec = jsonCodec<QueryResult<TemplatesPage>>();
  getStepType(): string { return 'DropboxSignListTemplatesCompleted'; }
  execute(_context: Context, result: QueryResult<TemplatesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one template and its signer roles. */
export class GetTemplateFlow implements Flow<TemplateIdentityInput> {
  private readonly completed = new GetTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxSignGetTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TemplateIdentityInput> {
    const operation = newGetTemplateStep<TemplateIdentityInput>({
      stepType: 'DropboxSignGetTemplate',
      annotations: { groupId: 'dropbox-sign', groupLabel: 'Dropbox Sign',
        explanation: 'Read one template and its signer roles.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
// dex:explanation text:"Return the found result."
class GetTemplateCompleted implements Step<QueryResult<TemplateMetadata>> {
  readonly inputCodec = jsonCodec<QueryResult<TemplateMetadata>>();
  getStepType(): string { return 'DropboxSignGetTemplateCompleted'; }
  execute(_context: Context, result: QueryResult<TemplateMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Permanently delete one Dropbox Sign template. */
export class DeleteTemplateFlow implements Flow<TemplateIdentityInput> {
  private readonly completed = new DeleteTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxSignDeleteTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TemplateIdentityInput> {
    const operation = newDeleteTemplateStep<TemplateIdentityInput>({
      stepType: 'DropboxSignDeleteTemplate',
      annotations: { groupId: 'dropbox-sign', groupLabel: 'Dropbox Sign',
        explanation: 'Permanently delete one Dropbox Sign template.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-sign group-label:"Dropbox Sign"
// dex:explanation text:"Return the deleted result."
class DeleteTemplateCompleted implements Step<MutationResult<DeletedTemplate>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedTemplate>>();
  getStepType(): string { return 'DropboxSignDeleteTemplateCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedTemplate>): StepDecision {
    return gracefulComplete(result.value);
  }
}
