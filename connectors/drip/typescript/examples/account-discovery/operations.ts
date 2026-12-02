// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newActivateCampaignStep,
  newDeleteSubscriberStep,
  newGetCampaignStep,
  newListCampaignSubscribersStep,
  newListCampaignsStep,
  newListSubscriberCampaignSubscriptionsStep,
  newListSubscribersStep,
  newPauseCampaignStep,
  newRemoveSubscriberFromCampaignStep,
  newSubscribeToCampaignStep,
  newUnsubscribeSubscriberFromAllStep,
  newUpsertSubscriberStep,
  type CampaignIdentityInput,
  type CampaignMetadata,
  type CampaignState,
  type CampaignSubscriptionsPage,
  type CampaignsPage,
  type Connection,
  type DeleteSubscriberInput,
  type DeletedSubscriber,
  type ListCampaignSubscribersInput,
  type ListCampaignsInput,
  type ListSubscribersInput,
  type SubscribeToCampaignInput,
  type SubscriberCampaignIdentityInput,
  type SubscriberIdentityInput,
  type SubscriberMetadata,
  type SubscribersPage,
  type UpsertSubscriberInput,
} from '@superdurable/connector-drip';

const ConnectionName = 'drip';


/** List one page of email series campaign names and statuses. */
export class ListCampaignsFlow implements Flow<ListCampaignsInput> {
  private readonly completed = new ListCampaignsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DripListCampaignsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCampaignsInput> {
    const operation = newListCampaignsStep<ListCampaignsInput>({
      stepType: 'DripListCampaigns',
      inputCodec: exactIntegerJSONCodec<ListCampaignsInput>(),
      annotations: { groupId: 'drip', groupLabel: 'Drip',
        explanation: "List one page of email series campaign names and statuses." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:drip group-label:"Drip"
// dex:explanation text:"Return the listed result."
class ListCampaignsCompleted implements Step<QueryResult<CampaignsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<CampaignsPage>>();
  getStepType(): string { return 'DripListCampaignsCompleted'; }
  execute(_context: Context, result: QueryResult<CampaignsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one email series campaign's identity, name, and status. */
export class GetCampaignFlow implements Flow<CampaignIdentityInput> {
  private readonly completed = new GetCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DripGetCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CampaignIdentityInput> {
    const operation = newGetCampaignStep<CampaignIdentityInput>({
      stepType: 'DripGetCampaign',
      annotations: { groupId: 'drip', groupLabel: 'Drip',
        explanation: "Read one email series campaign's identity, name, and status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:drip group-label:"Drip"
// dex:explanation text:"Return the found result."
class GetCampaignCompleted implements Step<QueryResult<CampaignMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<CampaignMetadata>>();
  getStepType(): string { return 'DripGetCampaignCompleted'; }
  execute(_context: Context, result: QueryResult<CampaignMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Activate the campaign or confirm that it is already active. */
export class ActivateCampaignFlow implements Flow<CampaignIdentityInput> {
  private readonly completed = new ActivateCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DripActivateCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CampaignIdentityInput> {
    const operation = newActivateCampaignStep<CampaignIdentityInput>({
      stepType: 'DripActivateCampaign',
      annotations: { groupId: 'drip', groupLabel: 'Drip',
        explanation: "Activate the campaign or confirm that it is already active." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      active: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:drip group-label:"Drip"
// dex:explanation text:"Return the active result."
class ActivateCampaignCompleted implements Step<MutationResult<CampaignState>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CampaignState>>();
  getStepType(): string { return 'DripActivateCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignState>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Pause the campaign or confirm that it is already paused. */
export class PauseCampaignFlow implements Flow<CampaignIdentityInput> {
  private readonly completed = new PauseCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DripPauseCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CampaignIdentityInput> {
    const operation = newPauseCampaignStep<CampaignIdentityInput>({
      stepType: 'DripPauseCampaign',
      annotations: { groupId: 'drip', groupLabel: 'Drip',
        explanation: "Pause the campaign or confirm that it is already paused." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      paused: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:drip group-label:"Drip"
// dex:explanation text:"Return the paused result."
class PauseCampaignCompleted implements Step<MutationResult<CampaignState>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CampaignState>>();
  getStepType(): string { return 'DripPauseCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignState>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of subscribers in an email series campaign. */
export class ListCampaignSubscribersFlow implements Flow<ListCampaignSubscribersInput> {
  private readonly completed = new ListCampaignSubscribersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DripListCampaignSubscribersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCampaignSubscribersInput> {
    const operation = newListCampaignSubscribersStep<ListCampaignSubscribersInput>({
      stepType: 'DripListCampaignSubscribers',
      inputCodec: exactIntegerJSONCodec<ListCampaignSubscribersInput>(),
      annotations: { groupId: 'drip', groupLabel: 'Drip',
        explanation: "List one bounded page of subscribers in an email series campaign." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:drip group-label:"Drip"
// dex:explanation text:"Return the listed result."
class ListCampaignSubscribersCompleted implements Step<QueryResult<SubscribersPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SubscribersPage>>();
  getStepType(): string { return 'DripListCampaignSubscribersCompleted'; }
  execute(_context: Context, result: QueryResult<SubscribersPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one subscriber's email series campaign subscriptions and states. */
export class ListSubscriberCampaignSubscriptionsFlow implements Flow<SubscriberIdentityInput> {
  private readonly completed = new ListSubscriberCampaignSubscriptionsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DripListSubscriberCampaignSubscriptionsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SubscriberIdentityInput> {
    const operation = newListSubscriberCampaignSubscriptionsStep<SubscriberIdentityInput>({
      stepType: 'DripListSubscriberCampaignSubscriptions',
      annotations: { groupId: 'drip', groupLabel: 'Drip',
        explanation: "Read one subscriber's email series campaign subscriptions and states." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:drip group-label:"Drip"
// dex:explanation text:"Return the listed result."
class ListSubscriberCampaignSubscriptionsCompleted implements Step<QueryResult<CampaignSubscriptionsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<CampaignSubscriptionsPage>>();
  getStepType(): string { return 'DripListSubscriberCampaignSubscriptionsCompleted'; }
  execute(_context: Context, result: QueryResult<CampaignSubscriptionsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Subscribe an email address with bounded sends. */
export class SubscribeToCampaignFlow implements Flow<SubscribeToCampaignInput> {
  private readonly completed = new SubscribeToCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DripSubscribeToCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SubscribeToCampaignInput> {
    const operation = newSubscribeToCampaignStep<SubscribeToCampaignInput>({
      stepType: 'DripSubscribeToCampaign',
      annotations: { groupId: 'drip', groupLabel: 'Drip',
        explanation: "Subscribe an email address with bounded sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      subscribed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:drip group-label:"Drip"
// dex:explanation text:"Return the subscribed result."
class SubscribeToCampaignCompleted implements Step<MutationResult<SubscriberMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriberMetadata>>();
  getStepType(): string { return 'DripSubscribeToCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriberMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove one subscriber from one email series campaign. */
export class RemoveSubscriberFromCampaignFlow implements Flow<SubscriberCampaignIdentityInput> {
  private readonly completed = new RemoveSubscriberFromCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DripRemoveSubscriberFromCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SubscriberCampaignIdentityInput> {
    const operation = newRemoveSubscriberFromCampaignStep<SubscriberCampaignIdentityInput>({
      stepType: 'DripRemoveSubscriberFromCampaign',
      annotations: { groupId: 'drip', groupLabel: 'Drip',
        explanation: "Remove one subscriber from one email series campaign." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      removed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:drip group-label:"Drip"
// dex:explanation text:"Return the removed result."
class RemoveSubscriberFromCampaignCompleted implements Step<MutationResult<SubscriberMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriberMetadata>>();
  getStepType(): string { return 'DripRemoveSubscriberFromCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriberMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Ensure a subscriber is unsubscribed from all Drip mailings. */
export class UnsubscribeSubscriberFromAllFlow implements Flow<SubscriberIdentityInput> {
  private readonly completed = new UnsubscribeSubscriberFromAllCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DripUnsubscribeSubscriberFromAllTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SubscriberIdentityInput> {
    const operation = newUnsubscribeSubscriberFromAllStep<SubscriberIdentityInput>({
      stepType: 'DripUnsubscribeSubscriberFromAll',
      annotations: { groupId: 'drip', groupLabel: 'Drip',
        explanation: "Ensure a subscriber is unsubscribed from all Drip mailings." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      unsubscribed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:drip group-label:"Drip"
// dex:explanation text:"Return the unsubscribed result."
class UnsubscribeSubscriberFromAllCompleted implements Step<MutationResult<SubscriberMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriberMetadata>>();
  getStepType(): string { return 'DripUnsubscribeSubscriberFromAllCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriberMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one bounded page of subscriber identities and statuses. */
export class ListSubscribersFlow implements Flow<ListSubscribersInput> {
  private readonly completed = new ListSubscribersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DripListSubscribersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSubscribersInput> {
    const operation = newListSubscribersStep<ListSubscribersInput>({
      stepType: 'DripListSubscribers',
      inputCodec: exactIntegerJSONCodec<ListSubscribersInput>(),
      annotations: { groupId: 'drip', groupLabel: 'Drip',
        explanation: "Read one bounded page of subscriber identities and statuses." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:drip group-label:"Drip"
// dex:explanation text:"Return the listed result."
class ListSubscribersCompleted implements Step<QueryResult<SubscribersPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SubscribersPage>>();
  getStepType(): string { return 'DripListSubscribersCompleted'; }
  execute(_context: Context, result: QueryResult<SubscribersPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create or update one subscriber by email using Drip's upsert endpoint. */
export class UpsertSubscriberFlow implements Flow<UpsertSubscriberInput> {
  private readonly completed = new UpsertSubscriberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DripUpsertSubscriberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpsertSubscriberInput> {
    const operation = newUpsertSubscriberStep<UpsertSubscriberInput>({
      stepType: 'DripUpsertSubscriber',
      annotations: { groupId: 'drip', groupLabel: 'Drip',
        explanation: "Create or update one subscriber by email using Drip's upsert endpoint." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      upserted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:drip group-label:"Drip"
// dex:explanation text:"Return the upserted result."
class UpsertSubscriberCompleted implements Step<MutationResult<SubscriberMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriberMetadata>>();
  getStepType(): string { return 'DripUpsertSubscriberCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriberMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Permanently delete one subscriber by ID or email. */
export class DeleteSubscriberFlow implements Flow<DeleteSubscriberInput> {
  private readonly completed = new DeleteSubscriberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DripDeleteSubscriberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteSubscriberInput> {
    const operation = newDeleteSubscriberStep<DeleteSubscriberInput>({
      stepType: 'DripDeleteSubscriber',
      annotations: { groupId: 'drip', groupLabel: 'Drip',
        explanation: "Permanently delete one subscriber by ID or email." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:drip group-label:"Drip"
// dex:explanation text:"Return the deleted result."
class DeleteSubscriberCompleted implements Step<MutationResult<DeletedSubscriber>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedSubscriber>>();
  getStepType(): string { return 'DripDeleteSubscriberCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedSubscriber>): StepDecision {
    return gracefulComplete(result.value);
  }
}
