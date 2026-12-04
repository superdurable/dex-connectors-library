// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.util.List;

final class JiraAddComment extends JiraFencedMutation<AddCommentInput, AddCommentOutput> {
    JiraAddComment(JiraClient client) {
        super(client, "addComment", "comment");
    }

    @Override AddCommentOutput echo(AddCommentInput input) {
        String requested = input == null ? "" : input.issueIdOrKey;
        String id = JiraIssueWire.trim(requested);
        return new AddCommentOutput(isIssue(id) ? id : requested, "", "", null, null);
    }

    @Override ObjectNode request(AddCommentInput input, AddCommentOutput requested) {
        if (!isIssue(requested.issueIdOrKey))
            throw new IllegalArgumentException("issueIdOrKey must be an issue key or numeric ID");
        return JiraClient.JSON.createObjectNode().set("body", JiraDocument.fromPlainText(input.body, "body", true));
    }

    @Override String path(AddCommentOutput requested) {
        return "/issue/" + requested.issueIdOrKey + "/comment";
    }

    @Override AddCommentOutput rejected(AddCommentOutput requested, List<String> fields) {
        return new AddCommentOutput(requested.issueIdOrKey, "", "", null, fields);
    }

    @Override String notFoundBranch() {
        return "notFound";
    }

    @Override String acceptedId(JsonNode resource) {
        if (!isComment(resource)) return "";
        return identity(resource);
    }

    @Override boolean hasCompleteIdentity(JsonNode resource) {
        return true;
    }

    @Override MutationAttempt<AddCommentOutput> complete(ReadBack readBack, JiraClient.Exchange response,
            AddCommentOutput requested, JsonNode comment) {
        String id = identity(comment);
        Rfc3339NanoTimestamp created = Rfc3339NanoTimestamp.ZERO;
        try {
            created = JiraIssueWire.timestamp(comment.path("created").asText(""));
        } catch (IllegalArgumentException invalid) {
            // The comment identity still proves the write.
        }
        AddCommentOutput output = new AddCommentOutput(requested.issueIdOrKey, id,
                comment.path("author").path("accountId").asText(""), created, null);
        return MutationAttempt.branch("added", output, readBack.session.receipt(response, id));
    }

    @Override JsonNode find(ReadBack readBack, AddCommentOutput requested, String id)
            throws InterruptedException, ReadBackUnavailable {
        if (!id.isEmpty()) {
            if (!JiraIssueWire.NUMERIC_ID.matcher(id).matches()) return null;
            JsonNode comment = readBack.read("GET", path(requested) + "/" + id + "?expand=properties", null);
            return id.equals(acceptedId(comment)) && confirms(readBack, comment) ? comment : null;
        }
        JsonNode page = readBack.read("GET", path(requested) + "?expand=properties&maxResults=50&orderBy=-created", null);
        if (page == null || !page.path("comments").isArray()) return null;
        JsonNode comments = page.path("comments");
        for (JsonNode comment : comments) if (!isComment(comment)) return null;
        for (JsonNode comment : comments) {
            if (!identity(comment).isEmpty() && confirms(readBack, comment)) return comment;
        }
        return null;
    }

    private static boolean confirms(ReadBack readBack, JsonNode comment)
            throws InterruptedException, ReadBackUnavailable {
        JsonNode properties = comment.path("properties");
        for (JsonNode property : properties) {
            if (CALL_PROPERTY.equals(property.path("key").asText()) && readBack.matches(property.path("value"))) return true;
        }
        if (!properties.isEmpty()) return false;
        return readBack.hasProperty("/comment/" + identity(comment) + "/properties/" + CALL_PROPERTY);
    }

    private static boolean isComment(JsonNode candidate) {
        if (candidate == null || candidate.isNull()) return true;
        try {
            JiraIssueWire.object(candidate);
            JiraIssueWire.text(candidate.path("id"));
            JiraIssueWire.text(candidate.path("created"));
            JsonNode author = JiraIssueWire.object(candidate.path("author"));
            JiraIssueWire.text(author.path("accountId"));
            JiraIssueWire.text(author.path("displayName"));
            for (JsonNode property : JiraIssueWire.array(candidate.path("properties"))) {
                JiraIssueWire.object(property);
                JiraIssueWire.text(property.path("key"));
                JiraIssueWire.text(property.path("value"));
            }
            return true;
        } catch (IllegalArgumentException invalid) {
            return false;
        }
    }

    private static boolean isIssue(String value) {
        return JiraIssueWire.NUMERIC_ID.matcher(value).matches() || JiraIssueWire.ISSUE_KEY.matcher(value).matches();
    }
}
