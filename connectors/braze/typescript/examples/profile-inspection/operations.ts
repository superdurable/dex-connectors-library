// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newUpdateUserProfileStep,
  type UpdateUserProfileInput,
  type UserWriteResult,
  newDeleteUserProfileStep,
  type DeleteUserProfileInput,
  type UserDeleteResult,
  newListCampaignsStep,
  type ListCampaignsInput,
  type CampaignsList,
  newListCanvasesStep,
  type ListCanvasesInput,
  type CanvasesList,
  newListSegmentsStep,
  type ListSegmentsInput,
  type SegmentsList,
  newTriggerCampaignSendStep,
  type TriggerCampaignSendInput,
  type TargetedSendResult,
  newTriggerCanvasSendStep,
  type TriggerCanvasSendInput,
} from '@superdurable/connector-braze';

const ConnectionName = 'braze';


/** Submit absolute attributes for one Braze profile. */
export class UpdateUserProfileFlow implements Flow<UpdateUserProfileInput> {
  private readonly completed = new UpdateUserProfileCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrazeUpdateUserProfileTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateUserProfileInput> {
    const operation = newUpdateUserProfileStep<UpdateUserProfileInput>({
      stepType: 'BrazeUpdateUserProfile',
      annotations: { groupId: 'braze', groupLabel: 'Braze',
        explanation: 'Submit absolute attributes for one Braze profile.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      accepted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braze group-label:"Braze"
// dex:explanation text:"Return the accepted result."
class UpdateUserProfileCompleted implements Step<MutationResult<UserWriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<UserWriteResult>>();
  getStepType(): string { return 'BrazeUpdateUserProfileCompleted'; }
  execute(_context: Context, result: MutationResult<UserWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Queue deletion of one Braze profile. */
export class DeleteUserProfileFlow implements Flow<DeleteUserProfileInput> {
  private readonly completed = new DeleteUserProfileCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrazeDeleteUserProfileTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteUserProfileInput> {
    const operation = newDeleteUserProfileStep<DeleteUserProfileInput>({
      stepType: 'BrazeDeleteUserProfile',
      annotations: { groupId: 'braze', groupLabel: 'Braze',
        explanation: 'Queue deletion of one Braze profile.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braze group-label:"Braze"
// dex:explanation text:"Return the deleted result."
class DeleteUserProfileCompleted implements Step<MutationResult<UserDeleteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<UserDeleteResult>>();
  getStepType(): string { return 'BrazeDeleteUserProfileCompleted'; }
  execute(_context: Context, result: MutationResult<UserDeleteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of Braze campaign identities. */
export class ListCampaignsFlow implements Flow<ListCampaignsInput> {
  private readonly completed = new ListCampaignsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrazeListCampaignsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCampaignsInput> {
    const operation = newListCampaignsStep<ListCampaignsInput>({
      stepType: 'BrazeListCampaigns',
      annotations: { groupId: 'braze', groupLabel: 'Braze',
        explanation: 'List one page of Braze campaign identities.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braze group-label:"Braze"
// dex:explanation text:"Return the listed result."
class ListCampaignsCompleted implements Step<QueryResult<CampaignsList>> {
  readonly inputCodec = jsonCodec<QueryResult<CampaignsList>>();
  getStepType(): string { return 'BrazeListCampaignsCompleted'; }
  execute(_context: Context, result: QueryResult<CampaignsList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of Braze Canvas identities. */
export class ListCanvasesFlow implements Flow<ListCanvasesInput> {
  private readonly completed = new ListCanvasesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrazeListCanvasesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCanvasesInput> {
    const operation = newListCanvasesStep<ListCanvasesInput>({
      stepType: 'BrazeListCanvases',
      annotations: { groupId: 'braze', groupLabel: 'Braze',
        explanation: 'List one page of Braze Canvas identities.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braze group-label:"Braze"
// dex:explanation text:"Return the listed result."
class ListCanvasesCompleted implements Step<QueryResult<CanvasesList>> {
  readonly inputCodec = jsonCodec<QueryResult<CanvasesList>>();
  getStepType(): string { return 'BrazeListCanvasesCompleted'; }
  execute(_context: Context, result: QueryResult<CanvasesList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of Braze segment identities. */
export class ListSegmentsFlow implements Flow<ListSegmentsInput> {
  private readonly completed = new ListSegmentsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrazeListSegmentsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSegmentsInput> {
    const operation = newListSegmentsStep<ListSegmentsInput>({
      stepType: 'BrazeListSegments',
      annotations: { groupId: 'braze', groupLabel: 'Braze',
        explanation: 'List one page of Braze segment identities.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braze group-label:"Braze"
// dex:explanation text:"Return the listed result."
class ListSegmentsCompleted implements Step<QueryResult<SegmentsList>> {
  readonly inputCodec = jsonCodec<QueryResult<SegmentsList>>();
  getStepType(): string { return 'BrazeListSegmentsCompleted'; }
  execute(_context: Context, result: QueryResult<SegmentsList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Dispatch one Braze campaign to an existing user. */
export class TriggerCampaignSendFlow implements Flow<TriggerCampaignSendInput> {
  private readonly completed = new TriggerCampaignSendCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrazeTriggerCampaignSendTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TriggerCampaignSendInput> {
    const operation = newTriggerCampaignSendStep<TriggerCampaignSendInput>({
      stepType: 'BrazeTriggerCampaignSend',
      annotations: { groupId: 'braze', groupLabel: 'Braze',
        explanation: 'Dispatch one Braze campaign to an existing user.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braze group-label:"Braze"
// dex:explanation text:"Return the sent result."
class TriggerCampaignSendCompleted implements Step<MutationResult<TargetedSendResult>> {
  readonly inputCodec = jsonCodec<MutationResult<TargetedSendResult>>();
  getStepType(): string { return 'BrazeTriggerCampaignSendCompleted'; }
  execute(_context: Context, result: MutationResult<TargetedSendResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Dispatch one Braze Canvas to an existing user. */
export class TriggerCanvasSendFlow implements Flow<TriggerCanvasSendInput> {
  private readonly completed = new TriggerCanvasSendCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BrazeTriggerCanvasSendTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TriggerCanvasSendInput> {
    const operation = newTriggerCanvasSendStep<TriggerCanvasSendInput>({
      stepType: 'BrazeTriggerCanvasSend',
      annotations: { groupId: 'braze', groupLabel: 'Braze',
        explanation: 'Dispatch one Braze Canvas to an existing user.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braze group-label:"Braze"
// dex:explanation text:"Return the sent result."
class TriggerCanvasSendCompleted implements Step<MutationResult<TargetedSendResult>> {
  readonly inputCodec = jsonCodec<MutationResult<TargetedSendResult>>();
  getStepType(): string { return 'BrazeTriggerCanvasSendCompleted'; }
  execute(_context: Context, result: MutationResult<TargetedSendResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}
