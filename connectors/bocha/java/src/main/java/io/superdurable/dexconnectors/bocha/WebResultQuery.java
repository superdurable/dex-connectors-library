// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bocha;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class WebResultQuery implements Query<SearchWebInput, SearchWebOutput> {
    private final BochaClient client;
    private final QueryDefinition definition;

    WebResultQuery(BochaClient client) {
        this.client = client;
        definition = BochaClient.definition("searchWeb", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<SearchWebOutput> invoke(Call call, SearchWebInput input)
            throws InterruptedException {
        if (input == null
                || input.query == null
                || !StandardCharsets.UTF_8.newEncoder().canEncode(input.query)
                || input.query.codePointCount(0, input.query.length()) > 256
                || input.query.codePoints().allMatch(WebResultQuery::isSearchSpace))
            return failed(
                    "defect",
                    FailureKind.VALIDATION,
                    "Expected a nonblank search of at most 256 characters");
        String token;
        try {
            token = client.token(call);
        } catch (BochaClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "Bocha API key unavailable");
        }
        try (ProviderHttpResponse response = client.lookup(input, token)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status != 200)
                return failed(
                        "providerRejected",
                        status == 403
                                ? FailureKind.AUTHORIZATION
                                : status == 401
                                        ? FailureKind.AUTHENTICATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "Bocha rejected the lookup");
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Response exceeded configured limit");
            }
            try {
                JsonNode wire = BochaClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                return classify(wire, token);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<SearchWebOutput> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new SearchWebOutput(Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "bocha", "searchWeb", message));
    }

    private QueryAttempt<SearchWebOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "bocha", "searchWeb", "Bocha request failed"), delay);
    }

    private QueryAttempt<SearchWebOutput> classify(JsonNode wire, String token) {
        JsonNode code = field(wire, "code");
        if (!code.isIntegralNumber() || !code.canConvertToLong())
            throw new IllegalArgumentException();
        JsonNode data = field(wire, "data");
        JsonNode pages = optionalField(data, "webPages");
        JsonNode value = optionalField(pages, "value");
        if (!value.isMissingNode() && !value.isNull() && !value.isArray())
            throw new IllegalArgumentException();
        List<WebResult> results = new ArrayList<>();
        for (JsonNode page : value) {
            String title = text(page, "name"),
                    url = text(page, "url"),
                    snippet = text(page, "snippet");
            if (results.size() < 5) results.add(new WebResult(title, url, snippet));
        }
        if (code.longValue() != 200)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Bocha rejected the search");
        if (!value.isArray() || value.size() > 50) throw new IllegalArgumentException();
        for (WebResult page : results) {
            if (page.title.isEmpty()
                    || page.title.getBytes(StandardCharsets.UTF_8).length > 500
                    || page.snippet.getBytes(StandardCharsets.UTF_8).length > 2000
                    || !validResultURL(page.url)) throw new IllegalArgumentException();
            if (page.title.contains(token)
                    || page.url.contains(token)
                    || page.snippet.contains(token))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Provider returned the connection credential");
        }
        return QueryAttempt.branch("found", new SearchWebOutput(results), Receipt.empty(), null);
    }

    private static boolean isSearchSpace(int c) {
        return c == 0x85 || c == 0x20 || (c >= 9 && c <= 13) || Character.isSpaceChar(c);
    }

    private static boolean validResultURL(String url) {
        try {
            for (int i = 0; i < url.length(); i++) {
                if (url.charAt(i) < 32 || url.charAt(i) == 127) return false;
            }
            int query = url.indexOf('?');
            int fragment = url.indexOf('#');
            String validated = url;
            if (query >= 0 && (fragment < 0 || query < fragment)) {
                // Go treats the query as opaque while validating escapes in the path and fragment.
                validated = url.substring(0, query) + (fragment < 0 ? "" : url.substring(fragment));
            }
            java.net.URI uri = new java.net.URI(validated.replace(" ", "%20"));
            String authority = uri.getRawAuthority();
            return "https".equalsIgnoreCase(uri.getScheme())
                    && authority != null
                    && !authority.contains("@")
                    && !authority.matches(".*%(?!25)[0-7][0-9A-Fa-f].*")
                    && authority.matches("(?:\\[[^\\]]+\\]|[^:]+)(?::[0-9]*)?");
        } catch (java.net.URISyntaxException invalid) {
            return false;
        }
    }

    private static JsonNode optionalField(JsonNode parent, String key) {
        if (parent.isNull() || parent.isMissingNode())
            return com.fasterxml.jackson.databind.node.MissingNode.getInstance();
        return field(parent, key);
    }

    private static String text(JsonNode row, String name) {
        if (row.isNull()) return "";
        JsonNode value = field(row, name);
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException();
        return value.textValue();
    }

    private static JsonNode field(JsonNode wire, String key) {
        JsonNode result = com.fasterxml.jackson.databind.node.MissingNode.getInstance();
        if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
        Iterator<Map.Entry<String, JsonNode>> fields = wire.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> entry = fields.next();
            if (entry.getKey().equalsIgnoreCase(key)) result = entry.getValue();
        }
        return result;
    }
}
