// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type ListChildResourcesInput,
  type ResourcePathInput,
  type TagManagerResource,
  type TagManagerResourcesPage,
  newGetAccountStep,
  newGetContainerStep,
  newListWorkspacesStep,
  newGetWorkspaceStep,
  newGetTagStep,
  newListTriggersStep,
  newGetTriggerStep,
  newListVariablesStep,
  newGetVariableStep,
  newListFoldersStep,
  newGetFolderStep,
  newListTemplatesStep,
  newGetTemplateStep,
  newListEnvironmentsStep,
  newGetEnvironmentStep,
  newGetVersionStep,
} from '@superdurable/connector-google-tag-manager';

const ConnectionName = 'google-tag-manager';


// dex:group group-id:tag-manager group-label:"Google Tag Manager"
// dex:explanation text:"Return the projected resource result."
class ReturnResource implements Step<QueryResult<TagManagerResource>> {
  readonly inputCodec = jsonCodec<QueryResult<TagManagerResource>>();
  getStepType(): string { return 'TagManagerReturnResource'; }
  execute(_context: Context, result: QueryResult<TagManagerResource>): StepDecision {
    return gracefulComplete(result.value);
  }
}


// dex:group group-id:tag-manager group-label:"Google Tag Manager"
// dex:explanation text:"Return the projected resource result."
class ReturnResourcePage implements Step<QueryResult<TagManagerResourcesPage>> {
  readonly inputCodec = jsonCodec<QueryResult<TagManagerResourcesPage>>();
  getStepType(): string { return 'TagManagerReturnResourcePage'; }
  execute(_context: Context, result: QueryResult<TagManagerResourcesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one account by its API path. */
export class GetAccountFlow implements Flow<ResourcePathInput> {
  private readonly complete = new ReturnResource();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerGetAccountTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ResourcePathInput> {
    const operation = newGetAccountStep<ResourcePathInput>({
      stepType: 'TagManagerGetAccount',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'Read one account by its API path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** Read one container by its API path. */
export class GetContainerFlow implements Flow<ResourcePathInput> {
  private readonly complete = new ReturnResource();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerGetContainerTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ResourcePathInput> {
    const operation = newGetContainerStep<ResourcePathInput>({
      stepType: 'TagManagerGetContainer',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'Read one container by its API path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** List workspaces under the supplied parent. */
export class ListWorkspacesFlow implements Flow<ListChildResourcesInput> {
  private readonly complete = new ReturnResourcePage();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerListWorkspacesTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ListChildResourcesInput> {
    const operation = newListWorkspacesStep<ListChildResourcesInput>({
      stepType: 'TagManagerListWorkspaces',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'List workspaces under the supplied parent.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** Read one workspace by its API path. */
export class GetWorkspaceFlow implements Flow<ResourcePathInput> {
  private readonly complete = new ReturnResource();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerGetWorkspaceTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ResourcePathInput> {
    const operation = newGetWorkspaceStep<ResourcePathInput>({
      stepType: 'TagManagerGetWorkspace',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'Read one workspace by its API path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** Read one tag by its API path. */
export class GetTagFlow implements Flow<ResourcePathInput> {
  private readonly complete = new ReturnResource();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerGetTagTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ResourcePathInput> {
    const operation = newGetTagStep<ResourcePathInput>({
      stepType: 'TagManagerGetTag',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'Read one tag by its API path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** List triggers under the supplied parent. */
export class ListTriggersFlow implements Flow<ListChildResourcesInput> {
  private readonly complete = new ReturnResourcePage();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerListTriggersTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ListChildResourcesInput> {
    const operation = newListTriggersStep<ListChildResourcesInput>({
      stepType: 'TagManagerListTriggers',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'List triggers under the supplied parent.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** Read one trigger by its API path. */
export class GetTriggerFlow implements Flow<ResourcePathInput> {
  private readonly complete = new ReturnResource();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerGetTriggerTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ResourcePathInput> {
    const operation = newGetTriggerStep<ResourcePathInput>({
      stepType: 'TagManagerGetTrigger',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'Read one trigger by its API path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** List variables under the supplied parent. */
export class ListVariablesFlow implements Flow<ListChildResourcesInput> {
  private readonly complete = new ReturnResourcePage();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerListVariablesTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ListChildResourcesInput> {
    const operation = newListVariablesStep<ListChildResourcesInput>({
      stepType: 'TagManagerListVariables',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'List variables under the supplied parent.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** Read one variable by its API path. */
export class GetVariableFlow implements Flow<ResourcePathInput> {
  private readonly complete = new ReturnResource();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerGetVariableTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ResourcePathInput> {
    const operation = newGetVariableStep<ResourcePathInput>({
      stepType: 'TagManagerGetVariable',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'Read one variable by its API path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** List folders under the supplied parent. */
export class ListFoldersFlow implements Flow<ListChildResourcesInput> {
  private readonly complete = new ReturnResourcePage();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerListFoldersTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ListChildResourcesInput> {
    const operation = newListFoldersStep<ListChildResourcesInput>({
      stepType: 'TagManagerListFolders',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'List folders under the supplied parent.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** Read one folder by its API path. */
export class GetFolderFlow implements Flow<ResourcePathInput> {
  private readonly complete = new ReturnResource();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerGetFolderTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ResourcePathInput> {
    const operation = newGetFolderStep<ResourcePathInput>({
      stepType: 'TagManagerGetFolder',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'Read one folder by its API path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** List templates under the supplied parent. */
export class ListTemplatesFlow implements Flow<ListChildResourcesInput> {
  private readonly complete = new ReturnResourcePage();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerListTemplatesTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ListChildResourcesInput> {
    const operation = newListTemplatesStep<ListChildResourcesInput>({
      stepType: 'TagManagerListTemplates',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'List templates under the supplied parent.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** Read one template by its API path. */
export class GetTemplateFlow implements Flow<ResourcePathInput> {
  private readonly complete = new ReturnResource();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerGetTemplateTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ResourcePathInput> {
    const operation = newGetTemplateStep<ResourcePathInput>({
      stepType: 'TagManagerGetTemplate',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'Read one template by its API path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** List environments under the supplied parent. */
export class ListEnvironmentsFlow implements Flow<ListChildResourcesInput> {
  private readonly complete = new ReturnResourcePage();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerListEnvironmentsTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ListChildResourcesInput> {
    const operation = newListEnvironmentsStep<ListChildResourcesInput>({
      stepType: 'TagManagerListEnvironments',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'List environments under the supplied parent.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** Read one environment by its API path. */
export class GetEnvironmentFlow implements Flow<ResourcePathInput> {
  private readonly complete = new ReturnResource();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerGetEnvironmentTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ResourcePathInput> {
    const operation = newGetEnvironmentStep<ResourcePathInput>({
      stepType: 'TagManagerGetEnvironment',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'Read one environment by its API path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}


/** Read one version by its API path. */
export class GetVersionFlow implements Flow<ResourcePathInput> {
  private readonly complete = new ReturnResource();
  /** Bind the static Tag Manager connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the registered example Flow type. */
  getFlowType(): string { return 'TagManagerGetVersionTypeScript'; }
  /** Run the query and return its result. */
  getSteps(): StepList<ResourcePathInput> {
    const operation = newGetVersionStep<ResourcePathInput>({
      stepType: 'TagManagerGetVersion',
      annotations: { groupId: 'tag-manager', groupLabel: 'Google Tag Manager', explanation: 'Read one version by its API path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(operation).otherSteps(this.complete);
  }
}
