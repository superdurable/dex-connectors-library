// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.github.GitHubClient.RequestFailure;
import io.superdurable.dexconnectors.github.GitHubClient.Response;
import io.superdurable.dexconnectors.github.GitHubIssueDispatch.Creation;
import io.superdurable.dexconnectors.github.GitHubIssueDispatch.Lookup;
import io.superdurable.dexconnectors.github.GitHubIssueDispatch.Match;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import static io.superdurable.dexconnectors.github.GitHubIssueDispatch.callMarker;
import static io.superdurable.dexconnectors.github.GitHubIssueDispatch.markedBody;
import static io.superdurable.dexconnectors.github.GitHubIssueDispatch.savedNumber;
import static io.superdurable.dexconnectors.github.GitHubIssueUpdates.encode;
import static io.superdurable.dexconnectors.github.GitHubIssueUpdates.isSingleLine;
import static io.superdurable.dexconnectors.github.GitHubIssueUpdates.labelNames;
import static io.superdurable.dexconnectors.github.GitHubJson.safeUrl;
import static io.superdurable.dexconnectors.github.GitHubJson.trim;
import static io.superdurable.dexconnectors.github.GitHubQueries.isLogin;
import static io.superdurable.dexconnectors.github.GitHubQueries.nextPage;
import static io.superdurable.dexconnectors.github.GitHubQueries.query;
import static io.superdurable.dexconnectors.github.GitHubQueries.relationPage;
import static io.superdurable.dexconnectors.github.GitHubQueries.repositoryPath;

final class GitHubIssueCreation {
    private static final String ISSUE = "createIssue";
    private static final String COMMENT = "createIssueComment";
    private static final int MAX_READ_BACK_PAGES = 5;

    private GitHubIssueCreation() {}

    static Mutation<CreateIssueInput, CreatedIssue> createIssue(GitHubClient client) {
        return new CreateIssue(client);
    }

    static Mutation<CreateIssueCommentInput, CreatedIssueComment> createIssueComment(GitHubClient client) {
        return new CreateIssueComment(client);
    }

    private static final class CreateIssue implements Mutation<CreateIssueInput, CreatedIssue> {
        private final GitHubClient client;
        private final MutationDefinition definition = GitHubClient.mutationDefinition(ISSUE);

        CreateIssue(GitHubClient client) { this.client = client; }

        @Override public MutationDefinition definition() { return definition; }

        @Override public String idempotencyKey(CallId call, CreateIssueInput input) { return call.value(); }

        @Override public MutationAttempt<CreatedIssue> invoke(Call call, CreateIssueInput input)
                throws InterruptedException {
            CreatedIssue requested = new CreatedIssue(input == null ? "" : trim(input.owner),
                    input == null ? "" : trim(input.repository), input == null ? "" : trim(input.title),
                    0, 0, "", "", "", null, null, null);
            if (input == null) return RequestFailure.invalidInput().mutation(ISSUE, requested);
            try {
                String path = repositoryPath(input.owner, input.repository) + "/issues";
                String marker = callMarker(call);
                byte[] payload = issuePayload(input, requested.title, marker);
                return GitHubIssueDispatch.create(client, call, new IssueCreation(path, marker, requested),
                        payload, definition.getStepDefaults().getExecuteMethodTimeout());
            } catch (RequestFailure failed) {
                return failed.mutation(ISSUE, requested);
            }
        }
    }

    private static final class CreateIssueComment implements Mutation<CreateIssueCommentInput, CreatedIssueComment> {
        private final GitHubClient client;
        private final MutationDefinition definition = GitHubClient.mutationDefinition(COMMENT);

        CreateIssueComment(GitHubClient client) { this.client = client; }

        @Override public MutationDefinition definition() { return definition; }

        @Override public String idempotencyKey(CallId call, CreateIssueCommentInput input) { return call.value(); }

        @Override public MutationAttempt<CreatedIssueComment> invoke(Call call, CreateIssueCommentInput input)
                throws InterruptedException {
            CreatedIssueComment requested = new CreatedIssueComment(input == null ? 0 : Math.max(0, input.issueNumber),
                    0, "", null);
            if (input == null || input.issueNumber <= 0 || trim(input.body).isEmpty())
                return RequestFailure.invalidInput().mutation(COMMENT, requested);
            try {
                String path = repositoryPath(input.owner, input.repository) + "/issues";
                String marker = callMarker(call);
                byte[] payload = encode(GitHubClient.JSON.createObjectNode().put("body", markedBody(input.body, marker)));
                return GitHubIssueDispatch.create(client, call, new CommentCreation(path, marker, requested),
                        payload, definition.getStepDefaults().getExecuteMethodTimeout());
            } catch (RequestFailure failed) {
                return failed.mutation(COMMENT, requested);
            }
        }
    }

    private static byte[] issuePayload(CreateIssueInput input, String title, String marker) throws RequestFailure {
        if (title.isEmpty() || title.codePointCount(0, title.length()) > 256 || !isSingleLine(title)
                || input.assignees.size() > 10) throw RequestFailure.invalidInput();
        ObjectNode payload = GitHubClient.JSON.createObjectNode().put("title", title)
                .put("body", markedBody(input.body, marker));
        ArrayNode labels = labelNames(input.labels);
        if (!labels.isEmpty()) payload.set("labels", labels);
        if (!input.assignees.isEmpty()) {
            ArrayNode assignees = payload.putArray("assignees");
            for (String value : input.assignees) {
                if (value == null || !isLogin(trim(value))) throw RequestFailure.invalidInput();
                assignees.add(trim(value));
            }
        }
        return encode(payload);
    }

    private static final class IssueCreation implements Creation<IssueRecord, CreatedIssue> {
        private final String path;
        private final String marker;
        private final CreatedIssue requested;

        IssueCreation(String path, String marker, CreatedIssue requested) {
            this.path = path;
            this.marker = marker;
            this.requested = requested;
        }

        @Override public String operation() { return ISSUE; }
        @Override public String path() { return path; }
        @Override public CreatedIssue requested() { return requested; }
        @Override public String providerId(IssueRecord record) { return Long.toString(record.value.number); }

        @Override public IssueRecord record(Response response) throws RequestFailure {
            Receipt receipt = response.receipt();
            IssueRecord record = new IssueRecord(new GitHubJson(receipt), response.tryJson());
            if (!record.isValid()) throw RequestFailure.malformed(receipt);
            return record;
        }

        @Override public MutationAttempt<CreatedIssue> confirmed(IssueRecord record, Receipt receipt) {
            Issue issue = record.value;
            CreatedIssue output = new CreatedIssue(requested.owner, requested.repository, issue.title,
                    issue.number, Math.max(0, record.id), issue.nodeId, issue.url, issue.state, issue.createdAt,
                    issue.labels, issue.assignees);
            return MutationAttempt.branch("created", output, receipt.toBuilder().providerObjectId(issue.nodeId).build());
        }

        @Override public Match<IssueRecord> readBack(Lookup lookup, String saved) throws RequestFailure, InterruptedException {
            if (!saved.isEmpty()) {
                long number = savedNumber(saved);
                Response response = lookup.read(path + "/" + number, Collections.emptyMap());
                IssueRecord result = record(response);
                if (result.value.number != number) throw RequestFailure.malformed(response.receipt());
                return new Match<>(result, response.receipt());
            }

            String account = lookup.account();
            Receipt receipt = Receipt.empty();
            for (long page = 1; page <= MAX_READ_BACK_PAGES; page++) {
                Response response = lookup.read(path, query("creator", account, "state", "all", "sort", "created",
                        "direction", "desc", "per_page", "30", "page", Long.toString(page)));
                receipt = response.receipt();
                GitHubJson fields = new GitHubJson(receipt);
                IssueRecord match = null;
                for (JsonNode row : fields.rows(response.tryJson(), true)) {
                    IssueRecord candidate = new IssueRecord(fields, row);
                    if (match == null && !candidate.pullRequest && candidate.isValid()
                            && candidate.author.equalsIgnoreCase(account) && candidate.body.contains(marker))
                        match = candidate;
                }
                if (match != null) return new Match<>(match, receipt);
                if (nextPage(response, page, receipt) == 0) break;
            }
            return new Match<>(null, receipt);
        }
    }

    private static final class CommentCreation implements Creation<CommentRecord, CreatedIssueComment> {
        private final String issuesPath;
        private final String path;
        private final String marker;
        private final CreatedIssueComment requested;

        CommentCreation(String issuesPath, String marker, CreatedIssueComment requested) {
            this.issuesPath = issuesPath;
            this.path = issuesPath + "/" + requested.issueNumber + "/comments";
            this.marker = marker;
            this.requested = requested;
        }

        @Override public String operation() { return COMMENT; }
        @Override public String path() { return path; }
        @Override public CreatedIssueComment requested() { return requested; }
        @Override public String providerId(CommentRecord record) { return Long.toString(record.id); }

        @Override public CommentRecord record(Response response) throws RequestFailure {
            Receipt receipt = response.receipt();
            CommentRecord record = new CommentRecord(new GitHubJson(receipt), response.tryJson());
            if (!record.isValid()) throw RequestFailure.malformed(receipt);
            return record;
        }

        @Override public MutationAttempt<CreatedIssueComment> confirmed(CommentRecord comment, Receipt receipt) {
            CreatedIssueComment output = new CreatedIssueComment(requested.issueNumber, comment.id, comment.url, comment.createdAt);
            return MutationAttempt.branch("created", output, receipt.toBuilder().providerObjectId(providerId(comment)).build());
        }

        @Override public Match<CommentRecord> readBack(Lookup lookup, String saved)
                throws RequestFailure, InterruptedException {
            if (!saved.isEmpty()) {
                long id = savedNumber(saved);
                Response response = lookup.read(issuesPath + "/comments/" + id, Collections.emptyMap());
                CommentRecord result = record(response);
                if (result.id != id) throw RequestFailure.malformed(response.receipt());
                return new Match<>(result, response.receipt());
            }

            String account = lookup.account();
            Receipt receipt = Receipt.empty();
            long page = 1;
            for (int pagesRead = 0; pagesRead < MAX_READ_BACK_PAGES; pagesRead++) {
                Response response = lookup.read(path, query("per_page", "100", "page", Long.toString(page)));
                receipt = response.receipt();
                GitHubJson fields = new GitHubJson(receipt);
                CommentRecord match = null;
                for (JsonNode row : fields.rows(response.tryJson(), true)) {
                    CommentRecord candidate = new CommentRecord(fields, row);
                    if (match == null && candidate.isValid() && candidate.author.equalsIgnoreCase(account)
                            && candidate.body.contains(marker)) match = candidate;
                }
                if (match != null) return new Match<>(match, receipt);
                page = page == 1 ? relationPage(response, "last", receipt) : page - 1;
                if (page <= 1) break;
            }
            return new Match<>(null, receipt);
        }
    }

    private static final class IssueRecord {
        final Issue value;
        final long id;
        final String body;
        final String author;
        final boolean pullRequest;

        IssueRecord(GitHubJson fields, JsonNode json) throws RequestFailure {
            JsonNode row = fields.object(json);
            value = GitHubRepositoryQueries.issue(fields, row, 0);
            id = fields.integer(row, "id");
            body = fields.text(row, "body");
            author = fields.text(fields.object(row.path("user")), "login");
            JsonNode pull = row.path("pull_request");
            pullRequest = !pull.isMissingNode() && !pull.isNull();
            if (pullRequest) fields.object(pull);
        }

        boolean isValid() {
            return value.number > 0 && !value.nodeId.isEmpty() && value.nodeId.getBytes(StandardCharsets.UTF_8).length <= 128
                    && !value.state.isEmpty() && value.createdAt != null && !value.createdAt.isZero();
        }
    }

    private static final class CommentRecord {
        final long id;
        final String body;
        final String author;
        final String url;
        final Rfc3339NanoTimestamp createdAt;

        CommentRecord(GitHubJson fields, JsonNode json) throws RequestFailure {
            JsonNode row = fields.object(json);
            id = fields.integer(row, "id");
            body = fields.text(row, "body");
            author = fields.text(fields.object(row.path("user")), "login");
            url = safeUrl(fields.text(row, "html_url"));
            createdAt = fields.timestamp(row, "created_at", true);
        }

        boolean isValid() { return id > 0 && createdAt != null && !createdAt.isZero(); }
    }
}
