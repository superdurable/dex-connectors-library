// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { Mutation } from '@superdurable/connectors-sdk';
import type { BasecampClient } from './client.js';
import * as definitions from './generated/definitions.js';
import * as models from './generated/models.js';
import { resourceAction } from './resource-actions.js';
import { resourceRecords } from './resource-json.js';
import { resourceID } from './resources.js';
import * as resources from './resources.js';

/** Check the title and rich-text bounds in UTF-8 bytes. */
export function validateText(title: string, detail: string, detailLimit: number): void {
  if (
    !/[^\p{White_Space}]/u.test(title) ||
    Buffer.byteLength(title) > 512 ||
    Buffer.byteLength(detail) > detailLimit
  )
    throw new TypeError('invalid Basecamp replacement text');
}

/** Bind updateProject to the configured Basecamp account API. */
export function updateProject(client: BasecampClient): Mutation<models.UpdateProjectInput, models.Project> {
  return resourceAction<models.UpdateProjectInput, models.Project>(
    client,
    definitions.UpdateProjectDefinition,
    'PUT',
    (value) => {
      validateText(value.name, value.description ?? '', 10000);
      return {
        path: `/${resourceID(value.accountId)}/projects/${resourceID(value.projectId)}.json`,
        body: { name: value.name, description: value.description ?? '' },
        output: { id: '', name: '' },
      };
    },
    () => ({ id: '', name: '' }),
    'updated',
    200,
    (value, body) => {
      const result = resources.project(resourceRecords(body, 'projectDetails', false)[0]!, value.projectId);
      if (result.name !== value.name) throw new TypeError('Basecamp did not confirm the replacement');
      return result;
    },
  );
}

/** Bind updateTodoList to the configured Basecamp account API. */
export function updateTodoList(
  client: BasecampClient,
): Mutation<models.UpdateTodoListInput, models.TodoList> {
  return resourceAction<models.UpdateTodoListInput, models.TodoList>(
    client,
    definitions.UpdateTodoListDefinition,
    'PUT',
    (value) => {
      validateText(value.name, value.description ?? '', 10000);
      return {
        path: `/${resourceID(value.accountId)}/todolists/${resourceID(value.todoListId)}.json`,
        body: { name: value.name, ...(value.description && { description: value.description }) },
        output: { id: '', name: '' },
      };
    },
    () => ({ id: '', name: '' }),
    'updated',
    200,
    (value, body) => {
      const result = resources.todoList(resourceRecords(body, 'todoList', false)[0]!, value.todoListId);
      if (result.name !== value.name) throw new TypeError('Basecamp did not confirm the replacement');
      return result;
    },
  );
}

/** Bind updateMessage to the configured Basecamp account API. */
export function updateMessage(client: BasecampClient): Mutation<models.UpdateMessageInput, models.Message> {
  return resourceAction<models.UpdateMessageInput, models.Message>(
    client,
    definitions.UpdateMessageDefinition,
    'PUT',
    (value) => {
      validateText(value.subject, value.content ?? '', 100000);
      return {
        path: `/${resourceID(value.accountId)}/messages/${resourceID(value.messageId)}.json`,
        body: { subject: value.subject, content: value.content ?? '' },
        output: { id: '', subject: '', status: '' },
      };
    },
    () => ({ id: '', subject: '', status: '' }),
    'updated',
    200,
    (value, body) => {
      const result = resources.message(resourceRecords(body, 'message', false)[0]!, value.messageId);
      if (result.subject !== value.subject) throw new TypeError('Basecamp did not confirm the replacement');
      return result;
    },
  );
}

/** Bind publishMessage to the configured Basecamp account API. */
export function publishMessage(client: BasecampClient): Mutation<models.GetMessageInput, models.Message> {
  return resourceAction<models.GetMessageInput, models.Message>(
    client,
    definitions.PublishMessageDefinition,
    'PUT',
    (value) => {
      return {
        path: `/${resourceID(value.accountId)}/messages/${resourceID(value.messageId)}.json`,
        body: { status: 'active' },
        output: { id: '', subject: '', status: '' },
      };
    },
    () => ({ id: '', subject: '', status: '' }),
    'published',
    200,
    (value, body) => {
      const result = resources.message(resourceRecords(body, 'message', false)[0]!, value.messageId);
      if (result.status !== 'active') throw new TypeError('Basecamp did not confirm the replacement');
      return result;
    },
  );
}

/** Bind grantProjectAccess to the configured Basecamp account API. */
export function grantProjectAccess(
  client: BasecampClient,
): Mutation<models.ProjectPersonAccessInput, models.ProjectPersonAccessResult> {
  return resourceAction<models.ProjectPersonAccessInput, models.ProjectPersonAccessResult>(
    client,
    definitions.GrantProjectAccessDefinition,
    'PUT',
    (value) => {
      return {
        path: `/${resourceID(value.accountId)}/projects/${resourceID(value.projectId)}/people/users.json`,
        body: {
          grant: [numericResourceID(value.personId)],
        },
        output: { projectId: value.projectId, personId: value.personId, access: 'granted' },
      };
    },
    () => ({ projectId: '', personId: '', access: '' }),
    'granted',
    200,
  );
}

/** Bind revokeProjectAccess to the configured Basecamp account API. */
export function revokeProjectAccess(
  client: BasecampClient,
): Mutation<models.ProjectPersonAccessInput, models.ProjectPersonAccessResult> {
  return resourceAction<models.ProjectPersonAccessInput, models.ProjectPersonAccessResult>(
    client,
    definitions.RevokeProjectAccessDefinition,
    'PUT',
    (value) => {
      return {
        path: `/${resourceID(value.accountId)}/projects/${resourceID(value.projectId)}/people/users.json`,
        body: {
          revoke: [numericResourceID(value.personId)],
        },
        output: { projectId: value.projectId, personId: value.personId, access: 'revoked' },
      };
    },
    () => ({ projectId: '', personId: '', access: '' }),
    'revoked',
    200,
  );
}

/** Encode the validated decimal resource ID without rounding. */
export function numericResourceID(identifier: string): models.SignedInteger {
  return models.decodeSignedInteger(models.parseExactIntegerJSON(resourceID(identifier)));
}

/** Replace the complete editable to-do state, including both person lists. */
export function updateTodo(client: BasecampClient): Mutation<models.UpdateTodoInput, models.Todo> {
  const empty = () => ({ id: '', content: '', completed: false });
  return resourceAction<models.UpdateTodoInput, models.Todo>(
    client,
    definitions.UpdateTodoDefinition,
    'PUT',
    (value) => {
      if (!Array.isArray(value.assigneeIds) || !Array.isArray(value.completionSubscriberIds))
        throw new TypeError('both person lists are required');
      return {
        path: `/${resourceID(value.accountId)}/todos/${resourceID(value.todoId)}.json`,
        body: todoFields(value),
        output: empty(),
      };
    },
    empty,
    'updated',
    200,
    (value, body) => {
      const result = resources.todo(resourceRecords(body, 'todoDetails', false)[0]!, value.todoId);
      if (result.content !== value.content) throw new TypeError('Basecamp did not confirm the to-do content');
      return result;
    },
  );
}

/** Replace a calendar entry, preserving participants unless a list was supplied. */
export function updateScheduleEntry(
  client: BasecampClient,
): Mutation<models.UpdateScheduleEntryInput, models.ScheduleEntry> {
  const empty = () => ({ id: '', summary: '', startsAt: '', endsAt: '' });
  return resourceAction<models.UpdateScheduleEntryInput, models.ScheduleEntry>(
    client,
    definitions.UpdateScheduleEntryDefinition,
    'PUT',
    (value) => {
      if (!['active', 'drafted'].includes(value.status)) throw new TypeError('invalid schedule status');
      return {
        path: `/${resourceID(value.accountId)}/schedule_entries/${resourceID(value.entryId)}.json`,
        body: scheduleFields(value, value.status),
        output: empty(),
      };
    },
    empty,
    'updated',
    200,
    (value, body) => {
      const result = resources.scheduleEntry(
        resourceRecords(body, 'scheduleEntry', false)[0]!,
        value.entryId,
      );
      if (result.summary !== value.summary)
        throw new TypeError('Basecamp did not confirm the schedule summary');
      return result;
    },
  );
}

/** Encode and validate the editable to-do fields shared by creates and replacements. */
export function todoFields(value: models.CreateTodoInput | models.UpdateTodoInput): object {
  validateText(value.content, value.description ?? '', 10000);
  if (value.dueOn) resources.calendarInstant(value.dueOn, true);
  if (value.startsOn) resources.calendarInstant(value.startsOn, true);
  return {
    content: value.content,
    ...(value.description && { description: value.description }),
    ...(value.dueOn && { due_on: value.dueOn }),
    ...(value.startsOn && { starts_on: value.startsOn }),
    assignee_ids: (value.assigneeIds ?? []).map(numericResourceID),
    completion_subscriber_ids: (value.completionSubscriberIds ?? []).map(numericResourceID),
  };
}

/** Encode the time interval and optional participant replacement for a calendar entry. */
export function scheduleFields(
  value: models.CreateScheduleEntryInput | models.UpdateScheduleEntryInput,
  status: string,
): object {
  validateText(value.summary, value.description ?? '', 100000);
  const allDay = value.allDay ?? false;
  if (resources.calendarInstant(value.startsAt, allDay) > resources.calendarInstant(value.endsAt, allDay))
    throw new TypeError('invalid schedule interval');
  return {
    summary: value.summary,
    starts_at: value.startsAt,
    ends_at: value.endsAt,
    all_day: allDay,
    status,
    ...(value.description && { description: value.description }),
    ...(value.participantIds != null && { participant_ids: value.participantIds.map(numericResourceID) }),
  };
}
