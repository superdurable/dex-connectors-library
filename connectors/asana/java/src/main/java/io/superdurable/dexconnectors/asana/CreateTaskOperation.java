// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

final class CreateTaskOperation extends TaskWriteOperation<CreateTaskInput, CreateTaskOutput> {
    CreateTaskOperation(AsanaClient client) {
        super(
                client,
                "createTask",
                "created",
                "providerRejected",
                "/tasks",
                "gid,name,permalink_url,created_at");
    }

    @Override
    CreateTaskOutput echo(CreateTaskInput input) {
        if (input == null) return new CreateTaskOutput("", "", "", "", "", "", null);
        return new CreateTaskOutput(
                "",
                AsanaQueries.trim(input.name),
                AsanaQueries.trim(input.projectId),
                AsanaQueries.trim(input.sectionId),
                AsanaQueries.trim(input.workspaceId),
                "",
                null);
    }

    @Override
    String postPath(CreateTaskInput input) {
        return "/tasks";
    }

    @Override
    ObjectNode fields(CreateTaskInput input, CreateTaskOutput echo) {
        if (echo.name.isEmpty()
                || echo.name.codePointCount(0, echo.name.length()) > 1024
                || echo.name
                        .codePoints()
                        .anyMatch(c -> c < 32 || c == 127 || (c >= 0xd800 && c <= 0xdfff))
                || !validText(input.notes)) throw new IllegalArgumentException();
        if (echo.projectId.isEmpty() == echo.workspaceId.isEmpty())
            throw new IllegalArgumentException();
        ObjectNode fields = AsanaClient.JSON.createObjectNode().put("name", echo.name);
        if (!AsanaQueries.trim(input.notes).isEmpty()) fields.put("notes", input.notes);
        if (echo.projectId.isEmpty()) {
            if (!echo.sectionId.isEmpty() || !AsanaQueries.gid(echo.workspaceId))
                throw new IllegalArgumentException();
            fields.put("workspace", echo.workspaceId);
        } else {
            if (!AsanaQueries.gid(echo.projectId)) throw new IllegalArgumentException();
            if (echo.sectionId.isEmpty()) fields.putArray("projects").add(echo.projectId);
            else {
                if (!AsanaQueries.gid(echo.sectionId)) throw new IllegalArgumentException();
                fields.putArray("memberships")
                        .addObject()
                        .put("project", echo.projectId)
                        .put("section", echo.sectionId);
            }
        }
        String assignee = AsanaQueries.trim(input.assigneeId), due = AsanaQueries.trim(input.dueOn);
        UpdateTaskOperation.addTaskFields(
                fields,
                assignee.isEmpty() ? null : assignee,
                due.isEmpty() ? null : due,
                input.customFields);
        return fields;
    }

    @Override
    CreateTaskOutput decode(JsonNode row, String id, CreateTaskOutput echo) {
        return new CreateTaskOutput(
                id,
                echo.name,
                echo.projectId,
                echo.sectionId,
                echo.workspaceId,
                AsanaQueries.text(row, "permalink_url"),
                createdAt(row));
    }
}
