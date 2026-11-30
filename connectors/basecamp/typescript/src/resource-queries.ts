// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import type { BasecampClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { resourceRecords } from './resource-json.js';
import * as resources from './resources.js';

/** Validate a positive Basecamp resource ID of up to sixteen ASCII digits. */
export function resourceID(value: string): string {
  if (typeof value !== 'string' || !value.length || value.length > 16 || value[0] === '0' || /[^0-9]/.test(value))
    throw new TypeError('invalid resource identifier');
  return value;
}
function resourceQuery<Input, Output>(client: BasecampClient, definition: QueryDefinition,
  location: (input: Input) => [string, string], invalidIds: string, empty: () => Output,
  decode: (body: Uint8Array, expected: string) => Output): Query<Input, Output> {
  return {
    definition: () => definition,
    async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
      const failure = (kind: Failure['kind'], message: string): Failure => ({kind, message, provider: 'basecamp', operation: definition.operation.operationId});
      const branch = (name: string, kind: Failure['kind'], message: string) => newQueryBranch(name, empty(), {}, failure(kind, message));
      let path: string, expected: string;
      try { [path, expected] = location(input); }
      catch { return branch('defect', 'VALIDATION', invalidIds); }
      const response = await client.getAccountResource(call, path);
      if (response.error === 'credential') return branch('defect', 'AUTHENTICATION', 'Basecamp credentials are unavailable');
      if (response.error === 'request' || response.error === 'refresh') return newQueryRetry(failure('TRANSPORT', 'Basecamp request failed'));
      if (response.status === 429) return newQueryRetry(failure('RATE_LIMIT', 'Basecamp rate limited the request'), response.retryAfterMs);
      if (response.status === 408 || response.status >= 500) return newQueryRetry(failure('AVAILABILITY', 'Basecamp is temporarily unavailable'), response.retryAfterMs);
      if (response.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE', 'Basecamp response exceeded the configured limit');
      if (expected && response.status === 404) return branch('notFound', 'NOT_FOUND', 'Basecamp resource does not exist');
      if (response.status !== 200) return branch('providerRejected', 'PROVIDER_REJECTION', `Basecamp rejected HTTP ${response.status}`);
      try { return newQueryBranch(expected ? 'found' : 'listed', decode(response.body, expected)); }
      catch { return branch('invalidResponse', 'PROTOCOL', 'Basecamp returned invalid resource JSON'); }
    },
  };
}

/** Bind the listProjects account resource Query. */
export function listProjects(client: BasecampClient): Query<models.ListProjectsInput, models.ProjectsPage> {
  return resourceQuery<models.ListProjectsInput, models.ProjectsPage>(client, definitions.ListProjectsDefinition,
    input => [`/${resourceID(input.accountId)}/projects.json`, ''], 'accountId is invalid', () => ({ projects: [] }),
    (body) => ({ projects: resourceRecords(body, 'project', true).map(row => resources.project(row, '')) }));
}

/** Bind the getProject account resource Query. */
export function getProject(client: BasecampClient): Query<models.GetProjectInput, models.Project> {
  return resourceQuery<models.GetProjectInput, models.Project>(client, definitions.GetProjectDefinition,
    input => [`/${resourceID(input.accountId)}/projects/${resourceID(input.projectId)}.json`, input.projectId], 'accountId or projectId is invalid', () => ({ id: '', name: '' }),
    (body, expected) => resources.project(resourceRecords(body, 'projectDetails', false)[0]!, expected));
}

/** Bind the listTodos account resource Query. */
export function listTodos(client: BasecampClient): Query<models.ListTodosInput, models.TodosPage> {
  return resourceQuery<models.ListTodosInput, models.TodosPage>(client, definitions.ListTodosDefinition,
    input => [`/${resourceID(input.accountId)}/todolists/${resourceID(input.todoListId)}/todos.json`, ''], 'accountId or todoListId is invalid', () => ({ todos: [] }),
    (body) => ({ todos: resourceRecords(body, 'todo', true).map(row => resources.todo(row, '')) }));
}

/** Bind the getTodo account resource Query. */
export function getTodo(client: BasecampClient): Query<models.GetTodoInput, models.Todo> {
  return resourceQuery<models.GetTodoInput, models.Todo>(client, definitions.GetTodoDefinition,
    input => [`/${resourceID(input.accountId)}/todos/${resourceID(input.todoId)}.json`, input.todoId], 'accountId or todoId is invalid', () => ({ id: '', content: '', completed: false }),
    (body, expected) => resources.todo(resourceRecords(body, 'todoDetails', false)[0]!, expected));
}

/** Bind the listPeople account resource Query. */
export function listPeople(client: BasecampClient): Query<models.ListPeopleInput, models.PeoplePage> {
  return resourceQuery<models.ListPeopleInput, models.PeoplePage>(client, definitions.ListPeopleDefinition,
    input => [`/${resourceID(input.accountId)}/people.json`, ''], 'account ID is invalid', () => ({ people: [] }),
    (body) => ({ people: resourceRecords(body, 'person', true).map(row => resources.person(row, '')) }));
}

/** Bind the listProjectPeople account resource Query. */
export function listProjectPeople(client: BasecampClient): Query<models.ListProjectPeopleInput, models.PeoplePage> {
  return resourceQuery<models.ListProjectPeopleInput, models.PeoplePage>(client, definitions.ListProjectPeopleDefinition,
    input => [`/${resourceID(input.accountId)}/projects/${resourceID(input.projectId)}/people.json`, ''], 'project IDs are invalid', () => ({ people: [] }),
    (body) => ({ people: resourceRecords(body, 'person', true).map(row => resources.person(row, '')) }));
}

/** Bind the getPerson account resource Query. */
export function getPerson(client: BasecampClient): Query<models.GetPersonInput, models.Person> {
  return resourceQuery<models.GetPersonInput, models.Person>(client, definitions.GetPersonDefinition,
    input => [`/${resourceID(input.accountId)}/people/${resourceID(input.personId)}.json`, input.personId], 'person IDs are invalid', () => ({ id: '', name: '' }),
    (body, expected) => resources.person(resourceRecords(body, 'person', false)[0]!, expected));
}

/** Bind the listTodoLists account resource Query. */
export function listTodoLists(client: BasecampClient): Query<models.ListTodoListsInput, models.TodoListsPage> {
  return resourceQuery<models.ListTodoListsInput, models.TodoListsPage>(client, definitions.ListTodoListsDefinition,
    input => [`/${resourceID(input.accountId)}/todosets/${resourceID(input.todoSetId)}/todolists.json`, ''], 'to-do set IDs are invalid', () => ({ todoLists: [] }),
    (body) => ({ todoLists: resourceRecords(body, 'todoList', true).map(row => resources.todoList(row, '')) }));
}

/** Bind the getTodoList account resource Query. */
export function getTodoList(client: BasecampClient): Query<models.GetTodoListInput, models.TodoList> {
  return resourceQuery<models.GetTodoListInput, models.TodoList>(client, definitions.GetTodoListDefinition,
    input => [`/${resourceID(input.accountId)}/todolists/${resourceID(input.todoListId)}.json`, input.todoListId], 'to-do list IDs are invalid', () => ({ id: '', name: '' }),
    (body, expected) => resources.todoList(resourceRecords(body, 'todoList', false)[0]!, expected));
}

/** Bind the listMessages account resource Query. */
export function listMessages(client: BasecampClient): Query<models.ListMessagesInput, models.MessagesPage> {
  return resourceQuery<models.ListMessagesInput, models.MessagesPage>(client, definitions.ListMessagesDefinition,
    input => [`/${resourceID(input.accountId)}/message_boards/${resourceID(input.messageBoardId)}/messages.json`, ''], 'message board IDs are invalid', () => ({ messages: [] }),
    (body) => ({ messages: resourceRecords(body, 'message', true).map(row => resources.message(row, '')) }));
}

/** Bind the getMessage account resource Query. */
export function getMessage(client: BasecampClient): Query<models.GetMessageInput, models.Message> {
  return resourceQuery<models.GetMessageInput, models.Message>(client, definitions.GetMessageDefinition,
    input => [`/${resourceID(input.accountId)}/messages/${resourceID(input.messageId)}.json`, input.messageId], 'message IDs are invalid', () => ({ id: '', subject: '', status: '' }),
    (body, expected) => resources.message(resourceRecords(body, 'message', false)[0]!, expected));
}

/** Bind the listScheduleEntries account resource Query. */
export function listScheduleEntries(client: BasecampClient): Query<models.ListScheduleEntriesInput, models.ScheduleEntriesPage> {
  return resourceQuery<models.ListScheduleEntriesInput, models.ScheduleEntriesPage>(client, definitions.ListScheduleEntriesDefinition,
    input => [`/${resourceID(input.accountId)}/schedules/${resourceID(input.scheduleId)}/entries.json`, ''], 'calendar IDs are invalid', () => ({ entries: [] }),
    (body) => ({ entries: resourceRecords(body, 'scheduleEntry', true).map(row => resources.scheduleEntry(row, '')) }));
}

/** Bind the getScheduleEntry account resource Query. */
export function getScheduleEntry(client: BasecampClient): Query<models.GetScheduleEntryInput, models.ScheduleEntry> {
  return resourceQuery<models.GetScheduleEntryInput, models.ScheduleEntry>(client, definitions.GetScheduleEntryDefinition,
    input => [`/${resourceID(input.accountId)}/schedule_entries/${resourceID(input.entryId)}.json`, input.entryId], 'entry IDs are invalid', () => ({ id: '', summary: '', startsAt: '', endsAt: '' }),
    (body, expected) => resources.scheduleEntry(resourceRecords(body, 'scheduleEntry', false)[0]!, expected));
}
