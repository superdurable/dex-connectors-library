// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.nio.charset.StandardCharsets;
import java.util.List;

final class JiraIssueQueries {
    private JiraIssueQueries() {}

    static final class Search implements Query<SearchIssuesInput, SearchIssuesOutput> {
        private static final String OPERATION = "searchIssues";
        private static final SearchIssuesOutput EMPTY = new SearchIssuesOutput("", null, "");
        private final JiraClient client;
        private final QueryDefinition definition = JiraClient.queryDefinition(OPERATION);

        Search(JiraClient client) {
            this.client = client;
        }

        @Override public QueryDefinition definition() {
            return definition;
        }

        @Override public QueryAttempt<SearchIssuesOutput> invoke(Call call, SearchIssuesInput input) throws InterruptedException {
            ObjectNode request;
            try {
                request = searchRequest(input);
            } catch (IllegalArgumentException invalid) {
                return JiraClient.ReadFailure.defect(FailureKind.VALIDATION, invalid.getMessage())
                        .attempt(OPERATION, "defect", EMPTY, Receipt.empty());
            }
            String jql = request.path("jql").textValue();
            SearchIssuesOutput output = EMPTY;
            Receipt receipt = Receipt.empty();
            try {
                JiraClient.Session session = client.openSession(call);
                output = new SearchIssuesOutput(jql, null, "");
                JiraClient.Exchange exchange = session.read("POST", "/search/jql", request.toString().getBytes(StandardCharsets.UTF_8));
                receipt = session.receipt(exchange, "");
                return QueryAttempt.branch("searched", JiraIssueWire.readSearch(exchange.readDocument(), jql, input.additionalFields),
                        receipt, null);
            } catch (JiraClient.ReadFailure failure) {
                return failure.attempt(OPERATION, failure.branch, output, receipt);
            } catch (IllegalArgumentException invalid) {
                return JiraClient.ReadFailure.invalid(FailureKind.PROTOCOL)
                        .attempt(OPERATION, "invalidResponse", output, receipt);
            }
        }
    }

    static final class Get implements Query<GetIssueInput, Issue> {
        private static final String OPERATION = "getIssue";
        private final JiraClient client;
        private final QueryDefinition definition = JiraClient.queryDefinition(OPERATION);

        Get(JiraClient client) {
            this.client = client;
        }

        @Override public QueryDefinition definition() {
            return definition;
        }

        @Override public QueryAttempt<Issue> invoke(Call call, GetIssueInput input) throws InterruptedException {
            String issueIdOrKey;
            List<String> fields;
            try {
                if (input == null) throw new IllegalArgumentException("Jira lookup input is required");
                issueIdOrKey = JiraIssueWire.trim(input.issueIdOrKey);
                if (!JiraIssueWire.NUMERIC_ID.matcher(issueIdOrKey).matches()
                        && !JiraIssueWire.ISSUE_KEY.matcher(issueIdOrKey).matches())
                    throw new IllegalArgumentException("Jira issueIdOrKey must be an issue key or numeric ID");
                fields = JiraIssueWire.requestedFields(input.additionalFields, true);
            } catch (IllegalArgumentException invalid) {
                return JiraClient.ReadFailure.defect(FailureKind.VALIDATION, invalid.getMessage()).attempt(
                        OPERATION, "defect", JiraIssueWire.EMPTY_ISSUE, Receipt.empty());
            }

            Receipt receipt = Receipt.empty();
            try {
                JiraClient.Session session = client.openSession(call);
                String path = "/issue/" + issueIdOrKey + "?fields=" + JiraIssueWire.encodeQuery(String.join(",", fields));
                JiraClient.Exchange exchange = session.read("GET", path, null);
                receipt = session.receipt(exchange, issueIdOrKey);
                Issue issue = JiraIssueWire.read(exchange.readDocument(), input.additionalFields, true);
                return QueryAttempt.branch("found", issue, session.receipt(exchange, issue.key), null);
            } catch (JiraClient.ReadFailure failure) {
                String branch = "providerRejected".equals(failure.branch) && failure.kind == FailureKind.NOT_FOUND
                        ? "notFound" : failure.branch;
                return failure.attempt(OPERATION, branch, JiraIssueWire.EMPTY_ISSUE, receipt);
            } catch (IllegalArgumentException invalid) {
                return JiraClient.ReadFailure.invalid(FailureKind.PROTOCOL)
                        .attempt(OPERATION, "invalidResponse", JiraIssueWire.EMPTY_ISSUE, receipt);
            }
        }
    }

    private static ObjectNode searchRequest(SearchIssuesInput input) {
        if (input == null) throw new IllegalArgumentException("Jira search input is required");
        String jql = JiraIssueWire.trim(input.jql);
        if (input.filter != null) {
            if (!jql.isEmpty()) throw new IllegalArgumentException("Jira accepts one of filter and jql");
            jql = input.filter.jql();
        } else if (jql.isEmpty() || jql.codePointCount(0, jql.length()) > 16384 || jql.indexOf(0) >= 0
                || !StandardCharsets.UTF_8.newEncoder().canEncode(jql)) {
            throw new IllegalArgumentException("Jira jql must be nonblank valid UTF-8, at most 16384 characters, without NUL");
        }
        int size = input.pageSize == 0 ? 50 : input.pageSize;
        if (size < 1 || size > 100) throw new IllegalArgumentException("Jira pageSize must be between 1 and 100");
        String token = JiraIssueWire.trim(input.nextPageToken);
        if (token.length() > 4096 || !token.chars().allMatch(character -> character >= 0x21 && character <= 0x7e))
            throw new IllegalArgumentException("Jira nextPageToken must be the printable token from a previous page");
        ObjectNode request = JiraClient.JSON.createObjectNode().put("jql", jql);
        request.set("fields", JiraClient.JSON.valueToTree(JiraIssueWire.requestedFields(input.additionalFields, false)));
        request.put("maxResults", size);
        if (!token.isEmpty()) request.put("nextPageToken", token);
        return request;
    }
}
