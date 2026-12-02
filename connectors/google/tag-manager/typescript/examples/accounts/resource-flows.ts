// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { Flow } from '@superdurable/dex';
import type { Connection, ListChildResourcesInput, ResourcePathInput } from '@superdurable/connector-google-tag-manager';
import {
  GetAccountFlow,
  GetContainerFlow,
  ListWorkspacesFlow,
  GetWorkspaceFlow,
  GetTagFlow,
  ListTriggersFlow,
  GetTriggerFlow,
  ListVariablesFlow,
  GetVariableFlow,
  ListFoldersFlow,
  GetFolderFlow,
  ListTemplatesFlow,
  GetTemplateFlow,
  ListEnvironmentsFlow,
  GetEnvironmentFlow,
  GetVersionFlow,
} from './resources.js';

/** Bind the resource inspection examples to one connection. */
export function resourceFlows(connection: Connection): {
  resources: Flow<ResourcePathInput>[];
  pages: Flow<ListChildResourcesInput>[];
} {
  return {
    resources: [
      new GetAccountFlow(connection),
      new GetContainerFlow(connection),
      new GetWorkspaceFlow(connection),
      new GetTagFlow(connection),
      new GetTriggerFlow(connection),
      new GetVariableFlow(connection),
      new GetFolderFlow(connection),
      new GetTemplateFlow(connection),
      new GetEnvironmentFlow(connection),
      new GetVersionFlow(connection),
    ],
    pages: [
      new ListWorkspacesFlow(connection),
      new ListTriggersFlow(connection),
      new ListVariablesFlow(connection),
      new ListFoldersFlow(connection),
      new ListTemplatesFlow(connection),
      new ListEnvironmentsFlow(connection),
    ],
  };
}
