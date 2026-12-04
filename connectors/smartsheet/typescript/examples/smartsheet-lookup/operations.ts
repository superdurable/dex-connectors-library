// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Codec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type ColumnPage,
  type ColumnSummary,
  type FolderSummary,
  type GetColumnInput,
  type GetFolderInput,
  type GetRowInput,
  type GetWorkspaceInput,
  type ListColumnsInput,
  type ListWorkspacesInput,
  type SheetRow,
  type WorkspacePage,
  type WorkspaceSummary,
  newGetRowStep,
  newListColumnsStep,
  newGetColumnStep,
  newGetFolderStep,
  newListWorkspacesStep,
  newGetWorkspaceStep,
} from '@superdurable/connector-smartsheet';

import { parseProviderJSON } from '../../src/client.js';

const ConnectionName = 'smartsheet';
/** Preserve raw cell numbers when a Dex Step receives a row result. */
export function rowResultCodec<Result extends { value: SheetRow }>(): Codec<Result> {
  const json = jsonCodec<Result>();
  return {
    ...json,
    decode(input) {
      const decoded = json.decode(input);
      if (input.kind !== 'json') throw new TypeError('Smartsheet row result must be JSON');
      const { value } = parseProviderJSON(input.data) as Result;
      return { ...decoded, value: { ...decoded.value, cells: value.cells } };
    },
  };
}


/** Read one row and its cells from a sheet. */
export class GetRowFlow implements Flow<GetRowInput> {
  private readonly completed = new GetRowCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetGetRowTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<GetRowInput> {
    const operation = newGetRowStep<GetRowInput>({
      stepType: 'SmartsheetGetRow',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Read one row and its cells from a sheet." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class GetRowCompleted implements Step<QueryResult<SheetRow>> {
  readonly inputCodec = rowResultCodec<QueryResult<SheetRow>>();
  getStepType(): string { return 'SmartsheetGetRowCompleted'; }
  execute(context: Context, result: QueryResult<SheetRow>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List a sheet's columns one page at a time. */
export class ListColumnsFlow implements Flow<ListColumnsInput> {
  private readonly completed = new ListColumnsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetListColumnsTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<ListColumnsInput> {
    const operation = newListColumnsStep<ListColumnsInput>({
      stepType: 'SmartsheetListColumns',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "List a sheet's columns one page at a time." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class ListColumnsCompleted implements Step<QueryResult<ColumnPage>> {
  getStepType(): string { return 'SmartsheetListColumnsCompleted'; }
  execute(context: Context, result: QueryResult<ColumnPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Get one column definition from a sheet. */
export class GetColumnFlow implements Flow<GetColumnInput> {
  private readonly completed = new GetColumnCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetGetColumnTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<GetColumnInput> {
    const operation = newGetColumnStep<GetColumnInput>({
      stepType: 'SmartsheetGetColumn',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Get one column definition from a sheet." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class GetColumnCompleted implements Step<QueryResult<ColumnSummary>> {
  getStepType(): string { return 'SmartsheetGetColumnCompleted'; }
  execute(context: Context, result: QueryResult<ColumnSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Get one folder's metadata. */
export class GetFolderFlow implements Flow<GetFolderInput> {
  private readonly completed = new GetFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetGetFolderTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<GetFolderInput> {
    const operation = newGetFolderStep<GetFolderInput>({
      stepType: 'SmartsheetGetFolder',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Get one folder's metadata." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class GetFolderCompleted implements Step<QueryResult<FolderSummary>> {
  getStepType(): string { return 'SmartsheetGetFolderCompleted'; }
  execute(context: Context, result: QueryResult<FolderSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List accessible workspaces with token pagination. */
export class ListWorkspacesFlow implements Flow<ListWorkspacesInput> {
  private readonly completed = new ListWorkspacesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetListWorkspacesTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<ListWorkspacesInput> {
    const operation = newListWorkspacesStep<ListWorkspacesInput>({
      stepType: 'SmartsheetListWorkspaces',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "List accessible workspaces with token pagination." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class ListWorkspacesCompleted implements Step<QueryResult<WorkspacePage>> {
  getStepType(): string { return 'SmartsheetListWorkspacesCompleted'; }
  execute(context: Context, result: QueryResult<WorkspacePage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Get one workspace's metadata. */
export class GetWorkspaceFlow implements Flow<GetWorkspaceInput> {
  private readonly completed = new GetWorkspaceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetGetWorkspaceTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<GetWorkspaceInput> {
    const operation = newGetWorkspaceStep<GetWorkspaceInput>({
      stepType: 'SmartsheetGetWorkspace',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Get one workspace's metadata." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class GetWorkspaceCompleted implements Step<QueryResult<WorkspaceSummary>> {
  getStepType(): string { return 'SmartsheetGetWorkspaceCompleted'; }
  execute(context: Context, result: QueryResult<WorkspaceSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
