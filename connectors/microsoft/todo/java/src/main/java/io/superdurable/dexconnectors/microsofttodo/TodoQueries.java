// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.microsofttodo.TodoClient.ReadFailure;
import io.superdurable.dexconnectors.sdk.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class TodoQueries {
  private static final String LISTS = "/me/todo/lists/";
  private static final String PATH_CHARACTERS = "-._~$&+:=@";
  private static final char[] HEX = "0123456789ABCDEF".toCharArray();

  private TodoQueries() {}

  static Query<ListTaskListsInput, TaskListsPage> listTaskLists(TodoClient client) {
    return new TodoQuery<>("listTaskLists", "listed", new TaskListsPage(null),
        input -> "/me/todo/lists",
        (call, path) -> new TaskListsPage(decode(client.readCollection(call, path), TodoQueries::list)));
  }

  static Query<ListTasksInput, TasksPage> listTasks(TodoClient client) {
    return new TodoQuery<>("listTasks", "listed", new TasksPage(null),
        input -> listPath(input.listId) + "/tasks",
        (call, path) -> new TasksPage(decode(client.readCollection(call, path), TodoQueries::task)));
  }

  static Query<GetTaskListInput, TaskList> getTaskList(TodoClient client) {
    return new TodoQuery<>("getTaskList", "retrieved", new TaskList("", ""),
        input -> listPath(input.listId),
        (call, path) -> TodoQueries.list(client.readOne(call, path)));
  }

  static Query<GetTaskInput, Task> getTask(TodoClient client) {
    return new TodoQuery<>("getTask", "retrieved", new Task("", "", ""),
        input -> taskPath(input.listId, input.taskId),
        (call, path) -> TodoQueries.task(client.readOne(call, path)));
  }

  static Query<ListLinkedResourcesInput, LinkedResourcesPage> listLinkedResources(TodoClient client) {
    return new TodoQuery<>("listLinkedResources", "listed", new LinkedResourcesPage(null),
        input -> taskPath(input.listId, input.taskId) + "/linkedResources",
        (call, path) -> new LinkedResourcesPage(decode(client.readCollection(call, path), TodoQueries::resource)));
  }

  static Query<GetLinkedResourceInput, LinkedResource> getLinkedResource(TodoClient client) {
    return new TodoQuery<>("getLinkedResource", "retrieved", new LinkedResource("", "", "", "", ""),
        input -> taskPath(input.listId, input.taskId) + "/linkedResources/" + segment(input.resourceId),
        (call, path) -> TodoQueries.resource(client.readOne(call, path)));
  }

  private static String segment(String value) throws ReadFailure {
    if (value.codePoints().allMatch(ch -> Character.isWhitespace(ch) || Character.isSpaceChar(ch) || ch == 0x85)
        || ".".equals(value) || "..".equals(value) || value.indexOf('\r') >= 0 || value.indexOf('\n') >= 0)
      throw ReadFailure.invalidInput();
    StringBuilder escaped = new StringBuilder();
    for (byte encoded : value.getBytes(StandardCharsets.UTF_8)) {
      int ch = encoded & 255;
      if (ch >= '0' && ch <= '9' || ch >= 'A' && ch <= 'Z' || ch >= 'a' && ch <= 'z'
          || PATH_CHARACTERS.indexOf(ch) >= 0) {
        escaped.append((char) ch);
      } else {
        escaped.append('%').append(HEX[ch >>> 4]).append(HEX[ch & 15]);
      }
    }
    return escaped.toString();
  }

  private static String listPath(String list) throws ReadFailure {
    return LISTS + segment(list);
  }

  private static String taskPath(String list, String task) throws ReadFailure {
    return listPath(list) + "/tasks/" + segment(task);
  }

  private static TaskList list(JsonNode value) throws ReadFailure {
    return new TaskList(text(value, "id", true), text(value, "displayName", true));
  }

  private static Task task(JsonNode value) throws ReadFailure {
    return new Task(text(value, "id", true), text(value, "title", true), text(value, "status", false));
  }

  private static LinkedResource resource(JsonNode value) throws ReadFailure {
    return new LinkedResource(text(value, "id", true), text(value, "displayName", true),
        text(value, "applicationName", false), text(value, "externalId", false), text(value, "webUrl", false));
  }

  private static String text(JsonNode value, String field, boolean required) throws ReadFailure {
    JsonNode entry = value.path(field);
    if (!required && (entry.isMissingNode() || entry.isNull())) return "";
    if (!entry.isTextual() || required && entry.textValue().isEmpty()) throw ReadFailure.malformed();
    return entry.textValue();
  }

  private static <T> List<T> decode(List<JsonNode> records, Decoder<T> decoder) throws ReadFailure {
    List<T> output = new ArrayList<>(records.size());
    for (JsonNode record : records) output.add(decoder.decode(record));
    return output;
  }

  private interface Decoder<T> { T decode(JsonNode value) throws ReadFailure; }
  private interface Path<I> { String select(I input) throws ReadFailure; }
  private interface Reader<O> { O read(Call call, String path) throws ReadFailure, InterruptedException; }

  private static final class TodoQuery<I, O> implements Query<I, O> {
    private final QueryDefinition definition;
    private final String operation;
    private final String success;
    private final O empty;
    private final Path<I> path;
    private final Reader<O> reader;

    TodoQuery(String operation, String success, O empty, Path<I> path, Reader<O> reader) {
      this.operation = operation;
      this.definition = TodoClient.definition(operation);
      this.success = success;
      this.empty = empty;
      this.path = path;
      this.reader = reader;
    }

    @Override public QueryDefinition definition() { return definition; }

    @Override public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
      try {
        if (input == null) throw ReadFailure.invalidInput();
        return QueryAttempt.branch(success, reader.read(call, path.select(input)), Receipt.empty(), null);
      } catch (ReadFailure failure) {
        Failure reason = new Failure(failure.kind, TodoClient.CONNECTOR, operation, "Microsoft To Do request did not complete");
        if (failure.branch.isEmpty()) return QueryAttempt.retry(reason, failure.delay);
        String branch = "notFound".equals(failure.branch) && "listTaskLists".equals(operation)
            ? "providerRejected" : failure.branch;
        return QueryAttempt.branch(branch, empty, Receipt.empty(), reason);
      }
    }
  }
}
