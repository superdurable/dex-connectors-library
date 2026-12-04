// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.github.GitHubClient.RequestFailure;
import io.superdurable.dexconnectors.github.GitHubClient.Response;
import io.superdurable.dexconnectors.github.GitHubClient.Session;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.io.UnsupportedEncodingException;
import java.net.URI;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import static io.superdurable.dexconnectors.github.GitHubJson.bounded;
import static io.superdurable.dexconnectors.github.GitHubJson.safeUrl;
import static io.superdurable.dexconnectors.github.GitHubJson.trim;

final class GitHubQueries {
    private static final Pattern LOGIN = Pattern.compile("[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?");
    private static final Pattern REPOSITORY = Pattern.compile("[A-Za-z0-9._-]{1,100}");
    private static final Pattern ADDRESS = Pattern.compile(
            "[^\\s\\p{Cc}()<>@,;:\\\\\"\\[\\].]+(?:\\.[^\\s\\p{Cc}()<>@,;:\\\\\"\\[\\].]+)*"
                    + "@(?:[^\\s\\p{Cc}()<>@,;:\\\\\"\\[\\].]+(?:\\.[^\\s\\p{Cc}()<>@,;:\\\\\"\\[\\].]+)*|\\[[0-9a-f:.]+\\])",
            Pattern.UNICODE_CHARACTER_CLASS);
    private static final Pattern PAGE_LINK = Pattern.compile("<([^>]*)>\\s*;\\s*rel=\"([^\"]*)\"");

    private GitHubQueries() {}

    static Query<GetAuthenticatedProfileInput, AuthenticatedProfile> getAuthenticatedProfile(GitHubClient client) {
        AuthenticatedProfile empty = new AuthenticatedProfile("", "", "", "", "", "", "", "",
                "", "", "", 0, 0, 0, null, null);
        return operation("getAuthenticatedProfile", empty, (call, input) -> readProfile(client, call));
    }

    static Query<ListPublicRepositoriesInput, PublicRepositories> listPublicRepositories(GitHubClient client) {
        return operation("listPublicRepositories", new PublicRepositories(null, false),
                (call, input) -> readRepositories(client, call, input));
    }

    static Query<ListReleasesInput, ReleasePage> listReleases(GitHubClient client) {
        return operation("listReleases", new ReleasePage(null, 0), (call, input) -> readReleases(client, call, input));
    }

    private static QueryAttempt<AuthenticatedProfile> readProfile(GitHubClient client, Call call)
            throws RequestFailure, InterruptedException {
        Session session = client.open(call);
        Response profile = session.get("/user", Collections.emptyMap());
        Receipt profileReceipt = profile.receipt();
        client.classify(profile, profileReceipt);
        profile.requirePublicScopes(profileReceipt);
        AuthenticatedProfile user = profile(profile.tryJson(), profileReceipt);
        Response emails = session.get("/user/emails", query("per_page", "100"));
        Receipt receipt = emails.receipt().toBuilder()
                .putMetadata("profileRequestId", profile.requestId).putMetadata("emailRequestId", emails.requestId).build();
        client.classify(emails, receipt);
        emails.requirePublicScopes(receipt);
        GitHubJson fields = new GitHubJson(receipt);
        String verified = "";
        for (JsonNode row : fields.rows(emails.tryJson(), true)) {
            JsonNode email = fields.object(row);
            String candidate = trim(fields.text(email, "email")).toLowerCase(Locale.ROOT);
            boolean primary = fields.bool(email, "primary");
            boolean isVerified = fields.bool(email, "verified");
            if (verified.isEmpty() && primary && isVerified && candidate.getBytes(StandardCharsets.UTF_8).length <= 320
                    && ADDRESS.matcher(candidate).matches()) verified = candidate;
        }
        if (verified.isEmpty()) throw new RequestFailure("verifiedEmailRequired", FailureKind.AUTHENTICATION, receipt);
        return QueryAttempt.branch("profileLoaded", new AuthenticatedProfile(user.subject, user.login, user.name,
                verified, user.avatarUrl, user.profileUrl, user.company, user.blogUrl, user.location,
                user.bio, user.twitterUsername, user.publicRepos, user.followers, user.following,
                user.createdAt, user.updatedAt), receipt, null);
    }

    private static AuthenticatedProfile profile(JsonNode record, Receipt receipt) throws RequestFailure {
        GitHubJson fields = new GitHubJson(receipt);
        JsonNode row = fields.object(record);
        long id = fields.integer(row, "id");
        String login = bounded(fields.text(row, "login"), 100);
        if (id <= 0 || login.isEmpty()) throw RequestFailure.malformed(receipt);
        return new AuthenticatedProfile(Long.toString(id), login, bounded(fields.text(row, "name"), 256), "",
                safeUrl(fields.text(row, "avatar_url")), safeUrl(fields.text(row, "html_url")),
                bounded(fields.text(row, "company"), 256), safeUrl(fields.text(row, "blog")),
                bounded(fields.text(row, "location"), 256), bounded(fields.text(row, "bio"), 1024),
                bounded(fields.text(row, "twitter_username"), 100), Math.max(0, fields.integer(row, "public_repos")),
                Math.max(0, fields.integer(row, "followers")), Math.max(0, fields.integer(row, "following")),
                fields.timestamp(row, "created_at", false), fields.timestamp(row, "updated_at", false));
    }

    private static QueryAttempt<PublicRepositories> readRepositories(GitHubClient client, Call call,
            ListPublicRepositoriesInput input) throws RequestFailure, InterruptedException {
        String login = trim(input.login);
        long limit = input.limit == 0 ? client.config.defaultRepositoryLimit : input.limit;
        if (!LOGIN.matcher(login).matches() || limit < 1 || limit > client.config.maxRepositories)
            throw RequestFailure.invalidInput();
        Session session = client.open(call);
        Map<Long, Repository> unique = new LinkedHashMap<>();
        long page = 1;
        boolean truncated = false;
        Receipt receipt;
        while (true) {
            Response response = session.get("/users/" + login + "/repos",
                    query("type", "owner", "sort", "pushed", "direction", "desc", "per_page", "100", "page", Long.toString(page)));
            receipt = response.receipt().toBuilder().putMetadata("pagesRead", Long.toString(page)).build();
            client.classify(response, receipt);
            response.requirePublicScopes(receipt);
            GitHubJson fields = new GitHubJson(receipt);
            JsonNode document = response.tryJson();
            for (JsonNode entry : fields.rows(document, true)) {
                JsonNode row = fields.object(entry);
                Repository repository = repository(row, fields);
                String visibility = fields.text(row, "visibility");
                boolean isPrivate = fields.bool(row, "private");
                if (repository.id <= 0 || isPrivate ||
                        (!visibility.isEmpty() && !"public".equals(visibility)) || unique.containsKey(repository.id)) continue;
                if (unique.size() == limit) {
                    truncated = true;
                    continue;
                }
                unique.put(repository.id, repository);
            }
            boolean hasNext = response.header("Link").contains("rel=\"next\"");
            if (unique.size() == limit) {
                truncated |= hasNext;
                break;
            }
            if (!hasNext || document.size() == 0) break;
            if (page == Long.MAX_VALUE) throw RequestFailure.malformed(receipt);
            page++;
        }
        List<Repository> repositories = new ArrayList<>(unique.values());
        repositories.sort(Comparator.comparing(
                (Repository item) -> sortInstant(item.pushedAt), Comparator.nullsLast(Comparator.reverseOrder()))
                .thenComparingLong(item -> item.id));
        return QueryAttempt.branch("repositoriesLoaded", new PublicRepositories(repositories, truncated), receipt, null);
    }

    private static Instant sortInstant(Rfc3339NanoTimestamp timestamp) {
        return timestamp == null ? null : GitHubJson.instant(timestamp);
    }

    private static Repository repository(JsonNode row, GitHubJson fields) throws RequestFailure {
        return new Repository(fields.integer(row, "id"), bounded(fields.text(row, "name"), 256),
                bounded(fields.text(row, "full_name"), 512), bounded(fields.text(row, "description"), 1024),
                safeUrl(fields.text(row, "html_url")), safeUrl(fields.text(row, "homepage")), bounded(fields.text(row, "language"), 128),
                fields.strings(row.path("topics"), 100, 64), fields.bool(row, "fork"), fields.bool(row, "archived"),
                fields.bool(row, "disabled"), Math.max(0, fields.integer(row, "stargazers_count")),
                Math.max(0, fields.integer(row, "forks_count")), Math.max(0, fields.integer(row, "open_issues_count")),
                fields.timestamp(row, "created_at", false), fields.timestamp(row, "updated_at", false),
                fields.timestamp(row, "pushed_at", false));
    }

    private static QueryAttempt<ReleasePage> readReleases(GitHubClient client, Call call, ListReleasesInput input)
            throws RequestFailure, InterruptedException {
        String path = repositoryPath(input.owner, input.repository) + "/releases";
        long page = input.page == 0 ? 1 : input.page;
        long size = input.pageSize == 0 ? 30 : input.pageSize;
        long bodyLimit = input.maxBodyCharacters == 0 ? 4000 : input.maxBodyCharacters;
        if (page < 1 || size < 1 || size > 100 || bodyLimit < 1 || bodyLimit > 16384)
            throw RequestFailure.invalidInput();
        Response response = client.open(call).get(path, query("page", Long.toString(page), "per_page", Long.toString(size)));
        Receipt receipt = response.receipt();
        client.classify(response, receipt);
        response.requirePublicScopes(receipt);
        GitHubJson fields = new GitHubJson(receipt);
        JsonNode document = response.tryJson();
        if (document.size() > size) throw RequestFailure.malformed(receipt);
        List<Release> releases = new ArrayList<>();
        for (JsonNode record : fields.rows(document, false)) {
            JsonNode row = fields.object(record);
            String tag = fields.text(row, "tag_name");
            long id = fields.integer(row, "id");
            Rfc3339NanoTimestamp created = fields.timestamp(row, "created_at", true);
            Rfc3339NanoTimestamp published = fields.timestamp(row, "published_at", true);
            boolean draft = fields.bool(row, "draft");
            if (id <= 0 || tag.isEmpty() || tag.getBytes(StandardCharsets.UTF_8).length > 255
                    || tag.codePoints().anyMatch(c -> Character.isISOControl(c) || Character.isSpaceChar(c) || Character.isWhitespace(c))
                    || created == null || created.isZero() || !draft && (published == null || published.isZero()))
                throw RequestFailure.malformed(receipt);
            String body = fields.text(row, "body");
            boolean truncated = body.codePointCount(0, body.length()) > bodyLimit;
            if (truncated) body = body.substring(0, body.offsetByCodePoints(0, (int) bodyLimit));
            releases.add(new Release(id, tag, bounded(fields.text(row, "name"), 1024),
                    safeUrl(fields.text(row, "html_url")), body, truncated, draft, fields.bool(row, "prerelease"), created, published));
        }
        return QueryAttempt.branch("listed", new ReleasePage(releases, nextPage(response, page, receipt)), receipt, null);
    }

    static boolean isLogin(String token) {
        return LOGIN.matcher(token).matches();
    }

    static String repositoryPath(String owner, String repository) throws RequestFailure {
        String login = trim(owner);
        String name = trim(repository);
        if (!LOGIN.matcher(login).matches() || !REPOSITORY.matcher(name).matches() || ".".equals(name) || "..".equals(name))
            throw RequestFailure.invalidInput();
        return "/repos/" + login + "/" + name;
    }

    static long nextPage(Response response, long page, Receipt receipt) throws RequestFailure {
        long next = relationPage(response, "next", receipt);
        if (next != 0 && next <= page) throw RequestFailure.malformed(receipt);
        return next;
    }

    static long relationPage(Response response, String name, Receipt receipt) throws RequestFailure {
        for (String header : response.headers.all("Link")) {
            Matcher links = PAGE_LINK.matcher(header);
            while (links.find()) {
                boolean matched = false;
                for (String relation : links.group(2).split("\\s+")) matched |= name.equalsIgnoreCase(relation);
                if (!matched) continue;
                try {
                    String query = URI.create(links.group(1)).getRawQuery();
                    if (query != null) {
                        for (String pair : query.split("&")) {
                            String[] values = pair.split("=", 2);
                            if (values.length == 2 && "page".equals(URLDecoder.decode(values[0], "UTF-8"))) {
                                long number = Long.parseLong(URLDecoder.decode(values[1], "UTF-8"));
                                if (number > 0) return number;
                                break;
                            }
                        }
                    }
                } catch (IllegalArgumentException invalid) {
                    throw RequestFailure.malformed(receipt);
                } catch (UnsupportedEncodingException impossible) {
                    throw new AssertionError(impossible);
                }
                throw RequestFailure.malformed(receipt);
            }
        }
        return 0;
    }

    static Map<String, List<String>> query(String... pairs) {
        Map<String, List<String>> query = new LinkedHashMap<>();
        for (int index = 0; index < pairs.length; index += 2)
            query.put(pairs[index], Collections.singletonList(pairs[index + 1]));
        return query;
    }

    static <I, O> Query<I, O> operation(String name, O empty, Reader<I, O> reader) {
        return new GitHubQuery<>(name, empty, reader);
    }

    interface Reader<I, O> {
        QueryAttempt<O> read(Call call, I input) throws RequestFailure, InterruptedException;
    }

    private static final class GitHubQuery<I, O> implements Query<I, O> {
        private final QueryDefinition definition;
        private final String name;
        private final O empty;
        private final Reader<I, O> reader;

        GitHubQuery(String name, O empty, Reader<I, O> reader) {
            this.definition = GitHubClient.definition(name);
            this.name = name;
            this.empty = empty;
            this.reader = reader;
        }

        @Override public QueryDefinition definition() { return definition; }

        @Override public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
            try {
                if (input == null) throw RequestFailure.invalidInput();
                return reader.read(call, input);
            } catch (RequestFailure failure) {
                Failure reason = new Failure(failure.kind, GitHubClient.ID, name, "GitHub query did not complete");
                if (failure.branch.isEmpty()) return QueryAttempt.retry(reason, failure.delay);
                return QueryAttempt.branch(failure.branch, empty, failure.receipt, reason);
            }
        }
    }
}
