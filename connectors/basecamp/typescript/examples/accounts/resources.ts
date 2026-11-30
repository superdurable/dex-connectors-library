// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, StepRef, forceFail, goTo, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import * as basecamp from '@superdurable/connector-basecamp';

const ConnectionName = 'basecamp';

/** Select an account resource read, supplying its resource or parent ID when needed. */
export interface ResourceRequest { operation: string; accountId: string; resourceId?: string; }

// dex:group group-id:basecamp group-label:"Basecamp"
// dex:explanation text:"Select the read and identify its account and resource."
class SelectResource implements Step<ResourceRequest> {
  readonly inputCodec = jsonCodec<ResourceRequest>();
  getStepType(): string { return 'SelectResource'; }
  execute(_context: Context, input: ResourceRequest): StepDecision {
    const accountId = input.accountId;
    switch (input.operation) {
      case 'listProjects': return goTo(new StepRef('ListProjects'), { accountId });
      case 'getProject': return goTo(new StepRef('GetProject'), { accountId, projectId: input.resourceId });
      case 'listTodos': return goTo(new StepRef('ListTodos'), { accountId, todoListId: input.resourceId });
      case 'getTodo': return goTo(new StepRef('GetTodo'), { accountId, todoId: input.resourceId });
      case 'listPeople': return goTo(new StepRef('ListPeople'), { accountId });
      case 'listProjectPeople': return goTo(new StepRef('ListProjectPeople'), { accountId, projectId: input.resourceId });
      case 'getPerson': return goTo(new StepRef('GetPerson'), { accountId, personId: input.resourceId });
      case 'listTodoLists': return goTo(new StepRef('ListTodoLists'), { accountId, todoSetId: input.resourceId });
      case 'getTodoList': return goTo(new StepRef('GetTodoList'), { accountId, todoListId: input.resourceId });
      case 'listMessages': return goTo(new StepRef('ListMessages'), { accountId, messageBoardId: input.resourceId });
      case 'getMessage': return goTo(new StepRef('GetMessage'), { accountId, messageId: input.resourceId });
      case 'listScheduleEntries': return goTo(new StepRef('ListScheduleEntries'), { accountId, scheduleId: input.resourceId });
      case 'getScheduleEntry': return goTo(new StepRef('GetScheduleEntry'), { accountId, entryId: input.resourceId });
      default: return forceFail('Unknown Basecamp resource query');
    }
  }
}

// dex:group group-id:basecamp group-label:"Basecamp"
// dex:explanation text:"Return the selected Basecamp record or page."
class ReturnResource implements Step<QueryResult<unknown>> {
  readonly inputCodec = jsonCodec<QueryResult<unknown>>();
  getStepType(): string { return 'ReturnResource'; }
  execute(_context: Context, result: QueryResult<unknown>): StepDecision { return gracefulComplete(result.value); }
}

/** Run one resource query on the saved Basecamp connection. */
export class ResourceFlow implements Flow<ResourceRequest> {
  constructor(private readonly connection: basecamp.Connection<basecamp.Operations>) {}
  getFlowType(): string { return 'BasecampResourceReadTypeScript'; }
  getSteps(): StepList<ResourceRequest> {
    const connection = this.connection, complete = new StepRef('ReturnResource');
    return StepList.startStep(new SelectResource()).otherSteps(
      basecamp.newListProjectsStep<basecamp.ListProjectsInput>({
        stepType: 'ListProjects', inputCodec: jsonCodec<basecamp.ListProjectsInput>(),
        annotations: {groupId: 'basecamp', groupLabel: 'Basecamp', explanation: 'Read the requested projects page.'},
        connection, connectionName: ConnectionName, mapToOperationInput: input => input, listed: complete,
      }),
      basecamp.newGetProjectStep<basecamp.GetProjectInput>({
        stepType: 'GetProject', inputCodec: jsonCodec<basecamp.GetProjectInput>(),
        annotations: {groupId: 'basecamp', groupLabel: 'Basecamp', explanation: 'Read the requested project.'},
        connection, connectionName: ConnectionName, mapToOperationInput: input => input, found: complete,
      }),
      basecamp.newListTodosStep<basecamp.ListTodosInput>({
        stepType: 'ListTodos', inputCodec: jsonCodec<basecamp.ListTodosInput>(),
        annotations: {groupId: 'basecamp', groupLabel: 'Basecamp', explanation: 'Read the requested todos page.'},
        connection, connectionName: ConnectionName, mapToOperationInput: input => input, listed: complete,
      }),
      basecamp.newGetTodoStep<basecamp.GetTodoInput>({
        stepType: 'GetTodo', inputCodec: jsonCodec<basecamp.GetTodoInput>(),
        annotations: {groupId: 'basecamp', groupLabel: 'Basecamp', explanation: 'Read the requested todo.'},
        connection, connectionName: ConnectionName, mapToOperationInput: input => input, found: complete,
      }),
      basecamp.newListPeopleStep<basecamp.ListPeopleInput>({
        stepType: 'ListPeople', inputCodec: jsonCodec<basecamp.ListPeopleInput>(),
        annotations: {groupId: 'basecamp', groupLabel: 'Basecamp', explanation: 'Read the requested people page.'},
        connection, connectionName: ConnectionName, mapToOperationInput: input => input, listed: complete,
      }),
      basecamp.newListProjectPeopleStep<basecamp.ListProjectPeopleInput>({
        stepType: 'ListProjectPeople', inputCodec: jsonCodec<basecamp.ListProjectPeopleInput>(),
        annotations: {groupId: 'basecamp', groupLabel: 'Basecamp', explanation: 'Read the requested people page.'},
        connection, connectionName: ConnectionName, mapToOperationInput: input => input, listed: complete,
      }),
      basecamp.newGetPersonStep<basecamp.GetPersonInput>({
        stepType: 'GetPerson', inputCodec: jsonCodec<basecamp.GetPersonInput>(),
        annotations: {groupId: 'basecamp', groupLabel: 'Basecamp', explanation: 'Read the requested person.'},
        connection, connectionName: ConnectionName, mapToOperationInput: input => input, found: complete,
      }),
      basecamp.newListTodoListsStep<basecamp.ListTodoListsInput>({
        stepType: 'ListTodoLists', inputCodec: jsonCodec<basecamp.ListTodoListsInput>(),
        annotations: {groupId: 'basecamp', groupLabel: 'Basecamp', explanation: 'Read the requested todo lists page.'},
        connection, connectionName: ConnectionName, mapToOperationInput: input => input, listed: complete,
      }),
      basecamp.newGetTodoListStep<basecamp.GetTodoListInput>({
        stepType: 'GetTodoList', inputCodec: jsonCodec<basecamp.GetTodoListInput>(),
        annotations: {groupId: 'basecamp', groupLabel: 'Basecamp', explanation: 'Read the requested todo list.'},
        connection, connectionName: ConnectionName, mapToOperationInput: input => input, found: complete,
      }),
      basecamp.newListMessagesStep<basecamp.ListMessagesInput>({
        stepType: 'ListMessages', inputCodec: jsonCodec<basecamp.ListMessagesInput>(),
        annotations: {groupId: 'basecamp', groupLabel: 'Basecamp', explanation: 'Read the requested messages page.'},
        connection, connectionName: ConnectionName, mapToOperationInput: input => input, listed: complete,
      }),
      basecamp.newGetMessageStep<basecamp.GetMessageInput>({
        stepType: 'GetMessage', inputCodec: jsonCodec<basecamp.GetMessageInput>(),
        annotations: {groupId: 'basecamp', groupLabel: 'Basecamp', explanation: 'Read the requested message.'},
        connection, connectionName: ConnectionName, mapToOperationInput: input => input, found: complete,
      }),
      basecamp.newListScheduleEntriesStep<basecamp.ListScheduleEntriesInput>({
        stepType: 'ListScheduleEntries', inputCodec: jsonCodec<basecamp.ListScheduleEntriesInput>(),
        annotations: {groupId: 'basecamp', groupLabel: 'Basecamp', explanation: 'Read the requested schedule entries page.'},
        connection, connectionName: ConnectionName, mapToOperationInput: input => input, listed: complete,
      }),
      basecamp.newGetScheduleEntryStep<basecamp.GetScheduleEntryInput>({
        stepType: 'GetScheduleEntry', inputCodec: jsonCodec<basecamp.GetScheduleEntryInput>(),
        annotations: {groupId: 'basecamp', groupLabel: 'Basecamp', explanation: 'Read the requested schedule entry.'},
        connection, connectionName: ConnectionName, mapToOperationInput: input => input, found: complete,
      }),
      new ReturnResource(),
    );
  }
  getPersistenceSchema() { return {}; }
}
