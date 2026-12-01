// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, StepRef, goTo, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import { newCreateFileSearchStoreStep, newDeleteFileSearchStoreStep, type CreateFileSearchStoreInput, type DeleteFileSearchStoreOutput, newGetFileSearchStoreStep, newListFileSearchStoresStep, type Connection, type FileSearchStore, type FileSearchStoresPage, type ListFileSearchStoresInput } from '@superdurable/connector-google-gemini';

/** Project connection used by the File Search Worker. */
export const ConnectionName = 'gemini-file-search';

/** Read the first store from the requested page, returning null on an empty page. */
export class InspectFileSearchStoreFlow implements Flow<ListFileSearchStoresInput> {
  /** Bind the project connection at Worker startup. */
  constructor(private readonly connection: Connection) {}
  /** Stable Flow identity. */
  getFlowType() { return 'InspectGeminiFileSearchStore'; }
  /** Wire the list and get happy paths. */
  getSteps() {
    const selected = new SelectStore();
    const complete = new ReturnStore();
    // dex:group group-id:stores group-label:"Gemini File Search"
    // dex:explanation text:"Look up a store by its resource name."
    const get = newGetFileSearchStoreStep({
      stepType: 'ReadGeminiStore', connection: this.connection, connectionName: ConnectionName,
      annotations: { groupId: 'stores', groupLabel: 'Gemini File Search', explanation: 'Look up the selected store.' },
      mapToOperationInput: (name: string) => ({ name }), found: complete,
    });
    // dex:group group-id:stores group-label:"Gemini File Search"
    // dex:explanation text:"List the requested page of stores."
    const list = newListFileSearchStoresStep({
      stepType: 'ListGeminiStores', connection: this.connection, connectionName: ConnectionName,
      annotations: { groupId: 'stores', groupLabel: 'Gemini File Search', explanation: 'List a page of File Search stores.' },
      mapToOperationInput: (page: ListFileSearchStoresInput) => page, listed: selected,
    });
    return StepList.startStep(list).otherSteps(selected, get, complete);
  }
  /** The Flow stores no Attributes or Streams. */
  getPersistenceSchema() { return {}; }
}

// dex:group group-id:stores group-label:"Gemini File Search"
// dex:explanation text:"Select the first store, or complete when the page is empty."
class SelectStore implements Step<QueryResult<FileSearchStoresPage>> {
  getStepType() { return 'SelectGeminiStore'; }
  execute(_context: Context, result: QueryResult<FileSearchStoresPage>): StepDecision {
    const store = result.value.fileSearchStores?.[0];
    return store ? goTo(new StepRef('ReadGeminiStore'), store.name) : gracefulComplete(null);
  }
}

// dex:group group-id:stores group-label:"Gemini File Search"
// dex:explanation text:"Return the selected store metadata."
class ReturnStore implements Step<QueryResult<FileSearchStore>> {
  getStepType() { return 'ReturnGeminiStore'; }
  execute(_context: Context, result: QueryResult<FileSearchStore>): StepDecision { return gracefulComplete(result.value); }
}

/** Create an empty store and remove the resource returned by Gemini. */
export class TemporaryFileSearchStoreFlow implements Flow<CreateFileSearchStoreInput> {
  constructor(private readonly connection: Connection) {}
  getFlowType() { return 'TemporaryGeminiFileSearchStore'; }
  getPersistenceSchema() { return {}; }
  getSteps() {
    const complete = new ReturnDeletedStore();
    // dex:group group-id:stores group-label:"Gemini File Search"
    // dex:explanation text:"Delete the newly created empty store."
    const remove = newDeleteFileSearchStoreStep({
      annotations: { groupId: 'stores', groupLabel: 'Gemini File Search', explanation: 'Delete the newly created store.' },
      stepType: 'DeleteTemporaryStore', connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: (result: MutationResult<FileSearchStore>) => ({ name: result.value.name }), deleted: complete,
    });
    // dex:group group-id:stores group-label:"Gemini File Search"
    // dex:explanation text:"Create an empty store with the requested display name."
    const create = newCreateFileSearchStoreStep({
      annotations: { groupId: 'stores', groupLabel: 'Gemini File Search', explanation: 'Create an empty File Search store.' },
      stepType: 'CreateTemporaryStore', connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: (input: CreateFileSearchStoreInput) => input, created: remove,
    });
    return StepList.startStep(create).otherSteps(remove, complete);
  }
}

// dex:group group-id:stores group-label:"Gemini File Search"
// dex:explanation text:"Return the deleted store name."
class ReturnDeletedStore implements Step<MutationResult<DeleteFileSearchStoreOutput>> {
  getStepType() { return 'ReturnDeletedStore'; }
  execute(_context: Context, result: MutationResult<DeleteFileSearchStoreOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}
