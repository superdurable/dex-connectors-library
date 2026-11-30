// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  forceFail,
  goTo,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type Operations,
  type EmailActivity,
  type SMSActivity,
  newSendEmailDraftStep,
  type SendEmailDraftInput,
  newSendSMSDraftStep,
  type SendSMSDraftInput,
} from '@superdurable/connector-close';
type RecordResult = EmailActivity | SMSActivity;
interface SendDraftRequest {
  channel: string;
  draftId: string;
}
const ConnectionName = 'close';

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Submit the selected email or SMS draft."
class SelectSendDraft implements Step<SendDraftRequest> {
  readonly inputCodec = jsonCodec<SendDraftRequest>();
  getStepType(): string {
    return 'SelectCloseSendDraft';
  }
  execute(_context: Context, input: SendDraftRequest): StepDecision {
    switch (input.channel) {
      case 'email':
        return goTo(new StepRef('SendEmailDraft'), { emailId: input.draftId });
      case 'sms':
        return goTo(new StepRef('SendSMSDraft'), { smsId: input.draftId });
      default:
        return forceFail('Unknown Close draft channel');
    }
  }
}
// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Return the record confirmed by Close."
class ReturnSendDraft implements Step<MutationResult<RecordResult>> {
  readonly inputCodec = jsonCodec<MutationResult<RecordResult>>();
  getStepType(): string {
    return 'ReturnCloseSendDraft';
  }
  execute(_context: Context, result: MutationResult<RecordResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}
/** Submit the selected email or SMS draft. */
export class SendDraftFlow implements Flow<SendDraftRequest> {
  private readonly select = new SelectSendDraft();
  private readonly complete = new ReturnSendDraft();
  private readonly sendEmailDraft;
  private readonly sendSMSDraft;

  /** Register the provider Mutations for the saved Close connection. */
  constructor(connection: Connection<Operations>) {
    this.sendEmailDraft = newSendEmailDraftStep<SendEmailDraftInput>({
      stepType: 'SendEmailDraft',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      sent: new StepRef('ReturnCloseSendDraft'),
      annotations: { groupId: 'close', groupLabel: 'Close', explanation: 'Submit the selected email draft.' },
    });
    this.sendSMSDraft = newSendSMSDraftStep<SendSMSDraftInput>({
      stepType: 'SendSMSDraft',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      sent: new StepRef('ReturnCloseSendDraft'),
      annotations: { groupId: 'close', groupLabel: 'Close', explanation: 'Submit the selected sms draft.' },
    });
  }
  /** Stable Flow identity for the Worker. */
  getFlowType(): string {
    return 'CloseSendDraftTypeScript';
  }
  /** Register provider Steps and completion. */
  getSteps(): StepList<SendDraftRequest> {
    return StepList.startStep(this.select).otherSteps(this.sendEmailDraft, this.sendSMSDraft, this.complete);
  }
  /** Return the record as a Flow result. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
