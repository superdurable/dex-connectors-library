// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.io.UnsupportedEncodingException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.DateTimeException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;

final class JiraIssueWire {
    static final Pattern NUMERIC_ID = Pattern.compile("[1-9][0-9]{0,17}");
    static final Pattern PROJECT_KEY = Pattern.compile("[A-Z][A-Z0-9_]{0,254}");
    static final Pattern ACCOUNT_ID = Pattern.compile("[A-Za-z0-9:_-]{1,128}");
    static final Pattern ISSUE_KEY = Pattern.compile("[A-Za-z][A-Za-z0-9_]*-[1-9][0-9]{0,17}");
    static final Pattern FIELD_ID = Pattern.compile("[A-Za-z][A-Za-z0-9_.-]{0,63}");
    private static final Pattern EDGE_SPACE = Pattern.compile(
            "^[\\p{Z}\\t\\n\\x0B\\f\\r\\x85]+|[\\p{Z}\\t\\n\\x0B\\f\\r\\x85]+$");
    private static final List<String> STANDARD_FIELDS = Collections.unmodifiableList(Arrays.asList(
            "summary", "status", "issuetype", "project", "assignee", "reporter", "priority", "labels", "created", "updated"));
    static final Issue EMPTY_ISSUE = new Issue("", "", "", null, null, null,
            null, null, null, null, "", false, null, null, null);

    private JiraIssueWire() {}

    static Issue read(JsonNode document, List<String> additionalFields, boolean includesDescription) {
        JsonNode resource = object(document);
        String id = text(resource.path("id"));
        String key = text(resource.path("key"));
        if (!NUMERIC_ID.matcher(id).matches() || !ISSUE_KEY.matcher(key).matches())
            throw new IllegalArgumentException("Invalid Jira issue identity");
        JsonNode fields = object(resource.path("fields"));
        JsonNode issueType = object(fields.path("issuetype"));
        JsonNode project = object(fields.path("project"));
        JsonNode priority = fields.path("priority");
        Issue.PriorityReference priorityReference = absent(priority) ? null : new Issue.PriorityReference(
                text(object(priority).path("id")), text(priority.path("name")));
        JiraDocument description = includesDescription ? JiraDocument.read(fields.path("description")) : JiraDocument.empty();
        Map<String, JsonNode> extra = new LinkedHashMap<>();
        for (String field : additionalFields) if (fields.has(field)) extra.put(field, fields.get(field));
        return new Issue(id, key, text(fields.path("summary")),
                readStatus(fields.path("status")),
                new Issue.TypeReference(text(issueType.path("id")), text(issueType.path("name")), bool(issueType.path("subtask"))),
                new Issue.ProjectReference(text(project.path("id")), text(project.path("key")), text(project.path("name"))),
                account(fields.path("assignee")), account(fields.path("reporter")), priorityReference,
                strings(fields.path("labels")), description.text, description.isTruncated,
                timestamp(text(fields.path("created"))), timestamp(text(fields.path("updated"))), extra);
    }

    static SearchIssuesOutput readSearch(JsonNode document, String jql, List<String> additionalFields) {
        JsonNode page = object(document);
        String token = text(page.path("nextPageToken"));
        if (token.getBytes(StandardCharsets.UTF_8).length > 4096)
            throw new IllegalArgumentException("Jira returned an oversized search token");
        List<Issue> issues = new ArrayList<>();
        for (JsonNode resource : array(page.path("issues"))) issues.add(read(resource, additionalFields, false));
        return new SearchIssuesOutput(jql, issues, token);
    }

    static boolean isDefiniteWriteRefusal(int status) {
        switch (status) {
            case 400: case 401: case 403: case 404: case 411: case 413: case 414: case 415: case 422:
                return true;
            default: return false;
        }
    }

    static List<String> rejectedFields(JsonNode body) {
        JsonNode errors = body == null ? null : body.path("errors");
        if (errors == null || !errors.isObject()) return Collections.emptyList();
        List<String> fields = new ArrayList<>();
        java.util.Iterator<java.util.Map.Entry<String, JsonNode>> entries = errors.fields();
        while (entries.hasNext()) {
            java.util.Map.Entry<String, JsonNode> entry = entries.next();
            if (!entry.getValue().isTextual() && !entry.getValue().isNull()) return Collections.emptyList();
            if (JiraIssueWire.FIELD_ID.matcher(entry.getKey()).matches()) fields.add(entry.getKey());
        }
        Collections.sort(fields);
        return fields.subList(0, Math.min(fields.size(), 20));
    }

    static Issue.Status readStatus(JsonNode resource) {
        JsonNode status = object(resource);
        JsonNode category = object(status.path("statusCategory"));
        return new Issue.Status(text(status.path("id")), text(status.path("name")), text(category.path("key")));
    }

    static List<String> requestedFields(List<String> additional, boolean includesDescription) {
        if (additional.size() > 20) throw new IllegalArgumentException("Jira accepts at most 20 additional fields");
        Set<String> fields = new LinkedHashSet<>(STANDARD_FIELDS);
        if (includesDescription) fields.add("description");
        for (String field : additional) {
            if (field == null || !FIELD_ID.matcher(field).matches())
                throw new IllegalArgumentException("Invalid Jira field ID");
            fields.add(field);
        }
        return new ArrayList<>(fields);
    }

    static boolean absent(JsonNode node) {
        return node == null || node.isNull() || node.isMissingNode();
    }

    static JsonNode object(JsonNode node) {
        if (absent(node)) return JsonNodeFactory.instance.objectNode();
        if (!node.isObject()) throw new IllegalArgumentException("Invalid Jira object");
        return node;
    }

    static JsonNode array(JsonNode node) {
        if (absent(node)) return JsonNodeFactory.instance.arrayNode();
        if (!node.isArray()) throw new IllegalArgumentException("Invalid Jira list");
        return node;
    }

    static String text(JsonNode node) {
        if (absent(node)) return "";
        if (!node.isTextual()) throw new IllegalArgumentException("Invalid Jira text");
        return node.textValue();
    }

    static String optionalText(String value) {
        return value == null ? "" : value;
    }

    static <Value> List<Value> immutableList(List<Value> values) {
        return values == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(values));
    }

    static String trim(String value) {
        return EDGE_SPACE.matcher(value).replaceAll("");
    }

    static String encodeQuery(String value) {
        try {
            return URLEncoder.encode(value, StandardCharsets.UTF_8.name());
        } catch (UnsupportedEncodingException impossible) {
            throw new IllegalStateException("UTF-8 is unavailable", impossible);
        }
    }

    private static boolean bool(JsonNode node) {
        if (absent(node)) return false;
        if (!node.isBoolean()) throw new IllegalArgumentException("Invalid Jira boolean");
        return node.booleanValue();
    }

    private static Issue.AccountReference account(JsonNode resource) {
        JsonNode value = object(resource);
        String id = text(value.path("accountId"));
        String name = text(value.path("displayName"));
        return id.isEmpty() ? null : new Issue.AccountReference(id, name);
    }

    private static List<String> strings(JsonNode node) {
        List<String> values = new ArrayList<>();
        for (JsonNode value : array(node)) values.add(text(value));
        return values;
    }

    static Rfc3339NanoTimestamp timestamp(String value) {
        if (value.isEmpty()) return Rfc3339NanoTimestamp.ZERO;
        try {
            String rfc3339 = value.replaceFirst("([+-][0-9]{2})([0-9]{2})$", "$1:$2");
            return Rfc3339NanoTimestamp.fromInstant(
                    Rfc3339NanoTimestamp.fromWire(rfc3339).toOffsetDateTime().toInstant());
        } catch (DateTimeException invalid) {
            throw new IllegalArgumentException("Invalid Jira timestamp", invalid);
        }
    }
}
