// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.core.*;
import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import io.superdurable.dexconnectors.basecamp.ResourceModels.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.regex.*;

final class ResourceJson {
    private static final JsonFactory JSON = new JsonFactory();
    private static final JsonNodeFactory NODES = JsonNodeFactory.instance;
    private static final Pattern BLANK = Pattern.compile("(?U)\\s*");
    private static final Pattern DATE_TIME =
            Pattern.compile(
                    "([0-9]{4}-[0-9]{2}-[0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,]([0-9]+))?(Z|([+-])([0-9]{2}):([0-9]{2}))");

    private ResourceJson() {}

    private enum Shape {
        PROJECT("id", "name"),
        PROJECT_DETAILS("id", "name", "dock"),
        TOOL("id", "name"),
        TODO("id", "content", "completed"),
        TODO_DETAILS(
                "id",
                "content",
                "completed",
                "description",
                "due_on",
                "starts_on",
                "assignees",
                "completion_subscribers"),
        IDENTITY("id"),
        ENROLLMENT("id", "name", "status", "email_address"),
        PERSON("id", "name", "email_address"),
        TODO_LIST("id", "title", "description"),
        MESSAGE("id", "title", "content", "status"),
        SCHEDULE_ENTRY("id", "summary", "description", "starts_at", "ends_at", "all_day", "status");
        final Set<String> fields;

        Shape(String... fields) {
            this.fields = new HashSet<>(Arrays.asList(fields));
        }
    }

    static List<Project> listProjects(byte[] body) throws IOException {
        return page(body, Shape.PROJECT, ResourceJson::project);
    }

    static Project project(byte[] body, String expected) throws IOException {
        return project(single(body, Shape.PROJECT_DETAILS), expected);
    }

    static List<Todo> listTodos(byte[] body) throws IOException {
        return page(body, Shape.TODO, ResourceJson::todo);
    }

    static Todo todo(byte[] body, String expected) throws IOException {
        return todo(single(body, Shape.TODO_DETAILS), expected);
    }

    static EnrollmentResult enrollment(byte[] body, String name) throws IOException {
        List<EnrollmentResult> rows =
                page(
                        body,
                        Shape.ENROLLMENT,
                        (row, unused) -> {
                            Person value = person(row, "");
                            String status = row.path("status").asText();
                            if (!value.name.equals(name)
                                    || !(status.equals("created") || status.equals("existing")))
                                throw invalid();
                            return new EnrollmentResult(value, status);
                        });
        if (rows.size() != 1) throw invalid();
        return rows.get(0);
    }

    static List<Person> listPeople(byte[] body) throws IOException {
        return page(body, Shape.PERSON, ResourceJson::person);
    }

    static Person person(byte[] body, String expected) throws IOException {
        return person(single(body, Shape.PERSON), expected);
    }

    static List<TodoList> listTodoLists(byte[] body) throws IOException {
        return page(body, Shape.TODO_LIST, ResourceJson::todoList);
    }

    static TodoList todoList(byte[] body, String expected) throws IOException {
        return todoList(single(body, Shape.TODO_LIST), expected);
    }

    static List<Message> listMessages(byte[] body) throws IOException {
        return page(body, Shape.MESSAGE, ResourceJson::message);
    }

    static Message message(byte[] body, String expected) throws IOException {
        return message(single(body, Shape.MESSAGE), expected);
    }

    static List<ScheduleEntry> listScheduleEntries(byte[] body) throws IOException {
        return page(body, Shape.SCHEDULE_ENTRY, ResourceJson::scheduleEntry);
    }

    static ScheduleEntry scheduleEntry(byte[] body, String expected) throws IOException {
        return scheduleEntry(single(body, Shape.SCHEDULE_ENTRY), expected);
    }

    private static Project project(JsonNode row, String expected) throws IOException {
        String name = required(row, "name", false);
        String todoSet = "", messageBoard = "", schedule = "";
        for (JsonNode tool : row.path("dock")) {
            long number = tool.path("id").asLong();
            if (number <= 0) continue;
            String value = Long.toString(number);
            switch (tool.path("name").asText()) {
                case "todoset":
                    todoSet = value;
                    break;
                case "message_board":
                    messageBoard = value;
                    break;
                case "schedule":
                    schedule = value;
                    break;
                default:
                    break;
            }
        }
        return new Project(id(row, expected), name, todoSet, messageBoard, schedule);
    }

    private static Todo todo(JsonNode row, String expected) throws IOException {
        return new Todo(
                id(row, expected),
                required(row, "content", true),
                row.path("completed").asBoolean(),
                row.path("description").asText(),
                row.path("due_on").asText(),
                row.path("starts_on").asText(),
                ids(row.path("assignees")),
                ids(row.path("completion_subscribers")));
    }

    private static Person person(JsonNode row, String expected) throws IOException {
        return new Person(
                id(row, expected), required(row, "name", true), row.path("email_address").asText());
    }

    private static TodoList todoList(JsonNode row, String expected) throws IOException {
        return new TodoList(
                id(row, expected), required(row, "title", true), row.path("description").asText());
    }

    private static Message message(JsonNode row, String expected) throws IOException {
        return new Message(
                id(row, expected),
                required(row, "title", true),
                row.path("content").asText(),
                required(row, "status", false));
    }

    private static ScheduleEntry scheduleEntry(JsonNode row, String expected) throws IOException {
        String summary = required(row, "summary", true),
                description = row.path("description").asText();
        String start = row.path("starts_at").asText(), end = row.path("ends_at").asText();
        boolean allDay = row.path("all_day").asBoolean();
        if (summary.getBytes(StandardCharsets.UTF_8).length > 512
                || description.getBytes(StandardCharsets.UTF_8).length > 100000
                || instant(end, allDay).isBefore(instant(start, allDay))) throw invalid();
        return new ScheduleEntry(
                id(row, expected),
                summary,
                description,
                start,
                end,
                allDay,
                row.path("status").asText());
    }

    static Instant instant(String value, boolean allDay) throws IOException {
        try {
            if (allDay) {
                if (!value.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) throw invalid();
                return LocalDate.parse(value).atStartOfDay().toInstant(ZoneOffset.UTC);
            }
            Matcher parts = DATE_TIME.matcher(value);
            if (!parts.matches()) throw invalid();
            LocalDate date = LocalDate.parse(parts.group(1));
            String digits = parts.group(5);
            int nanos =
                    digits == null ? 0 : Integer.parseInt((digits + "000000000").substring(0, 9));
            Instant local =
                    date.atTime(
                                    Integer.parseInt(parts.group(2)),
                                    Integer.parseInt(parts.group(3)),
                                    Integer.parseInt(parts.group(4)),
                                    nanos)
                            .toInstant(ZoneOffset.UTC);
            if ("Z".equals(parts.group(6))) return local;
            int hours = Integer.parseInt(parts.group(8)),
                    minutes = Integer.parseInt(parts.group(9));
            if (hours > 24 || minutes > 60) throw invalid();
            return local.minusSeconds(
                    ("+".equals(parts.group(7)) ? 1 : -1) * (hours * 3600L + minutes * 60L));
        } catch (DateTimeException invalidTime) {
            throw invalid();
        }
    }

    private static String id(JsonNode row, String expected) throws IOException {
        long number = row.path("id").asLong();
        String text = Long.toString(number);
        if (number <= 0 || (!expected.isEmpty() && !text.equals(expected))) throw invalid();
        return text;
    }

    private static List<String> ids(JsonNode rows) throws IOException {
        List<String> ids = new ArrayList<>();
        for (JsonNode row : rows) ids.add(id(row, ""));
        return ids;
    }

    private static String required(JsonNode row, String name, boolean trim) throws IOException {
        String text = row.path(name).asText();
        if (text.isEmpty() || (trim && BLANK.matcher(text).matches())) throw invalid();
        return text;
    }

    private interface Projection<T> {
        T decode(JsonNode row, String expected) throws IOException;
    }

    private static <T> List<T> page(byte[] body, Shape shape, Projection<T> projection)
            throws IOException {
        try (JsonParser parser = JSON.createParser(new String(body, StandardCharsets.UTF_8))) {
            if (parser.nextToken() != JsonToken.START_ARRAY) throw invalid();
            List<T> records = new ArrayList<>();
            while (parser.nextToken() != JsonToken.END_ARRAY) {
                records.add(projection.decode(readRecord(parser, shape, NODES.objectNode()), ""));
            }
            if (parser.nextToken() != null) throw invalid();
            return records;
        }
    }

    private static ObjectNode single(byte[] body, Shape shape) throws IOException {
        try (JsonParser parser = JSON.createParser(new String(body, StandardCharsets.UTF_8))) {
            parser.nextToken();
            ObjectNode value = readRecord(parser, shape, NODES.objectNode());
            if (parser.nextToken() != null) throw invalid();
            return value;
        }
    }

    private static ObjectNode readRecord(JsonParser parser, Shape shape, ObjectNode record)
            throws IOException {
        if (parser.currentToken() == JsonToken.VALUE_NULL) return record;
        if (parser.currentToken() != JsonToken.START_OBJECT) throw invalid();
        while (parser.nextToken() != JsonToken.END_OBJECT) {
            if (parser.currentToken() != JsonToken.FIELD_NAME) throw invalid();
            String field =
                    parser.currentName()
                            .replace('ſ', 's')
                            .replace('K', 'k')
                            .toLowerCase(Locale.ROOT);
            JsonToken token = parser.nextToken();
            if (!shape.fields.contains(field)) {
                parser.skipChildren();
                continue;
            }
            switch (field) {
                case "dock":
                case "assignees":
                case "completion_subscribers":
                    if (token == JsonToken.VALUE_NULL) {
                        record.remove(field);
                        break;
                    }
                    if (token != JsonToken.START_ARRAY) throw invalid();
                    // Go reuses existing slice elements when the provider repeats an array field.
                    ArrayNode items = NODES.arrayNode();
                    JsonNode prior = record.path(field);
                    while (parser.nextToken() != JsonToken.END_ARRAY) {
                        JsonNode previous = prior.path(items.size());
                        items.add(
                                readRecord(
                                        parser,
                                        field.equals("dock") ? Shape.TOOL : Shape.IDENTITY,
                                        previous.isObject()
                                                ? (ObjectNode) previous
                                                : NODES.objectNode()));
                    }
                    record.set(field, items);
                    break;
                case "id":
                    if (token == JsonToken.VALUE_NULL) break;
                    if (token != JsonToken.VALUE_NUMBER_INT) throw invalid();
                    record.put(field, parser.getLongValue());
                    break;
                case "all_day":
                case "completed":
                    if (token == JsonToken.VALUE_NULL) break;
                    if (token != JsonToken.VALUE_TRUE && token != JsonToken.VALUE_FALSE)
                        throw invalid();
                    record.put(field, parser.getBooleanValue());
                    break;
                default:
                    if (token == JsonToken.VALUE_NULL) break;
                    if (token != JsonToken.VALUE_STRING) throw invalid();
                    record.put(field, replaceUnpairedSurrogates(parser.getText()));
            }
        }
        return record;
    }

    private static String replaceUnpairedSurrogates(String text) {
        StringBuilder result = null;
        for (int index = 0; index < text.length(); index++) {
            char ch = text.charAt(index);
            if (!Character.isSurrogate(ch)) continue;
            if (index + 1 < text.length()
                    && Character.isSurrogatePair(ch, text.charAt(index + 1))) {
                index++;
                continue;
            }
            if (result == null) result = new StringBuilder(text);
            result.setCharAt(index, '\uFFFD');
        }
        return result == null ? text : result.toString();
    }

    private static IOException invalid() {
        return new IOException("Invalid Basecamp resource response");
    }
}
