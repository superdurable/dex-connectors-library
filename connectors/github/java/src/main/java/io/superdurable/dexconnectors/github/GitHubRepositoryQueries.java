// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.github.GitHubClient.RequestFailure;
import io.superdurable.dexconnectors.github.GitHubClient.Response;
import io.superdurable.dexconnectors.github.GitHubClient.Session;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;
import static io.superdurable.dexconnectors.github.GitHubJson.bounded;
import static io.superdurable.dexconnectors.github.GitHubJson.safeUrl;
import static io.superdurable.dexconnectors.github.GitHubJson.trim;
import static io.superdurable.dexconnectors.github.GitHubQueries.isLogin;
import static io.superdurable.dexconnectors.github.GitHubQueries.nextPage;
import static io.superdurable.dexconnectors.github.GitHubQueries.operation;
import static io.superdurable.dexconnectors.github.GitHubQueries.query;
import static io.superdurable.dexconnectors.github.GitHubQueries.repositoryPath;

final class GitHubRepositoryQueries {
    private static final Pattern COMMIT_SHA = Pattern.compile("(?:[0-9a-f]{40}|[0-9a-f]{64})");
    private static final int SEARCH_RESULT_LIMIT = 1000;

    private GitHubRepositoryQueries() {}

    static Query<ListMergedPullRequestsInput, MergedPullRequestPage> listMergedPullRequests(GitHubClient client) {
        return operation("listMergedPullRequests", new MergedPullRequestPage(null, 0, false, 0),
                (call, input) -> readMergedPullRequests(client, call, input));
    }

    static Query<ListPullRequestFilesInput, PullRequestFilePage> listPullRequestFiles(GitHubClient client) {
        return operation("listPullRequestFiles", new PullRequestFilePage(null, 0),
                (call, input) -> readPullRequestFiles(client, call, input));
    }

    static Query<ListCommitsInput, CommitPage> listCommits(GitHubClient client) {
        return operation("listCommits", new CommitPage(null, 0), (call, input) -> readCommits(client, call, input));
    }

    static Query<ListIssuesInput, IssuePage> listIssues(GitHubClient client) {
        return operation("listIssues", new IssuePage(null, 0), (call, input) -> readIssues(client, call, input));
    }

    private static QueryAttempt<MergedPullRequestPage> readMergedPullRequests(GitHubClient client, Call call,
            ListMergedPullRequestsInput input) throws RequestFailure, InterruptedException {
        String repository = repositoryPath(input.owner, input.repository).substring("/repos/".length());
        requireWindow(input.mergedAfter, input.mergedBefore);
        PageRequest page = new PageRequest(input.pageSize, input.page, 30);
        if (page.number > SEARCH_RESULT_LIMIT || (page.number - 1) * page.size >= SEARCH_RESULT_LIMIT)
            throw RequestFailure.invalidInput();
        String search = "repo:" + repository + " is:pr is:merged merged:"
                + providerTime(input.mergedAfter) + ".." + providerTime(input.mergedBefore);
        Response response = client.open(call).get("/search/issues", query("q", search, "sort", "created",
                "order", "desc", "per_page", page.sizeText(), "page", page.numberText()));
        Receipt receipt = requirePublicResponse(client, response);
        GitHubJson fields = new GitHubJson(receipt);
        JsonNode result = fields.object(response.tryJson());
        if (!result.hasNonNull("total_count")) throw RequestFailure.malformed(receipt);
        long count = Math.max(0, fields.integer(result, "total_count"));
        boolean incomplete = fields.bool(result, "incomplete_results");
        List<MergedPullRequest> rows = new ArrayList<>();
        for (JsonNode item : fields.rows(result.path("items"), false)) {
            JsonNode row = fields.object(item);
            long number = fields.integer(row, "number");
            JsonNode pullRequest = fields.object(row.path("pull_request"));
            Rfc3339NanoTimestamp mergedAt = fields.timestamp(pullRequest, "merged_at", true);
            if (number <= 0 || mergedAt == null) throw RequestFailure.malformed(receipt);
            BoundedText body = new BoundedText(fields.text(row, "body"), client.config.maxPullRequestBodyCharacters);
            rows.add(new MergedPullRequest(number, bounded(fields.text(row, "title"), 1024), body.value,
                    body.truncated, safeUrl(fields.text(row, "html_url")), author(fields, row),
                    mergedAt, projectedNames(fields, row.path("labels"), "name", 256)));
        }
        return listed(new MergedPullRequestPage(rows, count, incomplete, nextPage(response, page.number, receipt)), receipt);
    }

    private static QueryAttempt<PullRequestFilePage> readPullRequestFiles(GitHubClient client, Call call,
            ListPullRequestFilesInput input) throws RequestFailure, InterruptedException {
        String path = repositoryPath(input.owner, input.repository) + "/pulls/" + input.number + "/files";
        PageRequest page = new PageRequest(input.pageSize, input.page, 50);
        if (input.number <= 0) throw RequestFailure.invalidInput();
        Response response = client.open(call).get(path, page.parameters());
        Receipt receipt = requirePublicResponse(client, response);
        GitHubJson fields = new GitHubJson(receipt);
        List<PullRequestFile> files = new ArrayList<>();
        for (JsonNode item : fields.rows(response.tryJson(), false)) {
            JsonNode row = fields.object(item);
            String filename = fields.text(row, "filename");
            String previous = fields.text(row, "previous_filename");
            String status = bounded(fields.text(row, "status"), 32);
            if (!validFilename(filename) || !previous.isEmpty() && !validFilename(previous) || status.isEmpty())
                throw RequestFailure.malformed(receipt);
            BoundedText patch = new BoundedText(fields.text(row, "patch"), client.config.maxPatchCharacters);
            files.add(new PullRequestFile(filename, previous, status, Math.max(0, fields.integer(row, "additions")),
                    Math.max(0, fields.integer(row, "deletions")), Math.max(0, fields.integer(row, "changes")),
                    patch.value, patch.truncated));
        }
        return listed(new PullRequestFilePage(files, nextPage(response, page.number, receipt)), receipt);
    }

    private static QueryAttempt<CommitPage> readCommits(GitHubClient client, Call call, ListCommitsInput input)
            throws RequestFailure, InterruptedException {
        String path = repositoryPath(input.owner, input.repository) + "/commits";
        PageRequest page = new PageRequest(input.pageSize, input.page, 30);
        requireWindow(input.since, input.until);
        if (!validQueryText(input.path, 4096, true) || !validQueryText(input.ref, 255, false))
            throw RequestFailure.invalidInput();
        Map<String, List<String>> parameters = page.parameters();
        parameters.put("since", Collections.singletonList(providerTime(input.since)));
        parameters.put("until", Collections.singletonList(providerTime(input.until)));
        if (!input.path.isEmpty()) parameters.put("path", Collections.singletonList(input.path));
        if (!input.ref.isEmpty()) parameters.put("sha", Collections.singletonList(input.ref));
        Response response = client.open(call).get(path, parameters);
        if (response.status == 409) {
            Receipt receipt = response.receipt().toBuilder().putMetadata("repositoryEmpty", "true").build();
            response.requirePublicScopes(response.receipt());
            return listed(new CommitPage(null, 0), receipt);
        }
        Receipt receipt = requirePublicResponse(client, response);
        GitHubJson fields = new GitHubJson(receipt);
        List<CommitSummary> commits = new ArrayList<>();
        for (JsonNode item : fields.rows(response.tryJson(), false)) {
            JsonNode row = fields.object(item);
            String sha = fields.text(row, "sha");
            JsonNode commit = fields.object(row.path("commit"));
            JsonNode author = fields.object(commit.path("author"));
            JsonNode committer = fields.object(commit.path("committer"));
            Rfc3339NanoTimestamp authored = fields.timestamp(author, "date", true);
            Rfc3339NanoTimestamp committed = fields.timestamp(committer, "date", true);
            if (!COMMIT_SHA.matcher(sha).matches() || authored == null || committed == null)
                throw RequestFailure.malformed(receipt);
            BoundedText message = new BoundedText(fields.text(commit, "message"), client.config.maxCommitMessageCharacters);
            fields.text(committer, "name");
            commits.add(new CommitSummary(sha, message.value, message.truncated,
                    bounded(fields.text(fields.object(row.path("author")), "login"), 100),
                    bounded(fields.text(author, "name"), 256), authored, committed,
                    safeUrl(fields.text(row, "html_url"))));
        }
        return listed(new CommitPage(commits, nextPage(response, page.number, receipt)), receipt);
    }

    private static QueryAttempt<IssuePage> readIssues(GitHubClient client, Call call, ListIssuesInput input)
            throws RequestFailure, InterruptedException {
        String path = repositoryPath(input.owner, input.repository) + "/issues";
        PageRequest page = new PageRequest(input.pageSize, input.page, 30);
        long bodyLimit = input.maxBodyCharacters == 0 ? 4000 : input.maxBodyCharacters;
        if (bodyLimit < 1 || bodyLimit > 16384) throw RequestFailure.invalidInput();
        Map<String, List<String>> parameters = issueParameters(input, page);
        Session session = client.open(call);
        Response response = session.get(path, parameters);
        Receipt receipt = response.receipt();
        client.classify(response, receipt);
        session.requireIssueScopes(response, receipt);
        JsonNode document = response.tryJson();
        if (document.size() > page.size) throw RequestFailure.malformed(receipt);
        GitHubJson fields = new GitHubJson(receipt);
        List<Issue> issues = new ArrayList<>();
        for (JsonNode item : fields.rows(document, false)) {
            JsonNode row = fields.object(item);
            Issue issue = issue(fields, row, bodyLimit);
            JsonNode pullRequest = row.path("pull_request");
            if (!pullRequest.isMissingNode() && !pullRequest.isNull()) {
                fields.object(pullRequest);
                continue;
            }
            if (issue.number <= 0 || issue.state.isEmpty() || issue.createdAt == null || issue.updatedAt == null
                    || byteLength(issue.nodeId) > 128) throw RequestFailure.malformed(receipt);
            issues.add(issue);
        }
        return listed(new IssuePage(issues, nextPage(response, page.number, receipt)), receipt);
    }

    private static Map<String, List<String>> issueParameters(ListIssuesInput input, PageRequest page) throws RequestFailure {
        String state = trim(input.state);
        if (state.isEmpty()) state = "open";
        if (!"open".equals(state) && !"closed".equals(state) && !"all".equals(state))
            throw RequestFailure.invalidInput();
        Map<String, List<String>> parameters = query("state", state, "sort", "created", "direction", "desc",
                "per_page", page.sizeText(), "page", page.numberText());
        if (input.labels.size() > 100) throw RequestFailure.invalidInput();
        List<String> labels = new ArrayList<>();
        for (String value : input.labels) {
            if (value == null) throw RequestFailure.invalidInput();
            String label = trim(value);
            if (label.isEmpty() || label.indexOf(',') >= 0 || !validQueryText(label, 256, true))
                throw RequestFailure.invalidInput();
            labels.add(label);
        }
        if (!labels.isEmpty()) parameters.put("labels", Collections.singletonList(String.join(",", labels)));
        String creator = trim(input.creator);
        if (!creator.isEmpty()) {
            if (!isLogin(creator)) throw RequestFailure.invalidInput();
            parameters.put("creator", Collections.singletonList(creator));
        }
        if (input.updatedSince != null) {
            if (GitHubJson.instant(input.updatedSince).equals(GitHubJson.instant(Rfc3339NanoTimestamp.ZERO)))
                throw RequestFailure.invalidInput();
            parameters.put("since", Collections.singletonList(providerTime(input.updatedSince)));
        }
        return parameters;
    }

    static Issue issue(GitHubJson fields, JsonNode row, long bodyLimit) throws RequestFailure {
        fields.integer(row, "id");
        String state = bounded(fields.text(row, "state"), 32);
        BoundedText body = new BoundedText(fields.text(row, "body"), bodyLimit);
        return new Issue(fields.integer(row, "number"), fields.text(row, "node_id"),
                bounded(fields.text(row, "title"), 1024), body.value, body.truncated, state,
                bounded(fields.text(row, "state_reason"), 32), safeUrl(fields.text(row, "html_url")),
                author(fields, row), projectedNames(fields, row.path("labels"), "name", 256),
                projectedNames(fields, row.path("assignees"), "login", 100),
                Math.max(0, fields.integer(row, "comments")), fields.timestamp(row, "created_at", true),
                fields.timestamp(row, "updated_at", true), fields.timestamp(row, "closed_at", true));
    }

    static List<String> projectedNames(GitHubJson fields, JsonNode list, String field, int maximumBytes) throws RequestFailure {
        List<String> names = new ArrayList<>();
        if (list.isMissingNode()) return names;
        int count = 0;
        for (JsonNode item : fields.rows(list, true)) {
            String value = bounded(fields.text(fields.object(item), field), maximumBytes);
            if (count++ < 100 && !value.isEmpty()) names.add(value);
        }
        return names;
    }

    private static String author(GitHubJson fields, JsonNode row) throws RequestFailure {
        return bounded(fields.text(fields.object(row.path("user")), "login"), 100);
    }

    private static Receipt requirePublicResponse(GitHubClient client, Response response) throws RequestFailure {
        Receipt receipt = response.receipt();
        client.classify(response, receipt);
        response.requirePublicScopes(receipt);
        return receipt;
    }

    private static <O> QueryAttempt<O> listed(O value, Receipt receipt) {
        return QueryAttempt.branch("listed", value, receipt, null);
    }

    private static void requireWindow(Rfc3339NanoTimestamp start, Rfc3339NanoTimestamp end) throws RequestFailure {
        if (start == null || end == null) throw RequestFailure.invalidInput();
        Instant from = GitHubJson.instant(start);
        Instant to = GitHubJson.instant(end);
        Instant zero = GitHubJson.instant(Rfc3339NanoTimestamp.ZERO);
        if (from.equals(zero) || to.equals(zero) || !from.isBefore(to)) throw RequestFailure.invalidInput();
    }

    private static String providerTime(Rfc3339NanoTimestamp value) {
        return GitHubJson.instant(value).truncatedTo(ChronoUnit.SECONDS).toString();
    }

    private static boolean validFilename(String value) {
        return !value.isEmpty() && byteLength(value) <= 4096 && value.indexOf(0) < 0;
    }

    private static boolean validQueryText(String value, int maximum, boolean spaces) {
        return byteLength(value) <= maximum && value.codePoints().noneMatch(code ->
                Character.isISOControl(code) || code >= 0xd800 && code <= 0xdfff
                        || !spaces && (Character.isWhitespace(code) || Character.isSpaceChar(code)));
    }

    private static int byteLength(String value) {
        return value.getBytes(StandardCharsets.UTF_8).length;
    }

    private static final class PageRequest {
        final long size;
        final long number;

        PageRequest(long size, long number, int defaultSize) throws RequestFailure {
            this.size = size == 0 ? defaultSize : size;
            this.number = number == 0 ? 1 : number;
            if (this.size < 1 || this.size > 100 || this.number < 1) throw RequestFailure.invalidInput();
        }

        String sizeText() { return Long.toString(size); }
        String numberText() { return Long.toString(number); }

        Map<String, List<String>> parameters() {
            return query("per_page", sizeText(), "page", numberText());
        }
    }

    private static final class BoundedText {
        final String value;
        final boolean truncated;

        BoundedText(String value, long maximum) {
            truncated = value.codePointCount(0, value.length()) > maximum;
            this.value = truncated ? value.substring(0, value.offsetByCodePoints(0, (int) maximum)) : value;
        }
    }
}
