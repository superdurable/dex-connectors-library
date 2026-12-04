// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCreateDraftCampaignStep,
  newCreateListStep,
  newCreateSegmentStep,
  newDeleteCampaignStep,
  newDeleteListStep,
  newDeleteSegmentStep,
  newDeleteSubscriberStep,
  newGetCampaignSummaryStep,
  newGetListStep,
  newGetSegmentStep,
  newGetSubscriberStep,
  newListCampaignsStep,
  newListSegmentsStep,
  newListSubscriberListsStep,
  newListSubscribersStep,
  newSendCampaignPreviewStep,
  newSendCampaignStep,
  newUnscheduleCampaignStep,
  newUnsubscribeSubscriberStep,
  newUpdateListStep,
  newUpdateSegmentStep,
  newUpdateSubscriberStep,
  newUpsertSubscriberStep,
  type CampaignIdentity,
  type CampaignSummary,
  type CampaignsPage,
  type Connection,
  type CreateDraftCampaignInput,
  type CreateListInput,
  type CreateSegmentInput,
  type DeleteCampaignInput,
  type DeleteListInput,
  type DeleteSegmentInput,
  type DeleteSubscriberInput,
  type GetCampaignSummaryInput,
  type GetListInput,
  type GetSegmentInput,
  type GetSubscriberInput,
  type ListCampaignsInput,
  type ListIdentity,
  type ListProfile,
  type ListSegmentsInput,
  type ListSubscriberListsInput,
  type ListSubscribersInput,
  type SegmentIdentity,
  type SegmentProfile,
  type SegmentsList,
  type SendCampaignInput,
  type SendCampaignPreviewInput,
  type SubscriberIdentity,
  type SubscriberLists,
  type SubscriberProfile,
  type SubscribersPage,
  type UnscheduleCampaignInput,
  type UnsubscribeSubscriberInput,
  type UpdateListInput,
  type UpdateSegmentInput,
  type UpdateSubscriberInput,
  type UpsertSubscriberInput,
} from '@superdurable/connector-campaignmonitor';

const ConnectionName = 'campaignmonitor';


/** List draft, scheduled, or sent campaigns for one client. */
export class ListCampaignsFlow implements Flow<ListCampaignsInput> {
  private readonly completed = new ListCampaignsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorListCampaignsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCampaignsInput> {
    const operation = newListCampaignsStep<ListCampaignsInput>({
      stepType: 'CampaignMonitorListCampaigns',
      inputCodec: exactIntegerJSONCodec<ListCampaignsInput>(),
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "List draft, scheduled, or sent campaigns for one client." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the listed result."
class ListCampaignsCompleted implements Step<QueryResult<CampaignsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<CampaignsPage>>();
  getStepType(): string { return 'CampaignMonitorListCampaignsCompleted'; }
  execute(_context: Context, result: QueryResult<CampaignsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read sent campaign result counts. */
export class GetCampaignSummaryFlow implements Flow<GetCampaignSummaryInput> {
  private readonly completed = new GetCampaignSummaryCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorGetCampaignSummaryTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCampaignSummaryInput> {
    const operation = newGetCampaignSummaryStep<GetCampaignSummaryInput>({
      stepType: 'CampaignMonitorGetCampaignSummary',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Read sent campaign result counts." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the found result."
class GetCampaignSummaryCompleted implements Step<QueryResult<CampaignSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<CampaignSummary>>();
  getStepType(): string { return 'CampaignMonitorGetCampaignSummaryCompleted'; }
  execute(_context: Context, result: QueryResult<CampaignSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a draft campaign with hosted HTML and selected recipients. */
export class CreateDraftCampaignFlow implements Flow<CreateDraftCampaignInput> {
  private readonly completed = new CreateDraftCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorCreateDraftCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateDraftCampaignInput> {
    const operation = newCreateDraftCampaignStep<CreateDraftCampaignInput>({
      stepType: 'CampaignMonitorCreateDraftCampaign',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Create a draft campaign with hosted HTML and selected recipients." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the created result."
class CreateDraftCampaignCompleted implements Step<MutationResult<CampaignIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CampaignIdentity>>();
  getStepType(): string { return 'CampaignMonitorCreateDraftCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Send or schedule an existing draft campaign in the client's timezone. */
export class SendCampaignFlow implements Flow<SendCampaignInput> {
  private readonly completed = new SendCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorSendCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendCampaignInput> {
    const operation = newSendCampaignStep<SendCampaignInput>({
      stepType: 'CampaignMonitorSendCampaign',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Send or schedule an existing draft campaign in the client's timezone." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the sent result."
class SendCampaignCompleted implements Step<MutationResult<CampaignIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CampaignIdentity>>();
  getStepType(): string { return 'CampaignMonitorSendCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Send a draft campaign preview to selected addresses. */
export class SendCampaignPreviewFlow implements Flow<SendCampaignPreviewInput> {
  private readonly completed = new SendCampaignPreviewCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorSendCampaignPreviewTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendCampaignPreviewInput> {
    const operation = newSendCampaignPreviewStep<SendCampaignPreviewInput>({
      stepType: 'CampaignMonitorSendCampaignPreview',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Send a draft campaign preview to selected addresses." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the sent result."
class SendCampaignPreviewCompleted implements Step<MutationResult<CampaignIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CampaignIdentity>>();
  getStepType(): string { return 'CampaignMonitorSendCampaignPreviewCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Move a scheduled campaign back to drafts. */
export class UnscheduleCampaignFlow implements Flow<UnscheduleCampaignInput> {
  private readonly completed = new UnscheduleCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorUnscheduleCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UnscheduleCampaignInput> {
    const operation = newUnscheduleCampaignStep<UnscheduleCampaignInput>({
      stepType: 'CampaignMonitorUnscheduleCampaign',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Move a scheduled campaign back to drafts." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      unscheduled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the unscheduled result."
class UnscheduleCampaignCompleted implements Step<MutationResult<CampaignIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CampaignIdentity>>();
  getStepType(): string { return 'CampaignMonitorUnscheduleCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a campaign by ID. */
export class DeleteCampaignFlow implements Flow<DeleteCampaignInput> {
  private readonly completed = new DeleteCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorDeleteCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteCampaignInput> {
    const operation = newDeleteCampaignStep<DeleteCampaignInput>({
      stepType: 'CampaignMonitorDeleteCampaign',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Delete a campaign by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the deleted result."
class DeleteCampaignCompleted implements Step<MutationResult<CampaignIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CampaignIdentity>>();
  getStepType(): string { return 'CampaignMonitorDeleteCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List segment IDs and names for one subscriber list. */
export class ListSegmentsFlow implements Flow<ListSegmentsInput> {
  private readonly completed = new ListSegmentsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorListSegmentsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSegmentsInput> {
    const operation = newListSegmentsStep<ListSegmentsInput>({
      stepType: 'CampaignMonitorListSegments',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "List segment IDs and names for one subscriber list." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the listed result."
class ListSegmentsCompleted implements Step<QueryResult<SegmentsList>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SegmentsList>>();
  getStepType(): string { return 'CampaignMonitorListSegmentsCompleted'; }
  execute(_context: Context, result: QueryResult<SegmentsList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a segment's title, list, rules, and active count. */
export class GetSegmentFlow implements Flow<GetSegmentInput> {
  private readonly completed = new GetSegmentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorGetSegmentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetSegmentInput> {
    const operation = newGetSegmentStep<GetSegmentInput>({
      stepType: 'CampaignMonitorGetSegment',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Read a segment's title, list, rules, and active count." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the found result."
class GetSegmentCompleted implements Step<QueryResult<SegmentProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SegmentProfile>>();
  getStepType(): string { return 'CampaignMonitorGetSegmentCompleted'; }
  execute(_context: Context, result: QueryResult<SegmentProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a segment with optional rule groups. */
export class CreateSegmentFlow implements Flow<CreateSegmentInput> {
  private readonly completed = new CreateSegmentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorCreateSegmentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateSegmentInput> {
    const operation = newCreateSegmentStep<CreateSegmentInput>({
      stepType: 'CampaignMonitorCreateSegment',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Create a segment with optional rule groups." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the created result."
class CreateSegmentCompleted implements Step<MutationResult<SegmentIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SegmentIdentity>>();
  getStepType(): string { return 'CampaignMonitorCreateSegmentCompleted'; }
  execute(_context: Context, result: MutationResult<SegmentIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a segment's title and optionally its complete rule groups. */
export class UpdateSegmentFlow implements Flow<UpdateSegmentInput> {
  private readonly completed = new UpdateSegmentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorUpdateSegmentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateSegmentInput> {
    const operation = newUpdateSegmentStep<UpdateSegmentInput>({
      stepType: 'CampaignMonitorUpdateSegment',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Replace a segment's title and optionally its complete rule groups." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the updated result."
class UpdateSegmentCompleted implements Step<MutationResult<SegmentIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SegmentIdentity>>();
  getStepType(): string { return 'CampaignMonitorUpdateSegmentCompleted'; }
  execute(_context: Context, result: MutationResult<SegmentIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one segment by ID. */
export class DeleteSegmentFlow implements Flow<DeleteSegmentInput> {
  private readonly completed = new DeleteSegmentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorDeleteSegmentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteSegmentInput> {
    const operation = newDeleteSegmentStep<DeleteSegmentInput>({
      stepType: 'CampaignMonitorDeleteSegment',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Delete one segment by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the deleted result."
class DeleteSegmentCompleted implements Step<MutationResult<SegmentIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SegmentIdentity>>();
  getStepType(): string { return 'CampaignMonitorDeleteSegmentCompleted'; }
  execute(_context: Context, result: MutationResult<SegmentIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one subscriber list's settings. */
export class GetListFlow implements Flow<GetListInput> {
  private readonly completed = new GetListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorGetListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetListInput> {
    const operation = newGetListStep<GetListInput>({
      stepType: 'CampaignMonitorGetList',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Read one subscriber list's settings." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the found result."
class GetListCompleted implements Step<QueryResult<ListProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ListProfile>>();
  getStepType(): string { return 'CampaignMonitorGetListCompleted'; }
  execute(_context: Context, result: QueryResult<ListProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a subscriber list for one client. */
export class CreateListFlow implements Flow<CreateListInput> {
  private readonly completed = new CreateListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorCreateListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateListInput> {
    const operation = newCreateListStep<CreateListInput>({
      stepType: 'CampaignMonitorCreateList',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Create a subscriber list for one client." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the created result."
class CreateListCompleted implements Step<MutationResult<ListIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ListIdentity>>();
  getStepType(): string { return 'CampaignMonitorCreateListCompleted'; }
  execute(_context: Context, result: MutationResult<ListIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace one list's basic settings without suppression-list scrubbing. */
export class UpdateListFlow implements Flow<UpdateListInput> {
  private readonly completed = new UpdateListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorUpdateListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateListInput> {
    const operation = newUpdateListStep<UpdateListInput>({
      stepType: 'CampaignMonitorUpdateList',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Replace one list's basic settings without suppression-list scrubbing." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the updated result."
class UpdateListCompleted implements Step<MutationResult<ListIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ListIdentity>>();
  getStepType(): string { return 'CampaignMonitorUpdateListCompleted'; }
  execute(_context: Context, result: MutationResult<ListIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one subscriber list by ID. */
export class DeleteListFlow implements Flow<DeleteListInput> {
  private readonly completed = new DeleteListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorDeleteListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteListInput> {
    const operation = newDeleteListStep<DeleteListInput>({
      stepType: 'CampaignMonitorDeleteList',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Delete one subscriber list by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the deleted result."
class DeleteListCompleted implements Step<MutationResult<ListIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ListIdentity>>();
  getStepType(): string { return 'CampaignMonitorDeleteListCompleted'; }
  execute(_context: Context, result: MutationResult<ListIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of subscribers in a selected list state. */
export class ListSubscribersFlow implements Flow<ListSubscribersInput> {
  private readonly completed = new ListSubscribersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorListSubscribersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSubscribersInput> {
    const operation = newListSubscribersStep<ListSubscribersInput>({
      stepType: 'CampaignMonitorListSubscribers',
      inputCodec: exactIntegerJSONCodec<ListSubscribersInput>(),
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "List one page of subscribers in a selected list state." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the listed result."
class ListSubscribersCompleted implements Step<QueryResult<SubscribersPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SubscribersPage>>();
  getStepType(): string { return 'CampaignMonitorListSubscribersCompleted'; }
  execute(_context: Context, result: QueryResult<SubscribersPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List subscriber list IDs and names for one client. */
export class ListSubscriberListsFlow implements Flow<ListSubscriberListsInput> {
  private readonly completed = new ListSubscriberListsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorListSubscriberListsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSubscriberListsInput> {
    const operation = newListSubscriberListsStep<ListSubscriberListsInput>({
      stepType: 'CampaignMonitorListSubscriberLists',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "List subscriber list IDs and names for one client." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the listed result."
class ListSubscriberListsCompleted implements Step<QueryResult<SubscriberLists>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SubscriberLists>>();
  getStepType(): string { return 'CampaignMonitorListSubscriberListsCompleted'; }
  execute(_context: Context, result: QueryResult<SubscriberLists>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one subscriber's email, name, and state. */
export class GetSubscriberFlow implements Flow<GetSubscriberInput> {
  private readonly completed = new GetSubscriberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorGetSubscriberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetSubscriberInput> {
    const operation = newGetSubscriberStep<GetSubscriberInput>({
      stepType: 'CampaignMonitorGetSubscriber',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Read one subscriber's email, name, and state." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the found result."
class GetSubscriberCompleted implements Step<QueryResult<SubscriberProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SubscriberProfile>>();
  getStepType(): string { return 'CampaignMonitorGetSubscriberCompleted'; }
  execute(_context: Context, result: QueryResult<SubscriberProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Add a subscriber or replace the existing subscriber's name. */
export class UpsertSubscriberFlow implements Flow<UpsertSubscriberInput> {
  private readonly completed = new UpsertSubscriberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorUpsertSubscriberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpsertSubscriberInput> {
    const operation = newUpsertSubscriberStep<UpsertSubscriberInput>({
      stepType: 'CampaignMonitorUpsertSubscriber',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Add a subscriber or replace the existing subscriber's name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      saved: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the saved result."
class UpsertSubscriberCompleted implements Step<MutationResult<SubscriberIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriberIdentity>>();
  getStepType(): string { return 'CampaignMonitorUpsertSubscriberCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriberIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace one existing subscriber's name without resubscribing. */
export class UpdateSubscriberFlow implements Flow<UpdateSubscriberInput> {
  private readonly completed = new UpdateSubscriberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorUpdateSubscriberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateSubscriberInput> {
    const operation = newUpdateSubscriberStep<UpdateSubscriberInput>({
      stepType: 'CampaignMonitorUpdateSubscriber',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Replace one existing subscriber's name without resubscribing." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the updated result."
class UpdateSubscriberCompleted implements Step<MutationResult<SubscriberIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriberIdentity>>();
  getStepType(): string { return 'CampaignMonitorUpdateSubscriberCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriberIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Mark one active subscriber deleted in a list. */
export class DeleteSubscriberFlow implements Flow<DeleteSubscriberInput> {
  private readonly completed = new DeleteSubscriberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorDeleteSubscriberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteSubscriberInput> {
    const operation = newDeleteSubscriberStep<DeleteSubscriberInput>({
      stepType: 'CampaignMonitorDeleteSubscriber',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Mark one active subscriber deleted in a list." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the deleted result."
class DeleteSubscriberCompleted implements Step<MutationResult<SubscriberIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriberIdentity>>();
  getStepType(): string { return 'CampaignMonitorDeleteSubscriberCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriberIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Unsubscribe one active subscriber and apply the list's suppression policy. */
export class UnsubscribeSubscriberFlow implements Flow<UnsubscribeSubscriberInput> {
  private readonly completed = new UnsubscribeSubscriberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CampaignMonitorUnsubscribeSubscriberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UnsubscribeSubscriberInput> {
    const operation = newUnsubscribeSubscriberStep<UnsubscribeSubscriberInput>({
      stepType: 'CampaignMonitorUnsubscribeSubscriber',
      annotations: { groupId: 'campaignmonitor', groupLabel: 'CampaignMonitor',
        explanation: "Unsubscribe one active subscriber and apply the list's suppression policy." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      unsubscribed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:campaignmonitor group-label:"CampaignMonitor"
// dex:explanation text:"Return the unsubscribed result."
class UnsubscribeSubscriberCompleted implements Step<MutationResult<SubscriberIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriberIdentity>>();
  getStepType(): string { return 'CampaignMonitorUnsubscribeSubscriberCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriberIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}
