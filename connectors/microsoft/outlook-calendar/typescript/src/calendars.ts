// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain,
  newQueryBranch, newQueryRetry, zeroReceipt, type Call, type Mutation,
  type MutationAttempt, type Query, type QueryAttempt,
} from "@superdurable/connectors-sdk";
import { readErrorTokens } from "@superdurable/connectors-sdk/providerhttp";
import { newFence, type Fence } from "@superdurable/connectors-sdk/singledispatch";
import {
  CreateCalendarDefinition, DeleteCalendarDefinition, DeleteEventDefinition,
  GetCalendarDefinition, ListCalendarsDefinition, UpdateCalendarDefinition,
} from "./generated/definitions.js";
import type {
  Calendar, CreateCalendarInput, DeleteCalendarInput, DeleteCalendarOutput,
  DeleteEventInput, DeleteEventOutput, GetCalendarInput, ListCalendarsInput,
  ListCalendarsOutput, UpdateCalendarInput,
} from "./generated/models.js";
import {
  RequestFailure, calendarPath, classification, decodeJSON, failure, object,
  pathEscape, receipt, validateNextLink, type GraphHTTP, type GraphResponse,
} from "./http.js";

const calendarSelect = { $select: "id,name,canEdit" };
const definiteRefusals = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const emptyCalendar = (): Calendar => ({ id: "", name: "", canEdit: false });

/** Read a bounded calendar page and return its validated continuation link. */
export class ListCalendarsOperation implements Query<ListCalendarsInput, ListCalendarsOutput> {
  /** Bind the Graph client. */ constructor(private readonly http: GraphHTTP) {}
  /** Return the generated list contract. */ definition() { return ListCalendarsDefinition; }

  /** Read one page and validate calendar metadata and the next link. */
  async invoke(call: Call, input: ListCalendarsInput): Promise<QueryAttempt<ListCalendarsOutput>> {
    const operation = "listCalendars";
    const empty: ListCalendarsOutput = { calendars: [] };
    const size = input.pageSize || 50;
    try {
      if (!Number.isSafeInteger(size) || size < 1 || size > 100) throw new TypeError("invalid page size");
      if (input.pageToken) validateNextLink(input.pageToken, "/calendars");
    } catch {
      return newQueryBranch("defect", empty, {}, failure(operation, "VALIDATION", "pageSize or pageToken is invalid"));
    }
    const result = await readCalendars(this.http, call, operation, empty, "/calendars",
      { ...calendarSelect, $top: String(size) }, input.pageToken ?? "");
    if (!("status" in result)) return result;
    const observed = receipt(call, result, "", this.http.now);
    if (!successStatus(result.status)) return readRejection(operation, result, empty, observed);
    try {
      const page = object(decodeJSON(result.body));
      const values = field(page, "value");
      const next = field(page, "@odata.nextlink");
      if (!Array.isArray(values) || values.length > size || next != null && typeof next !== "string")
        throw new TypeError("invalid calendar page");
      if (next) validateNextLink(next, "/calendars");
      return newQueryBranch("listed", { calendars: values.map(decodeCalendar), ...(next ? { nextPageToken: next } : {}) }, observed);
    } catch {
      return newQueryBranch("invalidResponse", empty, observed, failure(operation, "PROTOCOL", "provider returned invalid calendar page"));
    }
  }
}

/** Read calendar identity and editability by Graph ID. */
export class GetCalendarOperation implements Query<GetCalendarInput, Calendar> {
  /** Bind the Graph client. */ constructor(private readonly http: GraphHTTP) {}
  /** Return the generated read contract. */ definition() { return GetCalendarDefinition; }

  /** Verify the response identifies the requested calendar. */
  async invoke(call: Call, input: GetCalendarInput): Promise<QueryAttempt<Calendar>> {
    const operation = "getCalendar";
    const empty = emptyCalendar();
    if (!validId(input.calendarId))
      return newQueryBranch("defect", empty, {}, failure(operation, "VALIDATION", "calendarId is invalid"));
    const result = await readCalendars(this.http, call, operation, empty, calendarPath("", input.calendarId), calendarSelect);
    if (!("status" in result)) return result;
    const observed = receipt(call, result, input.calendarId, this.http.now);
    if (result.status === 404 || result.status === 410)
      return newQueryBranch("notFound", empty, observed, failure(operation, "NOT_FOUND", "calendar was not found"));
    if (!successStatus(result.status)) return readRejection(operation, result, empty, observed);
    try {
      const item = decodeCalendar(decodeJSON(result.body));
      if (item.id !== input.calendarId) throw new TypeError("invalid calendar identity");
      return newQueryBranch("found", item, observed);
    } catch {
      return newQueryBranch("invalidResponse", empty, observed, failure(operation, "PROTOCOL", "provider returned invalid calendar metadata"));
    }
  }
}

/** Create a calendar with a durable bound on possible sends. */
export class CreateCalendarOperation implements Mutation<CreateCalendarInput, Calendar> {
  /** Bind the Graph client. */ constructor(private readonly http: GraphHTTP) {}
  /** Return the generated create contract. */ definition() { return CreateCalendarDefinition; }
  /** Use the stable Dex call ID for the receipt. */ idempotencyKey(callId: string): string { return callId; }

  /** Confirm a create response or stop at the possible-send cap. */
  async invoke(call: Call, input: CreateCalendarInput): Promise<MutationAttempt<Calendar>> {
    const operation = "createCalendar";
    const empty = emptyCalendar();
    if (!validName(input.name))
      return newMutationBranch("defect", empty, {}, failure(operation, "VALIDATION", "name must be 1 to 255 UTF-8 bytes"));
    const definition = this.definition();
    let fence: Fence;
    try {
      fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 30_000,
        { maxSends: call.maxSendsOverride ?? definitionMaxSends(definition) });
    } catch {
      return newMutationBranch("defect", empty, {}, failure(operation, "LOCAL_DEFECT", "calendar dispatch checkpoint is invalid"));
    }
    const decision = fence.decide();
    if (decision.kind === "failClosed")
      return newMutationRetry(failure(operation, "LOCAL_DEFECT", "calendar dispatch checkpoint could not be read"));
    const prior = decision.priorSendUpperBound ?? 0;
    let connection: Awaited<ReturnType<GraphHTTP["resolve"]>>;
    try { connection = await this.http.resolve(call); }
    catch (error) {
      if (!(error instanceof RequestFailure)) throw error;
      const problem = failure(operation, error.kind, error.message);
      return error.kind === "AVAILABILITY" || prior
        ? newMutationRetry(problem) : newMutationBranch("defect", empty, zeroReceipt(), problem);
    }
    const { credentials, root } = connection;
    const path = root + "/calendars";
    if (decision.kind === "readBackRequired") {
      try {
        await this.http.send(call, credentials, "GET", path, {
          $select: "id,name", $filter: "name eq '" + input.name.replaceAll("'", "''") + "'",
        });
      } catch (error) {
        // A calendar name alone cannot establish which request created it.
        if (!(error instanceof RequestFailure)) throw error;
      }
      return newMutationUncertain(empty, failure(operation, "TRANSPORT", "calendar create send cap was reached without confirmation"));
    }
    let result: GraphResponse;
    try {
      result = await fence.dispatch(signal =>
        this.http.send(call, credentials, "POST", path, undefined, { name: input.name }, "", "", signal));
    } catch {
      return newMutationRetry(failure(operation, "TRANSPORT", "calendar creation outcome is unknown"));
    }
    if (result.status !== 201) return classifyCreate(this.http, call, fence, result, prior);
    try {
      const item = decodeCalendar(decodeJSON(result.body));
      if (item.name !== input.name) throw new TypeError("calendar name does not match");
      return newMutationBranch("created", item, receipt(call, result, item.id, this.http.now));
    } catch {
      return newMutationRetry(failure(operation, "PROTOCOL", "provider returned invalid calendar metadata"));
    }
  }
}

/** Apply an absolute calendar name by ID. */
export class UpdateCalendarOperation implements Mutation<UpdateCalendarInput, Calendar> {
  /** Bind the Graph client. */ constructor(private readonly http: GraphHTTP) {}
  /** Return the generated update contract. */ definition() { return UpdateCalendarDefinition; }
  /** Use the stable Dex call ID for the receipt. */ idempotencyKey(callId: string): string { return callId; }

  /** Verify Graph returned the requested ID and name. */
  async invoke(call: Call, input: UpdateCalendarInput): Promise<MutationAttempt<Calendar>> {
    const operation = "updateCalendar";
    const empty = emptyCalendar();
    if (!validId(input.calendarId) || !validName(input.name))
      return newMutationBranch("defect", empty, {}, failure(operation, "VALIDATION", "calendarId or name is invalid"));
    const result = await writeRequest(this.http, call, operation, "PATCH", calendarPath("", input.calendarId), empty, { name: input.name });
    if (!("status" in result)) return result;
    const observed = receipt(call, result, input.calendarId, this.http.now);
    if (result.status === 404 && hasErrorCode(result))
      return newMutationBranch("notFound", empty, observed, failure(operation, "NOT_FOUND", "calendar was not found"));
    if (!successStatus(result.status)) return writeRejection(operation, result, empty, observed);
    try {
      const item = decodeCalendar(decodeJSON(result.body));
      if (item.id !== input.calendarId || item.name !== input.name) throw new TypeError("calendar identity or name does not match");
      return newMutationBranch("updated", item, observed);
    } catch {
      return newMutationRetry(failure(operation, "PROTOCOL", "provider returned invalid calendar metadata"));
    }
  }
}

/** Delete a non-default calendar or confirm it is already absent. */
export class DeleteCalendarOperation implements Mutation<DeleteCalendarInput, DeleteCalendarOutput> {
  /** Bind the Graph client. */ constructor(private readonly http: GraphHTTP) {}
  /** Return the generated delete contract. */ definition() { return DeleteCalendarDefinition; }
  /** Use the stable Dex call ID for the receipt. */ idempotencyKey(callId: string): string { return callId; }
  /** Request deletion by calendar ID. */
  async invoke(call: Call, input: DeleteCalendarInput): Promise<MutationAttempt<DeleteCalendarOutput>> {
    return deleteResource(this.http, call, "deleteCalendar", "calendars", input.calendarId, calendarId => ({ calendarId }));
  }
}

/** Delete an event or occurrence. Graph may notify attendees. */
export class DeleteEventOperation implements Mutation<DeleteEventInput, DeleteEventOutput> {
  /** Bind the Graph client. */ constructor(private readonly http: GraphHTTP) {}
  /** Return the generated delete contract. */ definition() { return DeleteEventDefinition; }
  /** Use the stable Dex call ID for the receipt. */ idempotencyKey(callId: string): string { return callId; }
  /** Request deletion by event ID. */
  async invoke(call: Call, input: DeleteEventInput): Promise<MutationAttempt<DeleteEventOutput>> {
    return deleteResource(this.http, call, "deleteEvent", "events", input.eventId, eventId => ({ eventId }));
  }
}

async function readCalendars<Output>(
  http: GraphHTTP, call: Call, operation: string, empty: Output, path: string,
  query: Record<string, string>, next = "",
): Promise<GraphResponse | QueryAttempt<Output>> {
  let connection: Awaited<ReturnType<GraphHTTP["resolve"]>>;
  try { connection = await http.resolve(call); }
  catch (error) {
    if (!(error instanceof RequestFailure)) throw error;
    return newQueryBranch("defect", empty, {}, failure(operation, error.kind, error.message));
  }
  try {
    return await http.send(call, connection.credentials, "GET", connection.root + path, next ? undefined : query, undefined, "", next);
  } catch (error) {
    if (!(error instanceof RequestFailure)) throw error;
    const problem = failure(operation, error.kind, error.message);
    if (error.kind === "RESPONSE_TOO_LARGE") return newQueryBranch("invalidResponse", empty, receipt(call, error.response, "", http.now), problem);
    if (error.kind === "LOCAL_DEFECT") return newQueryBranch("defect", empty, {}, problem);
    return newQueryRetry(failure(operation, "TRANSPORT", "provider request failed"));
  }
}

async function writeRequest<Output>(
  http: GraphHTTP, call: Call, operation: string, method: string, path: string, empty: Output, payload?: object,
): Promise<GraphResponse | MutationAttempt<Output>> {
  let connection: Awaited<ReturnType<GraphHTTP["resolve"]>>;
  try { connection = await http.resolve(call); }
  catch (error) {
    if (!(error instanceof RequestFailure)) throw error;
    const problem = failure(operation, error.kind, error.message);
    return error.kind === "AVAILABILITY" ? newMutationRetry(problem) : newMutationBranch("defect", empty, {}, problem);
  }
  try {
    return await http.send(call, connection.credentials, method, connection.root + path, undefined, payload);
  } catch (error) {
    if (!(error instanceof RequestFailure)) throw error;
    return error.kind === "LOCAL_DEFECT"
      ? newMutationBranch("defect", empty, {}, failure(operation, error.kind, error.message))
      : newMutationRetry(failure(operation, "TRANSPORT", "provider write outcome is unknown"));
  }
}

async function deleteResource<Output>(
  http: GraphHTTP, call: Call, operation: string, resource: string, id: string, output: (id: string) => Output,
): Promise<MutationAttempt<Output>> {
  const empty = output("");
  if (!validId(id))
    return newMutationBranch("defect", empty, {}, failure(operation, "VALIDATION", "resource ID is invalid"));
  const result = await writeRequest(http, call, operation, "DELETE", "/" + resource + "/" + pathEscape(id), empty);
  if (!("status" in result)) return result;
  const observed = receipt(call, result, id, http.now);
  return result.status === 204 || result.status === 404
    ? newMutationBranch("deleted", output(id), observed)
    : writeRejection(operation, result, empty, observed);
}

function readRejection<Output>(
  operation: string, response: GraphResponse, empty: Output, observed: ReturnType<typeof receipt>,
): QueryAttempt<Output> {
  const result = classification(response);
  const problem = failure(operation, result.kind, result.message);
  return result.retry ? newQueryRetry(problem, result.delay) : newQueryBranch("providerRejected", empty, observed, problem);
}

function writeRejection<Output>(
  operation: string, response: GraphResponse, empty: Output, observed: ReturnType<typeof receipt>,
): MutationAttempt<Output> {
  const result = classification(response);
  const problem = failure(operation, result.kind, result.message);
  return result.retry || !definiteRefusal(response)
    ? newMutationRetry(problem, result.delay) : newMutationBranch("providerRejected", empty, observed, problem);
}

async function classifyCreate(
  http: GraphHTTP, call: Call, fence: Fence, response: GraphResponse, prior: number,
): Promise<MutationAttempt<Calendar>> {
  const operation = "createCalendar";
  const result = classification(response);
  const deferred = response.status === 429 || response.status === 503;
  const refusal = !result.retry && !prior && definiteRefusal(response);
  if (deferred || refusal) {
    try { await fence.recordCanResend(); }
    catch { return newMutationRetry(failure(operation, "AVAILABILITY", "calendar refusal checkpoint could not be recorded")); }
  }
  const problem = failure(operation, result.kind, result.message);
  return refusal ? newMutationBranch("providerRejected", emptyCalendar(), receipt(call, response, "", http.now), problem)
    : newMutationRetry(problem, result.delay);
}

function definiteRefusal(response: GraphResponse): boolean {
  return definiteRefusals.has(response.status) && hasErrorCode(response);
}

function hasErrorCode(response: GraphResponse): boolean {
  return readErrorTokens(response.body, ["/error/code"]).some(code => /^[A-Za-z][A-Za-z0-9]{0,63}$/u.exec(code)?.[0] === code);
}

function decodeCalendar(value: unknown): Calendar {
  const document = object(value);
  const id = field(document, "id");
  const name = field(document, "name");
  const canEdit = field(document, "canedit") ?? false;
  if (typeof id !== "string" || !id || typeof name !== "string" || !name.trim() || typeof canEdit !== "boolean")
    throw new TypeError("incomplete calendar metadata");
  return { id, name, canEdit };
}

function field(document: Record<string, unknown>, name: string): unknown {
  return Object.entries(document).reverse().find(([key]) => key.toLowerCase() === name)?.[1];
}

function validId(value: string): boolean { return !!value && !/^\p{White_Space}|\p{White_Space}$/u.test(value); }

function validName(value: string): boolean {
  return validId(value) && !/[\ud800-\udfff]/u.test(value) && Buffer.byteLength(value) <= 255;
}

function successStatus(status: number): boolean { return status >= 200 && status < 300; }
