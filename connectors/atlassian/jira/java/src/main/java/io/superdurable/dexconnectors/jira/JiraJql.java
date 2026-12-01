// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

final class JiraJql {
    private JiraJql() {}

    static String filter(IssueSearchFilter filter) {
        List<String> clauses = new ArrayList<>();
        addInClause(clauses, "project", filter.projectKeys);
        addInClause(clauses, "issuetype", filter.issueTypeNames);
        addInClause(clauses, "status", filter.statusNames);
        addInClause(clauses, "labels", filter.labels);
        if (!filter.statusCategories.isEmpty()) {
            List<String> categories = new ArrayList<>();
            for (String category : filter.statusCategories) {
                switch (JiraIssueWire.optionalText(category)) {
                    case "new": categories.add("2"); break;
                    case "indeterminate": categories.add("4"); break;
                    case "done": categories.add("3"); break;
                    default: throw new IllegalArgumentException("Jira statusCategories accepts new, indeterminate, and done");
                }
            }
            clauses.add("statusCategory in (" + String.join(", ", categories) + ")");
        }
        for (String id : filter.assigneeAccountIds) {
            if (id == null || !JiraIssueWire.ACCOUNT_ID.matcher(id).matches())
                throw new IllegalArgumentException("Jira assigneeAccountIds must be Atlassian account IDs");
        }
        String assignees = inClause("assignee", filter.assigneeAccountIds);
        if (filter.includesUnassigned) {
            clauses.add(assignees.isEmpty() ? "assignee is EMPTY" : "(" + assignees + " OR assignee is EMPTY)");
        } else if (!assignees.isEmpty()) {
            clauses.add(assignees);
        }
        String phrase = JiraIssueWire.trim(filter.summaryPhrase);
        if (!phrase.isEmpty()) clauses.add(summaryPhraseClause(phrase));
        if (clauses.isEmpty()) throw new IllegalArgumentException("Jira filters need at least one clause");
        String order;
        switch (filter.order) {
            case "":
            case "createdDescending": order = "created DESC"; break;
            case "updatedDescending": order = "updated DESC"; break;
            case "createdAscending": order = "created ASC"; break;
            default: throw new IllegalArgumentException("Invalid Jira filter order");
        }
        return String.join(" AND ", clauses) + " ORDER BY " + order;
    }

    static String quote(String value) {
        if (value == null || !StandardCharsets.UTF_8.newEncoder().canEncode(value)
                || value.codePointCount(0, value.length()) > 1024
                || value.chars().anyMatch(character -> character < ' ' || character == 127))
            throw new IllegalArgumentException("Jira JQL values must be valid UTF-8, at most 1024 characters, without ASCII controls");
        return escape(value);
    }

    static String summaryPhraseClause(String phrase) {
        return "summary ~ " + quote(escape(phrase));
    }

    private static String escape(String value) {
        return "\"" + value.replace("\\", "\\\\").replace("\"", "\\\"") + "\"";
    }

    private static void addInClause(List<String> clauses, String field, List<String> values) {
        String clause = inClause(field, values);
        if (!clause.isEmpty()) clauses.add(clause);
    }

    private static String inClause(String field, List<String> values) {
        if (values.isEmpty()) return "";
        if (values.size() > 50) throw new IllegalArgumentException("Too many Jira filter values");
        List<String> literals = new ArrayList<>();
        for (String value : values) {
            String trimmed = JiraIssueWire.trim(JiraIssueWire.optionalText(value));
            if (trimmed.isEmpty()) throw new IllegalArgumentException("Jira filter values must be nonblank");
            literals.add(quote(trimmed));
        }
        return field + " in (" + String.join(", ", literals) + ")";
    }
}
