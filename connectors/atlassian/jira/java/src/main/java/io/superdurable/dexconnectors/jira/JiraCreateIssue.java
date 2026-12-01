// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import java.nio.charset.StandardCharsets;
import java.util.List;

final class JiraCreateIssue extends JiraFencedMutation<CreateIssueInput, CreateIssueOutput> {
    JiraCreateIssue(JiraClient client) {
        super(client, "createIssue", "issue");
    }

    @Override CreateIssueOutput echo(CreateIssueInput input) {
        return input == null ? new CreateIssueOutput("", "", "", "", "", null)
                : new CreateIssueOutput("", "", JiraIssueWire.trim(input.projectKey),
                        JiraIssueWire.trim(input.projectId), JiraIssueWire.trim(input.summary), null);
    }

    @Override ObjectNode request(CreateIssueInput input, CreateIssueOutput requested) {
        if (input == null) throw new IllegalArgumentException("Jira createIssue input is required");
        ObjectNode body = JiraClient.JSON.createObjectNode();
        ObjectNode fields = body.putObject("fields");
        if (requested.projectKey.isEmpty() == requested.projectId.isEmpty())
            throw new IllegalArgumentException("Set exactly one of projectKey and projectId");
        if (requested.projectKey.isEmpty()) {
            if (!JiraIssueWire.NUMERIC_ID.matcher(requested.projectId).matches())
                throw new IllegalArgumentException("projectId must be a numeric project ID");
            fields.putObject("project").put("id", requested.projectId);
        } else {
            if (!JiraIssueWire.PROJECT_KEY.matcher(requested.projectKey).matches())
                throw new IllegalArgumentException("projectKey must be an uppercase key such as OPS");
            fields.putObject("project").put("key", requested.projectKey);
        }

        String typeId = JiraIssueWire.trim(input.issueTypeId);
        String typeName = JiraIssueWire.trim(input.issueTypeName);
        if (typeId.isEmpty() == typeName.isEmpty())
            throw new IllegalArgumentException("Set exactly one of issueTypeName and issueTypeId");
        if (typeId.isEmpty()) {
            validateSingleLine(typeName, "issueTypeName");
            fields.putObject("issuetype").put("name", typeName);
        } else {
            if (!JiraIssueWire.NUMERIC_ID.matcher(typeId).matches())
                throw new IllegalArgumentException("issueTypeId must be a numeric issue type ID");
            fields.putObject("issuetype").put("id", typeId);
        }

        validateSingleLine(requested.summary, "summary");
        fields.put("summary", requested.summary);
        ObjectNode description = JiraDocument.fromPlainText(input.description, "description", false);
        if (!JiraIssueWire.trim(input.description).isEmpty()) fields.set("description", description);
        validateLabels(input.labels);
        if (!input.labels.isEmpty()) fields.set("labels", JiraClient.JSON.valueToTree(input.labels));
        String assignee = JiraIssueWire.trim(input.assigneeAccountId);
        if (!assignee.isEmpty()) {
            if (!JiraIssueWire.ACCOUNT_ID.matcher(assignee).matches())
                throw new IllegalArgumentException("assigneeAccountId must be an Atlassian account ID");
            fields.putObject("assignee").put("accountId", assignee);
        }
        return body;
    }

    @Override String path(CreateIssueOutput requested) {
        return "/issue";
    }

    @Override CreateIssueOutput rejected(CreateIssueOutput requested, List<String> fields) {
        return new CreateIssueOutput("", "", requested.projectKey, requested.projectId, requested.summary, fields);
    }

    @Override String notFoundBranch() {
        return "providerRejected";
    }

    @Override String acceptedId(JsonNode resource) {
        if (resource != null && !JiraIssueWire.absent(resource.path("key")) && !resource.path("key").isTextual())
            return "";
        return identity(resource);
    }

    @Override boolean hasCompleteIdentity(JsonNode issue) {
        return JiraIssueWire.ISSUE_KEY.matcher(issue.path("key").asText("")).matches();
    }

    @Override MutationAttempt<CreateIssueOutput> complete(ReadBack readBack, JiraClient.Exchange response,
            CreateIssueOutput requested, JsonNode issue) {
        String key = issue.path("key").textValue();
        CreateIssueOutput output = new CreateIssueOutput(identity(issue), key, requested.projectKey,
                requested.projectId, requested.summary, null);
        return MutationAttempt.branch("created", output, readBack.session.receipt(response, key));
    }

    @Override JsonNode find(ReadBack readBack, CreateIssueOutput requested, String id)
            throws InterruptedException, ReadBackUnavailable {
        if (!id.isEmpty()) {
            if (!JiraIssueWire.NUMERIC_ID.matcher(id).matches()) return null;
            JsonNode candidate = readBack.read("GET", "/issue/" + id + "?fields=summary&properties=" + CALL_PROPERTY, null);
            return id.equals(identity(candidate)) && confirms(readBack, requested, candidate) ? candidate : null;
        }

        String project = requested.projectId.isEmpty() ? JiraJql.quote(requested.projectKey) : requested.projectId;
        String jql;
        try {
            jql = "project = " + project + " AND " + JiraJql.summaryPhraseClause(requested.summary) + " ORDER BY created DESC";
        } catch (IllegalArgumentException invalid) {
            return null;
        }
        ObjectNode search = JiraClient.JSON.createObjectNode().put("jql", jql).put("maxResults", 50);
        search.putArray("fields").add("summary");
        search.putArray("properties").add(CALL_PROPERTY);
        JsonNode page = readBack.read("POST", "/search/jql", bytes(search));
        if (page == null || !page.path("issues").isArray()) return null;
        for (JsonNode candidate : page.path("issues")) {
            if (confirms(readBack, requested, candidate)) return candidate;
        }
        return null;
    }

    private boolean confirms(ReadBack readBack, CreateIssueOutput requested, JsonNode issue)
            throws InterruptedException, ReadBackUnavailable {
        String id = identity(issue);
        if (id.isEmpty() || !hasCompleteIdentity(issue)
                || !requested.summary.equals(issue.path("fields").path("summary").textValue())) return false;
        JsonNode properties = issue.path("properties");
        if (!JiraIssueWire.absent(properties) && !properties.isObject()) return false;
        JsonNode property = properties.get(CALL_PROPERTY);
        if (property != null) return readBack.matches(property) || readBack.matches(property.path("value"));
        return readBack.hasProperty("/issue/" + id + "/properties/" + CALL_PROPERTY);
    }

    private static void validateSingleLine(String value, String field) {
        if (value.isEmpty()) throw new IllegalArgumentException(field + " is required");
        if (!StandardCharsets.UTF_8.newEncoder().canEncode(value) || value.codePointCount(0, value.length()) > 255
                || value.chars().anyMatch(character -> character < ' ' || character == 127)) {
            throw new IllegalArgumentException(field + " must be a line of 1 to 255 characters without controls");
        }
    }

    private static void validateLabels(List<String> labels) {
        if (labels.size() > 50) throw new IllegalArgumentException("labels accepts at most 50 labels");
        for (String label : labels) {
            if (label == null || label.isEmpty() || label.codePointCount(0, label.length()) > 255
                    || !StandardCharsets.UTF_8.newEncoder().canEncode(label)
                    || label.chars().anyMatch(JiraCreateIssue::isLabelWhitespace)) {
                throw new IllegalArgumentException("each label must be 1 to 255 characters without whitespace");
            }
        }
    }

    private static boolean isLabelWhitespace(int character) {
        return character <= ' ' || character == 0x7f || character == 0x85
                || character == 0xa0 || character == 0x2028 || character == 0x2029;
    }
}
