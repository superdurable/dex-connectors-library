// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newCreateAdStep,
  newCreateAdgroupStep,
  newCreateCampaignStep,
  newListAdgroupsStep,
  newListAdsStep,
  newUpdateAdStatusStep,
  newUpdateAdStep,
  newUpdateAdgroupStatusStep,
  newUpdateAdgroupStep,
  newUpdateCampaignStatusStep,
  newUpdateCampaignStep,
  type AdWriteResult,
  type AdgroupWriteResult,
  type AdgroupsPage,
  type AdsPage,
  type AdvertisingStatusResult,
  type CampaignWriteResult,
  type Connection,
  type CreateAdInput,
  type CreateAdgroupInput,
  type CreateCampaignInput,
  type ListAdgroupsInput,
  type ListAdsInput,
  type UpdateAdInput,
  type UpdateAdStatusInput,
  type UpdateAdgroupInput,
  type UpdateAdgroupStatusInput,
  type UpdateCampaignInput,
  type UpdateCampaignStatusInput,
} from '@superdurable/connector-tiktok-business';

const ConnectionName = 'tiktok-business';


/** Create a regular single-video ad. */
export class CreateAdFlow implements Flow<CreateAdInput> {
  private readonly completed = new CreateAdCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TikTokCreateAdTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateAdInput> {
    const operation = newCreateAdStep<CreateAdInput>({
      stepType: 'TikTokCreateAd',
      annotations: { groupId: 'tiktok-business', groupLabel: 'TikTok',
        explanation: "Create a regular single-video ad." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:tiktok-business group-label:"TikTok"
// dex:explanation text:"Return the created result."
class CreateAdCompleted implements Step<MutationResult<AdWriteResult>> {
  getStepType(): string { return 'TikTokCreateAdCompleted'; }
  execute(_context: Context, result: MutationResult<AdWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace an ad's name or text. */
export class UpdateAdFlow implements Flow<UpdateAdInput> {
  private readonly completed = new UpdateAdCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TikTokUpdateAdTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateAdInput> {
    const operation = newUpdateAdStep<UpdateAdInput>({
      stepType: 'TikTokUpdateAd',
      annotations: { groupId: 'tiktok-business', groupLabel: 'TikTok',
        explanation: "Replace an ad's name or text." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:tiktok-business group-label:"TikTok"
// dex:explanation text:"Return the updated result."
class UpdateAdCompleted implements Step<MutationResult<AdWriteResult>> {
  getStepType(): string { return 'TikTokUpdateAdCompleted'; }
  execute(_context: Context, result: MutationResult<AdWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a regular ad group. */
export class CreateAdgroupFlow implements Flow<CreateAdgroupInput> {
  private readonly completed = new CreateAdgroupCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TikTokCreateAdgroupTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateAdgroupInput> {
    const operation = newCreateAdgroupStep<CreateAdgroupInput>({
      stepType: 'TikTokCreateAdgroup',
      annotations: { groupId: 'tiktok-business', groupLabel: 'TikTok',
        explanation: "Create a regular ad group." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:tiktok-business group-label:"TikTok"
// dex:explanation text:"Return the created result."
class CreateAdgroupCompleted implements Step<MutationResult<AdgroupWriteResult>> {
  getStepType(): string { return 'TikTokCreateAdgroupCompleted'; }
  execute(_context: Context, result: MutationResult<AdgroupWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace an ad group name or budget. */
export class UpdateAdgroupFlow implements Flow<UpdateAdgroupInput> {
  private readonly completed = new UpdateAdgroupCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TikTokUpdateAdgroupTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateAdgroupInput> {
    const operation = newUpdateAdgroupStep<UpdateAdgroupInput>({
      stepType: 'TikTokUpdateAdgroup',
      annotations: { groupId: 'tiktok-business', groupLabel: 'TikTok',
        explanation: "Replace an ad group name or budget." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:tiktok-business group-label:"TikTok"
// dex:explanation text:"Return the updated result."
class UpdateAdgroupCompleted implements Step<MutationResult<AdgroupWriteResult>> {
  getStepType(): string { return 'TikTokUpdateAdgroupCompleted'; }
  execute(_context: Context, result: MutationResult<AdgroupWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a regular campaign. */
export class CreateCampaignFlow implements Flow<CreateCampaignInput> {
  private readonly completed = new CreateCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TikTokCreateCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateCampaignInput> {
    const operation = newCreateCampaignStep<CreateCampaignInput>({
      stepType: 'TikTokCreateCampaign',
      annotations: { groupId: 'tiktok-business', groupLabel: 'TikTok',
        explanation: "Create a regular campaign." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:tiktok-business group-label:"TikTok"
// dex:explanation text:"Return the created result."
class CreateCampaignCompleted implements Step<MutationResult<CampaignWriteResult>> {
  getStepType(): string { return 'TikTokCreateCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a campaign name or budget. */
export class UpdateCampaignFlow implements Flow<UpdateCampaignInput> {
  private readonly completed = new UpdateCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TikTokUpdateCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateCampaignInput> {
    const operation = newUpdateCampaignStep<UpdateCampaignInput>({
      stepType: 'TikTokUpdateCampaign',
      annotations: { groupId: 'tiktok-business', groupLabel: 'TikTok',
        explanation: "Replace a campaign name or budget." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:tiktok-business group-label:"TikTok"
// dex:explanation text:"Return the updated result."
class UpdateCampaignCompleted implements Step<MutationResult<CampaignWriteResult>> {
  getStepType(): string { return 'TikTokUpdateCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set a campaign status. */
export class UpdateCampaignStatusFlow implements Flow<UpdateCampaignStatusInput> {
  private readonly completed = new UpdateCampaignStatusCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TikTokUpdateCampaignStatusTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateCampaignStatusInput> {
    const operation = newUpdateCampaignStatusStep<UpdateCampaignStatusInput>({
      stepType: 'TikTokUpdateCampaignStatus',
      annotations: { groupId: 'tiktok-business', groupLabel: 'TikTok',
        explanation: "Set a campaign status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:tiktok-business group-label:"TikTok"
// dex:explanation text:"Return the updated result."
class UpdateCampaignStatusCompleted implements Step<MutationResult<AdvertisingStatusResult>> {
  getStepType(): string { return 'TikTokUpdateCampaignStatusCompleted'; }
  execute(_context: Context, result: MutationResult<AdvertisingStatusResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set an ad group status. */
export class UpdateAdgroupStatusFlow implements Flow<UpdateAdgroupStatusInput> {
  private readonly completed = new UpdateAdgroupStatusCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TikTokUpdateAdgroupStatusTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateAdgroupStatusInput> {
    const operation = newUpdateAdgroupStatusStep<UpdateAdgroupStatusInput>({
      stepType: 'TikTokUpdateAdgroupStatus',
      annotations: { groupId: 'tiktok-business', groupLabel: 'TikTok',
        explanation: "Set an ad group status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:tiktok-business group-label:"TikTok"
// dex:explanation text:"Return the updated result."
class UpdateAdgroupStatusCompleted implements Step<MutationResult<AdvertisingStatusResult>> {
  getStepType(): string { return 'TikTokUpdateAdgroupStatusCompleted'; }
  execute(_context: Context, result: MutationResult<AdvertisingStatusResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set an ad status. */
export class UpdateAdStatusFlow implements Flow<UpdateAdStatusInput> {
  private readonly completed = new UpdateAdStatusCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TikTokUpdateAdStatusTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateAdStatusInput> {
    const operation = newUpdateAdStatusStep<UpdateAdStatusInput>({
      stepType: 'TikTokUpdateAdStatus',
      annotations: { groupId: 'tiktok-business', groupLabel: 'TikTok',
        explanation: "Set an ad status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:tiktok-business group-label:"TikTok"
// dex:explanation text:"Return the updated result."
class UpdateAdStatusCompleted implements Step<MutationResult<AdvertisingStatusResult>> {
  getStepType(): string { return 'TikTokUpdateAdStatusCompleted'; }
  execute(_context: Context, result: MutationResult<AdvertisingStatusResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one page of ad groups. */
export class ListAdgroupsFlow implements Flow<ListAdgroupsInput> {
  private readonly completed = new ListAdgroupsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TikTokListAdgroupsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListAdgroupsInput> {
    const operation = newListAdgroupsStep<ListAdgroupsInput>({
      stepType: 'TikTokListAdgroups',
      annotations: { groupId: 'tiktok-business', groupLabel: 'TikTok',
        explanation: "Read one page of ad groups." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:tiktok-business group-label:"TikTok"
// dex:explanation text:"Return the listed result."
class ListAdgroupsCompleted implements Step<QueryResult<AdgroupsPage>> {
  getStepType(): string { return 'TikTokListAdgroupsCompleted'; }
  execute(_context: Context, result: QueryResult<AdgroupsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one page of ads. */
export class ListAdsFlow implements Flow<ListAdsInput> {
  private readonly completed = new ListAdsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TikTokListAdsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListAdsInput> {
    const operation = newListAdsStep<ListAdsInput>({
      stepType: 'TikTokListAds',
      annotations: { groupId: 'tiktok-business', groupLabel: 'TikTok',
        explanation: "Read one page of ads." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:tiktok-business group-label:"TikTok"
// dex:explanation text:"Return the listed result."
class ListAdsCompleted implements Step<QueryResult<AdsPage>> {
  getStepType(): string { return 'TikTokListAdsCompleted'; }
  execute(_context: Context, result: QueryResult<AdsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
