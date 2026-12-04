// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

final class AddCommentOperation extends TaskWriteOperation<AddCommentInput, AddCommentOutput> {
    AddCommentOperation(AsanaClient client) {
        super(
                client,
                "addComment",
                "added",
                "notFound",
                "/stories",
                "gid,created_at,created_by.gid,created_by.name,resource_subtype");
    }

    @Override
    AddCommentOutput echo(AddCommentInput input) {
        return new AddCommentOutput(
                input == null ? "" : AsanaQueries.trim(input.taskId), "", null, null);
    }

    @Override
    String postPath(AddCommentInput input) {
        return "/tasks/" + AsanaQueries.trim(input.taskId) + "/stories";
    }

    @Override
    ObjectNode fields(AddCommentInput input, AddCommentOutput echo) {
        if (!AsanaQueries.gid(echo.taskId)
                || AsanaQueries.trim(input.text).isEmpty()
                || !validText(input.text)) throw new IllegalArgumentException();
        return AsanaClient.JSON.createObjectNode().put("text", input.text);
    }

    @Override
    AddCommentOutput decode(JsonNode row, String id, AddCommentOutput echo) {
        return new AddCommentOutput(
                echo.taskId,
                id,
                AsanaQueries.reference(AsanaQueries.field(row, "created_by"), UserReference::new),
                createdAt(row));
    }
}
