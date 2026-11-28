// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.Duration;
import java.util.*;

abstract class NewsQueries<I, O> implements Query<I, O> {
    private final NewsAPIClient client;
    private final String operation;
    private final String success;
    private final O empty;
    private final QueryDefinition definition;

    NewsQueries(NewsAPIClient client, String operation, String success, O empty) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        this.empty = empty;
        definition = NewsAPIClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    abstract String path(I input);

    abstract O decode(JsonNode page, I input);

    @Override
    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        if (input == null) return failed("defect", FailureKind.VALIDATION, "Missing NewsAPI input");
        String path;
        try {
            path = path(input);
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, "Invalid NewsAPI filters");
        }
        try (ProviderHttpResponse response = client.send(call, path)) {
            if (response.getStatusCode() != 200) return classify(response);
            byte[] body = response.readBoundedBody(client.byteLimit());
            try {
                return QueryAttempt.branch(
                        success, decode(NewsAPIClient.JSON.readTree(body), input), Receipt.empty());
            } catch (IOException | IllegalArgumentException invalid) {
                return failed(
                        "invalidResponse", FailureKind.PROTOCOL, "Malformed NewsAPI response");
            }
        } catch (NewsAPIClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "NewsAPI credential unavailable");
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "NewsAPI response exceeded limit");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<O> classify(ProviderHttpResponse response) {
        List<String> codes;
        try {
            codes =
                    ProviderHttp.readErrorTokens(
                            response.readBoundedBody(ProviderHttp.MAX_ERROR_BODY_BYTES),
                            Collections.singletonList("/code"));
        } catch (IOException unreadable) {
            codes = Collections.emptyList();
        }
        String code = codes.size() == 1 ? codes.get(0) : "";
        int status = response.getStatusCode();
        FailureKind kind;
        if ("apiKeyExhausted".equals(code)) kind = FailureKind.QUOTA_EXHAUSTED;
        else if (status == 429)
            return retry(FailureKind.RATE_LIMIT, NewsAPIClient.retryDelay(response));
        else if (status == 408 || status >= 500)
            return retry(FailureKind.AVAILABILITY, NewsAPIClient.retryDelay(response));
        else if (status == 401
                || Arrays.asList("apiKeyDisabled", "apiKeyInvalid", "apiKeyMissing").contains(code))
            kind = FailureKind.AUTHENTICATION;
        else if (status == 426) kind = FailureKind.AUTHORIZATION;
        else if (Arrays.asList(
                        "parameterInvalid",
                        "parametersMissing",
                        "sourcesTooMany",
                        "sourceDoesNotExist")
                .contains(code)) kind = FailureKind.VALIDATION;
        else kind = FailureKind.PROVIDER_REJECTION;
        return failed("providerRejected", kind, "NewsAPI rejected the request");
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, empty, Receipt.empty(), new Failure(kind, "newsapi", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "newsapi", operation, "NewsAPI request temporarily unavailable"),
                delay);
    }

    static final class SearchArticles extends NewsQueries<SearchArticlesInput, ArticlePage> {
        SearchArticles(NewsAPIClient client) {
            super(client, "searchArticles", "searched", new ArticlePage(0, null, 0, false));
        }

        String path(SearchArticlesInput input) {
            return NewsFilters.search(input);
        }

        ArticlePage decode(JsonNode page, SearchArticlesInput input) {
            return NewsPages.articles(page, input.page, input.pageSize == 0 ? 100 : input.pageSize);
        }
    }

    static final class GetTopHeadlines extends NewsQueries<GetTopHeadlinesInput, ArticlePage> {
        GetTopHeadlines(NewsAPIClient client) {
            super(client, "getTopHeadlines", "found", new ArticlePage(0, null, 0, false));
        }

        String path(GetTopHeadlinesInput input) {
            return NewsFilters.headlines(input);
        }

        ArticlePage decode(JsonNode page, GetTopHeadlinesInput input) {
            return NewsPages.articles(page, input.page, input.pageSize == 0 ? 20 : input.pageSize);
        }
    }

    static final class ListSources extends NewsQueries<ListSourcesInput, SourcesPage> {
        ListSources(NewsAPIClient client) {
            super(client, "listSources", "listed", new SourcesPage(null));
        }

        String path(ListSourcesInput input) {
            return NewsFilters.sources(input);
        }

        SourcesPage decode(JsonNode page, ListSourcesInput input) {
            return NewsPages.sources(page);
        }
    }
}
