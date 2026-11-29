// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;

import java.io.UnsupportedEncodingException;
import java.net.URLEncoder;
import java.time.*;
import java.time.temporal.ChronoUnit;
import java.util.*;
import java.util.function.BiFunction;

final class AsanaQueries {
    private AsanaQueries() {}

    private static final String SUMMARY =
            "name,resource_subtype,completed,completed_at,assignee.name,due_on,due_at,start_on,memberships.project.name,memberships.section.name,parent.name,permalink_url,created_at,modified_at";
    private static final String DETAIL =
            SUMMARY
                    + ",workspace.name,notes,custom_fields.name,custom_fields.resource_subtype,custom_fields.display_value,custom_fields.text_value,custom_fields.number_value,custom_fields.enum_value.name,custom_fields.multi_enum_values.name";

    static String detailPath(String id) {
        return "/tasks/" + id + "?opt_fields=" + escape(DETAIL);
    }

    static Task taskDetail(JsonNode root) {
        return task(field(root, "data"), true);
    }

    static Query<GetTaskInput, Task> getTask(AsanaClient client) {
        return new TaskQuery<>(
                client,
                "getTask",
                "found",
                new Task(
                        null, null, null, false, null, null, null, null, null, null, null, null,
                        null, false, null, null, null, null),
                input -> {
                    String id = trim(input.taskId);
                    return gid(id) ? detailPath(id) : null;
                },
                input -> trim(input.taskId),
                AsanaQueries::taskDetail);
    }

    static Query<ListTasksInput, ListTasksOutput> listTasks(AsanaClient client) {
        return new TaskQuery<>(
                client,
                "listTasks",
                "listed",
                new ListTasksOutput(null, null),
                AsanaQueries::pagePath,
                input -> "",
                AsanaQueries::page);
    }

    private static String pagePath(ListTasksInput input) {
        String project = trim(input.projectId),
                section = trim(input.sectionId),
                offset = trim(input.offset);
        if (project.isEmpty() == section.isEmpty()
                || input.isIncompleteOnly && input.completedSince != null
                || !validOffset(offset)
                || input.pageSize < 0
                || input.pageSize > 100) return null;
        String id = project.isEmpty() ? section : project;
        if (!gid(id)) return null;
        Map<String, String> params = new TreeMap<>();
        params.put(project.isEmpty() ? "section" : "project", id);
        params.put("opt_fields", SUMMARY);
        params.put("limit", String.valueOf(input.pageSize == 0 ? 50 : input.pageSize));
        if (input.isIncompleteOnly) params.put("completed_since", "now");
        if (input.completedSince != null)
            params.put("completed_since", wholeSeconds(input.completedSince));
        if (input.modifiedSince != null)
            params.put("modified_since", wholeSeconds(input.modifiedSince));
        if (!offset.isEmpty()) params.put("offset", offset);
        StringJoiner query = new StringJoiner("&");
        params.forEach((key, value) -> query.add(key + "=" + escape(value)));
        return "/tasks?" + query;
    }

    static String trim(String value) {
        return value.replaceAll("(?U)^\\s+|\\s+$", "");
    }

    private static String escape(String value) {
        try {
            return URLEncoder.encode(value, "UTF-8").replace("*", "%2A").replace("%7E", "~");
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
    }

    private static String wholeSeconds(Rfc3339NanoTimestamp time) {
        return time.toOffsetDateTime().toInstant().truncatedTo(ChronoUnit.SECONDS).toString();
    }

    static boolean gid(String id) {
        return id.matches("[0-9]{1,64}");
    }

    private static boolean validOffset(String value) {
        return value.length() <= 4096 && value.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static ListTasksOutput page(JsonNode root) {
        JsonNode rows = field(root, "data");
        if (rows == null || !rows.isArray() || rows.size() > 100)
            throw new IllegalArgumentException();
        List<Task> tasks = new ArrayList<>();
        for (JsonNode row : rows) tasks.add(task(row, false));
        String offset = text(field(root, "next_page"), "offset");
        if (!validOffset(offset)) throw new IllegalArgumentException();
        return new ListTasksOutput(tasks, offset);
    }

    private static Task task(JsonNode row, boolean detail) {
        String id = text(row, "gid");
        if (!gid(id)) throw new IllegalArgumentException();
        List<TaskMembership> memberships = new ArrayList<>();
        for (JsonNode member : array(row, "memberships")) {
            ProjectReference project = reference(field(member, "project"), ProjectReference::new);
            SectionReference section = reference(field(member, "section"), SectionReference::new);
            if (project != null && memberships.size() < 20)
                memberships.add(new TaskMembership(project, section));
        }
        List<CustomFieldValue> fields = new ArrayList<>();
        for (JsonNode item : array(row, "custom_fields")) {
            CustomFieldValue field = customField(item);
            if (detail && fields.size() < 50 && gid(field.id)) fields.add(field);
        }
        WorkspaceReference workspace = reference(field(row, "workspace"), WorkspaceReference::new);
        String notes = text(row, "notes");
        boolean truncated = detail && notes.codePointCount(0, notes.length()) > 65536;
        return new Task(
                id,
                text(row, "name"),
                text(row, "resource_subtype"),
                completed(row),
                time(row, "completed_at"),
                reference(field(row, "assignee"), UserReference::new),
                date(row, "due_on"),
                time(row, "due_at"),
                date(row, "start_on"),
                memberships,
                reference(field(row, "parent"), TaskReference::new),
                detail ? workspace : null,
                detail
                        ? (truncated
                                ? notes.substring(0, notes.offsetByCodePoints(0, 65536))
                                : notes)
                        : "",
                truncated,
                fields,
                text(row, "permalink_url"),
                time(row, "created_at"),
                time(row, "modified_at"));
    }

    private static CustomFieldValue customField(JsonNode row) {
        List<EnumOptionReference> options = new ArrayList<>();
        for (JsonNode item : array(row, "multi_enum_values")) {
            EnumOptionReference option = reference(item, EnumOptionReference::new);
            if (option != null) options.add(option);
        }
        JsonNode number = field(row, "number_value");
        if (number != null && (!number.isNumber() || !Double.isFinite(number.doubleValue())))
            throw new IllegalArgumentException();
        return new CustomFieldValue(
                text(row, "gid"),
                text(row, "name"),
                text(row, "resource_subtype"),
                text(row, "display_value"),
                optionalText(row, "text_value"),
                number == null ? null : number.doubleValue(),
                reference(field(row, "enum_value"), EnumOptionReference::new),
                options);
    }

    private static <T> T reference(JsonNode node, BiFunction<String, String, T> make) {
        String id = text(node, "gid"), name = text(node, "name");
        return gid(id) ? make.apply(id, name) : null;
    }

    private static boolean completed(JsonNode row) {
        JsonNode value = field(row, "completed");
        if (value != null && !value.isBoolean()) throw new IllegalArgumentException();
        return value != null && value.booleanValue();
    }

    private static Rfc3339NanoTimestamp time(JsonNode row, String key) {
        String value = text(row, key);
        if (value.isEmpty()) return null;
        return Rfc3339NanoTimestamp.fromInstant(
                Rfc3339NanoTimestamp.fromWire(value).toOffsetDateTime().toInstant());
    }

    private static String date(JsonNode row, String key) {
        String value = text(row, key);
        if (!value.isEmpty()) {
            if (!value.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) throw new IllegalArgumentException();
            LocalDate.parse(value);
        }
        return value;
    }

    private static Iterable<JsonNode> array(JsonNode row, String key) {
        JsonNode value = field(row, key);
        if (value == null) return Collections.emptyList();
        if (!value.isArray()) throw new IllegalArgumentException();
        return value;
    }

    private static String text(JsonNode row, String key) {
        String value = optionalText(row, key);
        return value == null ? "" : value;
    }

    private static String optionalText(JsonNode row, String key) {
        JsonNode value = field(row, key);
        if (value == null) return null;
        if (!value.isTextual()) throw new IllegalArgumentException();
        return value.textValue();
    }

    private static JsonNode field(JsonNode row, String key) {
        if (row == null || row.isNull()) return null;
        if (!row.isObject()) throw new IllegalArgumentException();
        JsonNode value = null;
        Iterator<Map.Entry<String, JsonNode>> fields = row.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> entry = fields.next();
            if (key.equalsIgnoreCase(entry.getKey())) value = entry.getValue();
        }
        return value == null || value.isNull() ? null : value;
    }
}
