// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.github.GitHubClient.RequestFailure;
import io.superdurable.dexconnectors.github.GitHubClient.Response;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.net.URI;
import java.net.URISyntaxException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;
import static io.superdurable.dexconnectors.github.GitHubJson.bounded;
import static io.superdurable.dexconnectors.github.GitHubJson.safeUrl;
import static io.superdurable.dexconnectors.github.GitHubJson.trim;
import static io.superdurable.dexconnectors.github.GitHubQueries.repositoryPath;

final class GitHubIssueUpdates {
    private GitHubIssueUpdates() {}

    static Mutation<SetIssueStateInput, UpdatedIssueState> setIssueState(GitHubClient client) {
        return new SetIssueState(client);
    }

    static Mutation<ReplaceIssueLabelsInput, ReplacedIssueLabels> replaceIssueLabels(GitHubClient client) {
        return new ReplaceIssueLabels(client);
    }

    private static Response update(GitHubClient client, Call call, String method, String path, ObjectNode payload)
            throws RequestFailure, InterruptedException {
        Response response = client.openForWrite(call).update(method, path, encode(payload));
        try {
            client.classify(response, response.receipt());
            return response;
        } catch (RequestFailure failure) {
            if (!isDefiniteRefusal(response.status)) throw RequestFailure.retry(failure.kind, failure.delay);
            throw refusal(response.status, failure);
        }
    }

    static byte[] encode(ObjectNode payload) throws RequestFailure {
        try {
            return GitHubClient.JSON.writeValueAsBytes(payload);
        } catch (JsonProcessingException invalid) {
            throw new RequestFailure("defect", FailureKind.LOCAL_DEFECT, Receipt.empty());
        }
    }

    static RequestFailure refusal(int status, RequestFailure failure) {
        if ("providerRejected".equals(failure.branch) && (status == 400 || status == 422))
            return new RequestFailure(failure.branch, FailureKind.VALIDATION, failure.receipt);
        return failure;
    }

    static boolean isDefiniteRefusal(int status) {
        switch (status) {
            case 400: case 401: case 403: case 404: case 411: case 413: case 414: case 415: case 422:
                return true;
            default:
                return false;
        }
    }

    static ArrayNode labelNames(List<String> labels) throws RequestFailure {
        if (labels.size() > 100) throw RequestFailure.invalidInput();
        ArrayNode names = GitHubClient.JSON.createArrayNode();
        for (String value : labels) {
            if (value == null) throw RequestFailure.invalidInput();
            String name = trim(value);
            if (name.isEmpty() || name.codePointCount(0, name.length()) > 50 || !isSingleLine(name))
                throw RequestFailure.invalidInput();
            names.add(name);
        }
        return names;
    }

    static boolean isSingleLine(String value) {
        return value.codePoints().noneMatch(code -> Character.isISOControl(code) || code >= 0xd800 && code <= 0xdfff);
    }

    private static boolean isStateReason(String state, String reason) {
        if ("open".equals(state)) return reason.isEmpty() || "reopened".equals(reason);
        return "closed".equals(state) && (reason.isEmpty() || "completed".equals(reason) || "not_planned".equals(reason));
    }

    static String issueWebUrl(String baseUrl, String path) {
        try {
            URI base = URI.create(baseUrl);
            String authority = base.getRawAuthority();
            if ("api.github.com".equalsIgnoreCase(base.getHost()) && base.getPath().replace("/", "").isEmpty()) {
                authority = "github.com";
            } else if (!"/api/v3".equals(base.getPath().replaceFirst("/+$", ""))) {
                return "";
            }
            return new URI(base.getScheme(), authority, path, null, null).toASCIIString();
        } catch (IllegalArgumentException | URISyntaxException malformed) {
            return "";
        }
    }

    private static RequestFailure invalidAnswer() {
        return RequestFailure.retry(FailureKind.PROTOCOL, Duration.ZERO);
    }

    private abstract static class IssueUpdate<I, O> implements Mutation<I, O> {
        final GitHubClient client;
        final String operation;
        private final MutationDefinition definition;

        IssueUpdate(GitHubClient client, String operation) {
            this.client = client;
            this.operation = operation;
            definition = GitHubClient.mutationDefinition(operation);
        }

        @Override public final MutationDefinition definition() { return definition; }

        @Override public final String idempotencyKey(CallId call, I input) { return call.toString(); }

        @Override public final MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
            O requested = requested(input);
            if (input == null) return RequestFailure.invalidInput().mutation(operation, requested);
            try {
                return write(call, input);
            } catch (RequestFailure failure) {
                return failure.mutation(operation, requested);
            }
        }

        abstract O requested(I input);

        abstract MutationAttempt<O> write(Call call, I input) throws RequestFailure, InterruptedException;
    }

    private static final class SetIssueState extends IssueUpdate<SetIssueStateInput, UpdatedIssueState> {
        SetIssueState(GitHubClient client) {
            super(client, "setIssueState");
        }

        @Override UpdatedIssueState requested(SetIssueStateInput input) {
            return new UpdatedIssueState(input == null ? 0 : Math.max(0, input.issueNumber), "", "", "", null);
        }

        @Override MutationAttempt<UpdatedIssueState> write(Call call, SetIssueStateInput input)
                throws RequestFailure, InterruptedException {
            String path = repositoryPath(input.owner, input.repository) + "/issues/" + input.issueNumber;
            String state = trim(input.state);
            String reason = trim(input.stateReason);
            if (input.issueNumber <= 0 || !isStateReason(state, reason)) throw RequestFailure.invalidInput();
            ObjectNode body = GitHubClient.JSON.createObjectNode().put("state", state);
            if (!reason.isEmpty()) body.put("state_reason", reason);
            Response response = update(client, call, "PATCH", path, body);
            Receipt receipt = response.receipt();
            GitHubJson fields = new GitHubJson(receipt);
            JsonNode document = response.tryJson();
            if (!document.isObject()) throw invalidAnswer();
            Issue updated;
            String reportedState;
            try {
                updated = GitHubRepositoryQueries.issue(fields, document, 1);
                reportedState = fields.text(document, "state");
                JsonNode pullRequest = document.path("pull_request");
                if (!pullRequest.isMissingNode() && !pullRequest.isNull()) fields.object(pullRequest);
            } catch (RequestFailure malformed) {
                throw invalidAnswer();
            }
            Rfc3339NanoTimestamp time = updated.updatedAt;
            if (updated.number != input.issueNumber || !state.equals(reportedState) || time == null || time.isZero()
                    || updated.nodeId.getBytes(StandardCharsets.UTF_8).length > 128) throw invalidAnswer();
            UpdatedIssueState value = new UpdatedIssueState(updated.number, updated.url, reportedState,
                    bounded(updated.stateReason, 32), time);
            return MutationAttempt.branch("updated", value, receipt.toBuilder().providerObjectId(updated.nodeId).build());
        }
    }

    private static final class ReplaceIssueLabels extends IssueUpdate<ReplaceIssueLabelsInput, ReplacedIssueLabels> {
        ReplaceIssueLabels(GitHubClient client) {
            super(client, "replaceIssueLabels");
        }

        @Override ReplacedIssueLabels requested(ReplaceIssueLabelsInput input) {
            return new ReplacedIssueLabels(input == null ? 0 : Math.max(0, input.issueNumber), null, "");
        }

        @Override MutationAttempt<ReplacedIssueLabels> write(Call call, ReplaceIssueLabelsInput input)
                throws RequestFailure, InterruptedException {
            String issuePath = repositoryPath(input.owner, input.repository) + "/issues/" + input.issueNumber;
            if (input.issueNumber <= 0) throw RequestFailure.invalidInput();
            ObjectNode body = GitHubClient.JSON.createObjectNode().set("labels", labelNames(input.labels));
            Response response = update(client, call, "PUT", issuePath + "/labels", body);
            JsonNode document = response.tryJson();
            if (!document.isArray() || document.size() > 100) throw invalidAnswer();
            List<String> labels;
            try {
                labels = GitHubRepositoryQueries.projectedNames(new GitHubJson(response.receipt()), document, "name", 256);
            } catch (RequestFailure malformed) {
                throw invalidAnswer();
            }
            String webUrl = issueWebUrl(client.config.baseUrl, issuePath.substring("/repos".length()));
            return MutationAttempt.branch("replaced", new ReplacedIssueLabels(input.issueNumber, labels, webUrl), response.receipt());
        }
    }
}
