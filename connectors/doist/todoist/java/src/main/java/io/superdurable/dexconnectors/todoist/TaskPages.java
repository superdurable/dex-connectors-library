// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.FailureKind;
import java.util.*;
import java.util.regex.Pattern;

final class TaskPages {
  private static final Pattern ID = Pattern.compile("[A-Za-z0-9_-]{1,128}");
  private static final Pattern CURSOR = Pattern.compile("[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+");

  static boolean validId(String id) {
    return id != null && ID.matcher(id).matches();
  }

  static boolean validCursor(String cursor) {
    return cursor.isEmpty() || cursor.length() <= 4096 && CURSOR.matcher(cursor).matches();
  }

  static String taskPath(String id) {
    return validId(id) ? "/tasks/" + id : null;
  }

  static String pagePath(ListTasksInput input) {
    if (!input.projectId.isEmpty() && !validId(input.projectId)
        || !validCursor(input.cursor)
        || input.limit < 0
        || input.limit > 200) return null;
    List<String> filters = new ArrayList<>();
    if (!input.cursor.isEmpty()) filters.add("cursor=" + input.cursor);
    if (input.limit != 0) filters.add("limit=" + input.limit);
    if (!input.projectId.isEmpty()) filters.add("project_id=" + input.projectId);
    return filters.isEmpty() ? "/tasks" : "/tasks?" + String.join("&", filters);
  }

  static Task task(JsonNode wire, String expectedId) {
    Map<String, JsonNode> fields = fields(wire);
    String id = text(fields.get("id")), project = text(fields.get("project_id"));
    JsonNode checked = fields.get("checked");
    if (!validId(id)
        || !validId(project)
        || expectedId != null && !id.equals(expectedId)
        || checked == null
        || !checked.isBoolean()) throw invalid();
    return new Task(
        id,
        project,
        text(fields.get("content")),
        text(fields.get("description")),
        checked.booleanValue());
  }

  static TaskPage page(ListTasksInput input, JsonNode wire) {
    Map<String, JsonNode> fields = fields(wire);
    JsonNode rows = fields.get("results"), next = fields.get("next_cursor");
    if (rows == null
        || !rows.isArray()
        || rows.size() > (input.limit == 0 ? 50 : input.limit)
        || next == null) throw invalid();
    String cursor = next.isNull() ? "" : text(next);
    if (!validCursor(cursor) || !cursor.isEmpty() && cursor.equals(input.cursor)) throw invalid();
    List<Task> tasks = new ArrayList<>();
    Set<String> ids = new HashSet<>();
    for (JsonNode row : rows) {
      Task task = task(row, null);
      if (!ids.add(task.id)
          || !input.projectId.isEmpty() && !input.projectId.equals(task.projectId)) throw invalid();
      tasks.add(task);
    }
    return new TaskPage(tasks, cursor);
  }

  static boolean isRefusalStatus(int status) {
    switch (status) {
      case 400:
      case 401:
      case 403:
      case 404:
      case 411:
      case 413:
      case 414:
      case 415:
      case 422:
        return true;
      default:
        return false;
    }
  }

  static FailureKind httpFailure(int status) {
    switch (status) {
      case 400:
      case 422:
        return FailureKind.VALIDATION;
      case 401:
        return FailureKind.AUTHENTICATION;
      case 403:
        return FailureKind.AUTHORIZATION;
      case 404:
        return FailureKind.NOT_FOUND;
      case 409:
        return FailureKind.CONFLICT;
      default:
        return FailureKind.PROVIDER_REJECTION;
    }
  }

  private static Map<String, JsonNode> fields(JsonNode wire) {
    if (wire == null || !wire.isObject()) throw invalid();
    Map<String, JsonNode> fields = new HashMap<>();
    wire.fields()
        .forEachRemaining(
            field -> fields.put(field.getKey().toLowerCase(Locale.ROOT), field.getValue()));
    return fields;
  }

  private static String text(JsonNode value) {
    if (value == null || !value.isTextual()) throw invalid();
    return value.textValue();
  }

  private static IllegalArgumentException invalid() {
    return new IllegalArgumentException("Invalid Todoist task response");
  }

  private TaskPages() {}
}
