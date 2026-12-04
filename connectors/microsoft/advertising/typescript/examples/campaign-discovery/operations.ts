// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newCreateAdGroupStep,
  newCreateCampaignStep,
  newCreateKeywordStep,
  newCreateResponsiveSearchAdStep,
  newDeleteAdGroupStep,
  newDeleteAdStep,
  newDeleteCampaignStep,
  newDeleteKeywordStep,
  newGetAdGroupStep,
  newGetAdStep,
  newGetCampaignStep,
  newGetKeywordStep,
  newListAdGroupsStep,
  newListAdsStep,
  newListKeywordsStep,
  newUpdateAdGroupStep,
  newUpdateAdStep,
  newUpdateCampaignStep,
  newUpdateKeywordStep,
  type AdGroupMutationResult,
  type AdGroupSummary,
  type AdGroupsPage,
  type AdMutationResult,
  type AdSummary,
  type AdsPage,
  type CampaignMutationResult,
  type CampaignSummary,
  type Connection,
  type CreateAdGroupInput,
  type CreateCampaignInput,
  type CreateKeywordInput,
  type CreateResponsiveSearchAdInput,
  type DeleteAdGroupInput,
  type DeleteAdInput,
  type DeleteCampaignInput,
  type DeleteKeywordInput,
  type GetAdGroupInput,
  type GetAdInput,
  type GetCampaignInput,
  type GetKeywordInput,
  type KeywordMutationResult,
  type KeywordSummary,
  type KeywordsPage,
  type ListAdGroupsInput,
  type ListAdsInput,
  type ListKeywordsInput,
  type UpdateAdGroupInput,
  type UpdateAdInput,
  type UpdateCampaignInput,
  type UpdateKeywordInput,
} from '@superdurable/connector-microsoft-advertising';

const ConnectionName = 'microsoft-advertising';


/** List responsive search ads in one ad group. */
export class ListAdsFlow implements Flow<ListAdsInput> {
  private readonly completed = new ListAdsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingListAdsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListAdsInput> {
    const operation = newListAdsStep<ListAdsInput>({
      stepType: 'MicrosoftAdvertisingListAds',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "List responsive search ads in one ad group." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the listed result."
class ListAdsCompleted implements Step<QueryResult<AdsPage>> {
  getStepType(): string { return 'MicrosoftAdvertisingListAdsCompleted'; }
  execute(_context: Context, result: QueryResult<AdsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one responsive search ad by ID. */
export class GetAdFlow implements Flow<GetAdInput> {
  private readonly completed = new GetAdCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingGetAdTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetAdInput> {
    const operation = newGetAdStep<GetAdInput>({
      stepType: 'MicrosoftAdvertisingGetAd',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Read one responsive search ad by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the found result."
class GetAdCompleted implements Step<QueryResult<AdSummary>> {
  getStepType(): string { return 'MicrosoftAdvertisingGetAdCompleted'; }
  execute(_context: Context, result: QueryResult<AdSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one paused responsive search ad. */
export class CreateResponsiveSearchAdFlow implements Flow<CreateResponsiveSearchAdInput> {
  private readonly completed = new CreateResponsiveSearchAdCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingCreateResponsiveSearchAdTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateResponsiveSearchAdInput> {
    const operation = newCreateResponsiveSearchAdStep<CreateResponsiveSearchAdInput>({
      stepType: 'MicrosoftAdvertisingCreateResponsiveSearchAd',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Create one paused responsive search ad." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the created result."
class CreateResponsiveSearchAdCompleted implements Step<MutationResult<AdMutationResult>> {
  getStepType(): string { return 'MicrosoftAdvertisingCreateResponsiveSearchAdCompleted'; }
  execute(_context: Context, result: MutationResult<AdMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace an ad's serving status. */
export class UpdateAdFlow implements Flow<UpdateAdInput> {
  private readonly completed = new UpdateAdCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingUpdateAdTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateAdInput> {
    const operation = newUpdateAdStep<UpdateAdInput>({
      stepType: 'MicrosoftAdvertisingUpdateAd',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Replace an ad's serving status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the updated result."
class UpdateAdCompleted implements Step<MutationResult<AdMutationResult>> {
  getStepType(): string { return 'MicrosoftAdvertisingUpdateAdCompleted'; }
  execute(_context: Context, result: MutationResult<AdMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one ad by ID. */
export class DeleteAdFlow implements Flow<DeleteAdInput> {
  private readonly completed = new DeleteAdCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingDeleteAdTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteAdInput> {
    const operation = newDeleteAdStep<DeleteAdInput>({
      stepType: 'MicrosoftAdvertisingDeleteAd',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Delete one ad by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the deleted result."
class DeleteAdCompleted implements Step<MutationResult<AdMutationResult>> {
  getStepType(): string { return 'MicrosoftAdvertisingDeleteAdCompleted'; }
  execute(_context: Context, result: MutationResult<AdMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List keywords in one ad group. */
export class ListKeywordsFlow implements Flow<ListKeywordsInput> {
  private readonly completed = new ListKeywordsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingListKeywordsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListKeywordsInput> {
    const operation = newListKeywordsStep<ListKeywordsInput>({
      stepType: 'MicrosoftAdvertisingListKeywords',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "List keywords in one ad group." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the listed result."
class ListKeywordsCompleted implements Step<QueryResult<KeywordsPage>> {
  getStepType(): string { return 'MicrosoftAdvertisingListKeywordsCompleted'; }
  execute(_context: Context, result: QueryResult<KeywordsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one keyword by ID in an ad group. */
export class GetKeywordFlow implements Flow<GetKeywordInput> {
  private readonly completed = new GetKeywordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingGetKeywordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetKeywordInput> {
    const operation = newGetKeywordStep<GetKeywordInput>({
      stepType: 'MicrosoftAdvertisingGetKeyword',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Read one keyword by ID in an ad group." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the found result."
class GetKeywordCompleted implements Step<QueryResult<KeywordSummary>> {
  getStepType(): string { return 'MicrosoftAdvertisingGetKeywordCompleted'; }
  execute(_context: Context, result: QueryResult<KeywordSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one paused keyword in an ad group. */
export class CreateKeywordFlow implements Flow<CreateKeywordInput> {
  private readonly completed = new CreateKeywordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingCreateKeywordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateKeywordInput> {
    const operation = newCreateKeywordStep<CreateKeywordInput>({
      stepType: 'MicrosoftAdvertisingCreateKeyword',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Create one paused keyword in an ad group." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the created result."
class CreateKeywordCompleted implements Step<MutationResult<KeywordMutationResult>> {
  getStepType(): string { return 'MicrosoftAdvertisingCreateKeywordCompleted'; }
  execute(_context: Context, result: MutationResult<KeywordMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace one keyword's status. */
export class UpdateKeywordFlow implements Flow<UpdateKeywordInput> {
  private readonly completed = new UpdateKeywordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingUpdateKeywordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateKeywordInput> {
    const operation = newUpdateKeywordStep<UpdateKeywordInput>({
      stepType: 'MicrosoftAdvertisingUpdateKeyword',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Replace one keyword's status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the updated result."
class UpdateKeywordCompleted implements Step<MutationResult<KeywordMutationResult>> {
  getStepType(): string { return 'MicrosoftAdvertisingUpdateKeywordCompleted'; }
  execute(_context: Context, result: MutationResult<KeywordMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one keyword by ID. */
export class DeleteKeywordFlow implements Flow<DeleteKeywordInput> {
  private readonly completed = new DeleteKeywordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingDeleteKeywordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteKeywordInput> {
    const operation = newDeleteKeywordStep<DeleteKeywordInput>({
      stepType: 'MicrosoftAdvertisingDeleteKeyword',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Delete one keyword by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the deleted result."
class DeleteKeywordCompleted implements Step<MutationResult<KeywordMutationResult>> {
  getStepType(): string { return 'MicrosoftAdvertisingDeleteKeywordCompleted'; }
  execute(_context: Context, result: MutationResult<KeywordMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List ad groups in one campaign. */
export class ListAdGroupsFlow implements Flow<ListAdGroupsInput> {
  private readonly completed = new ListAdGroupsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingListAdGroupsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListAdGroupsInput> {
    const operation = newListAdGroupsStep<ListAdGroupsInput>({
      stepType: 'MicrosoftAdvertisingListAdGroups',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "List ad groups in one campaign." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the listed result."
class ListAdGroupsCompleted implements Step<QueryResult<AdGroupsPage>> {
  getStepType(): string { return 'MicrosoftAdvertisingListAdGroupsCompleted'; }
  execute(_context: Context, result: QueryResult<AdGroupsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one ad group in a campaign by ID. */
export class GetAdGroupFlow implements Flow<GetAdGroupInput> {
  private readonly completed = new GetAdGroupCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingGetAdGroupTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetAdGroupInput> {
    const operation = newGetAdGroupStep<GetAdGroupInput>({
      stepType: 'MicrosoftAdvertisingGetAdGroup',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Read one ad group in a campaign by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the found result."
class GetAdGroupCompleted implements Step<QueryResult<AdGroupSummary>> {
  getStepType(): string { return 'MicrosoftAdvertisingGetAdGroupCompleted'; }
  execute(_context: Context, result: QueryResult<AdGroupSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a paused ad group with a unique name within its campaign. */
export class CreateAdGroupFlow implements Flow<CreateAdGroupInput> {
  private readonly completed = new CreateAdGroupCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingCreateAdGroupTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateAdGroupInput> {
    const operation = newCreateAdGroupStep<CreateAdGroupInput>({
      stepType: 'MicrosoftAdvertisingCreateAdGroup',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Create a paused ad group with a unique name within its campaign." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the created result."
class CreateAdGroupCompleted implements Step<MutationResult<AdGroupMutationResult>> {
  getStepType(): string { return 'MicrosoftAdvertisingCreateAdGroupCompleted'; }
  execute(_context: Context, result: MutationResult<AdGroupMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace an ad group's name or status. */
export class UpdateAdGroupFlow implements Flow<UpdateAdGroupInput> {
  private readonly completed = new UpdateAdGroupCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingUpdateAdGroupTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateAdGroupInput> {
    const operation = newUpdateAdGroupStep<UpdateAdGroupInput>({
      stepType: 'MicrosoftAdvertisingUpdateAdGroup',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Replace an ad group's name or status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the updated result."
class UpdateAdGroupCompleted implements Step<MutationResult<AdGroupMutationResult>> {
  getStepType(): string { return 'MicrosoftAdvertisingUpdateAdGroupCompleted'; }
  execute(_context: Context, result: MutationResult<AdGroupMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one ad group in its campaign. */
export class DeleteAdGroupFlow implements Flow<DeleteAdGroupInput> {
  private readonly completed = new DeleteAdGroupCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingDeleteAdGroupTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteAdGroupInput> {
    const operation = newDeleteAdGroupStep<DeleteAdGroupInput>({
      stepType: 'MicrosoftAdvertisingDeleteAdGroup',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Delete one ad group in its campaign." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the deleted result."
class DeleteAdGroupCompleted implements Step<MutationResult<AdGroupMutationResult>> {
  getStepType(): string { return 'MicrosoftAdvertisingDeleteAdGroupCompleted'; }
  execute(_context: Context, result: MutationResult<AdGroupMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one campaign by ID in an account. */
export class GetCampaignFlow implements Flow<GetCampaignInput> {
  private readonly completed = new GetCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingGetCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCampaignInput> {
    const operation = newGetCampaignStep<GetCampaignInput>({
      stepType: 'MicrosoftAdvertisingGetCampaign',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Read one campaign by ID in an account." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the found result."
class GetCampaignCompleted implements Step<QueryResult<CampaignSummary>> {
  getStepType(): string { return 'MicrosoftAdvertisingGetCampaignCompleted'; }
  execute(_context: Context, result: QueryResult<CampaignSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one paused search campaign with its daily budget. */
export class CreateCampaignFlow implements Flow<CreateCampaignInput> {
  private readonly completed = new CreateCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingCreateCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateCampaignInput> {
    const operation = newCreateCampaignStep<CreateCampaignInput>({
      stepType: 'MicrosoftAdvertisingCreateCampaign',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Create one paused search campaign with its daily budget." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the created result."
class CreateCampaignCompleted implements Step<MutationResult<CampaignMutationResult>> {
  getStepType(): string { return 'MicrosoftAdvertisingCreateCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set a campaign name, status, or daily budget. */
export class UpdateCampaignFlow implements Flow<UpdateCampaignInput> {
  private readonly completed = new UpdateCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingUpdateCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateCampaignInput> {
    const operation = newUpdateCampaignStep<UpdateCampaignInput>({
      stepType: 'MicrosoftAdvertisingUpdateCampaign',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Set a campaign name, status, or daily budget." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the updated result."
class UpdateCampaignCompleted implements Step<MutationResult<CampaignMutationResult>> {
  getStepType(): string { return 'MicrosoftAdvertisingUpdateCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one campaign by ID. */
export class DeleteCampaignFlow implements Flow<DeleteCampaignInput> {
  private readonly completed = new DeleteCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MicrosoftAdvertisingDeleteCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteCampaignInput> {
    const operation = newDeleteCampaignStep<DeleteCampaignInput>({
      stepType: 'MicrosoftAdvertisingDeleteCampaign',
      annotations: { groupId: 'microsoft-advertising', groupLabel: 'Microsoft Advertising',
        explanation: "Delete one campaign by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-advertising group-label:"Microsoft Advertising"
// dex:explanation text:"Return the deleted result."
class DeleteCampaignCompleted implements Step<MutationResult<CampaignMutationResult>> {
  getStepType(): string { return 'MicrosoftAdvertisingDeleteCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}
