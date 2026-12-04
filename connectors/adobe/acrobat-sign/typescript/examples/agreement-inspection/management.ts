// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListAgreementsStep, type ListAgreementsInput, type AgreementPage,
  newUpdateAgreementVisibilityStep, type UpdateAgreementVisibilityInput, type AgreementVisibility,
  newCreateAgreementReminderStep, type CreateAgreementReminderInput, type CreatedAgreementReminder,
  newCancelAgreementStep, type CancelAgreementInput, type CancelledAgreement,
} from '@superdurable/connector-adobe-acrobat-sign';

const ConnectionName = 'adobe-acrobat-sign';


/** Read a bounded agreement page. */
export class AgreementListingFlow implements Flow<ListAgreementsInput> {
  private readonly complete = new CompleteAgreementListing();

  /** Keep the named connection outside Flow state. */
  constructor(private readonly connection: Connection) {}

  /** Return this example's stable Flow identity. */
  getFlowType(): string { return 'AcrobatSignAgreementListing'; }

  /** Register the operation and its completion Step. */
  getSteps(): StepList<ListAgreementsInput> {
    const operation = newListAgreementsStep<ListAgreementsInput>({
      stepType: 'AcrobatSignAgreementListingRequest',
      annotations: { groupId: 'acrobat-agreements', groupLabel: 'Acrobat Sign agreements', explanation: 'Read a bounded agreement page.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => request,
      listed: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}

// dex:group group-id:acrobat-agreements group-label:"Acrobat Sign agreements"
// dex:explanation text:"Return the agreementlisting result."
class CompleteAgreementListing implements Step<QueryResult<AgreementPage>> {
  readonly inputCodec = jsonCodec<QueryResult<AgreementPage>>();
  getStepType(): string { return 'CompleteAcrobatSignAgreementListing'; }
  execute(_context: Context, response: QueryResult<AgreementPage>): StepDecision {
    return gracefulComplete(response.value);
  }
}


/** Set the caller’s agreement visibility. */
export class AgreementVisibilityFlow implements Flow<UpdateAgreementVisibilityInput> {
  private readonly complete = new CompleteAgreementVisibility();

  /** Keep the named connection outside Flow state. */
  constructor(private readonly connection: Connection) {}

  /** Return this example's stable Flow identity. */
  getFlowType(): string { return 'AcrobatSignAgreementVisibility'; }

  /** Register the operation and its completion Step. */
  getSteps(): StepList<UpdateAgreementVisibilityInput> {
    const operation = newUpdateAgreementVisibilityStep<UpdateAgreementVisibilityInput>({
      stepType: 'AcrobatSignAgreementVisibilityRequest',
      annotations: { groupId: 'acrobat-agreements', groupLabel: 'Acrobat Sign agreements', explanation: 'Set the caller’s agreement visibility.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => request,
      updated: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}

// dex:group group-id:acrobat-agreements group-label:"Acrobat Sign agreements"
// dex:explanation text:"Return the agreementvisibility result."
class CompleteAgreementVisibility implements Step<MutationResult<AgreementVisibility>> {
  readonly inputCodec = jsonCodec<MutationResult<AgreementVisibility>>();
  getStepType(): string { return 'CompleteAcrobatSignAgreementVisibility'; }
  execute(_context: Context, response: MutationResult<AgreementVisibility>): StepDecision {
    return gracefulComplete(response.value);
  }
}


/** Schedule a reminder for the test participants. */
export class SigningReminderFlow implements Flow<CreateAgreementReminderInput> {
  private readonly complete = new CompleteSigningReminder();

  /** Keep the named connection outside Flow state. */
  constructor(private readonly connection: Connection) {}

  /** Return this example's stable Flow identity. */
  getFlowType(): string { return 'AcrobatSignSigningReminder'; }

  /** Register the operation and its completion Step. */
  getSteps(): StepList<CreateAgreementReminderInput> {
    const operation = newCreateAgreementReminderStep<CreateAgreementReminderInput>({
      stepType: 'AcrobatSignSigningReminderRequest',
      annotations: { groupId: 'acrobat-agreements', groupLabel: 'Acrobat Sign agreements', explanation: 'Schedule a reminder for the test participants.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => request,
      created: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}

// dex:group group-id:acrobat-agreements group-label:"Acrobat Sign agreements"
// dex:explanation text:"Return the signingreminder result."
class CompleteSigningReminder implements Step<MutationResult<CreatedAgreementReminder>> {
  readonly inputCodec = jsonCodec<MutationResult<CreatedAgreementReminder>>();
  getStepType(): string { return 'CompleteAcrobatSignSigningReminder'; }
  execute(_context: Context, response: MutationResult<CreatedAgreementReminder>): StepDecision {
    return gracefulComplete(response.value);
  }
}


/** Cancel the specified disposable agreement. */
export class AgreementCancellationFlow implements Flow<CancelAgreementInput> {
  private readonly complete = new CompleteAgreementCancellation();

  /** Keep the named connection outside Flow state. */
  constructor(private readonly connection: Connection) {}

  /** Return this example's stable Flow identity. */
  getFlowType(): string { return 'AcrobatSignAgreementCancellation'; }

  /** Register the operation and its completion Step. */
  getSteps(): StepList<CancelAgreementInput> {
    const operation = newCancelAgreementStep<CancelAgreementInput>({
      stepType: 'AcrobatSignAgreementCancellationRequest',
      annotations: { groupId: 'acrobat-agreements', groupLabel: 'Acrobat Sign agreements', explanation: 'Cancel the specified disposable agreement.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => request,
      cancelled: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}

// dex:group group-id:acrobat-agreements group-label:"Acrobat Sign agreements"
// dex:explanation text:"Return the agreementcancellation result."
class CompleteAgreementCancellation implements Step<MutationResult<CancelledAgreement>> {
  readonly inputCodec = jsonCodec<MutationResult<CancelledAgreement>>();
  getStepType(): string { return 'CompleteAcrobatSignAgreementCancellation'; }
  execute(_context: Context, response: MutationResult<CancelledAgreement>): StepDecision {
    return gracefulComplete(response.value);
  }
}
