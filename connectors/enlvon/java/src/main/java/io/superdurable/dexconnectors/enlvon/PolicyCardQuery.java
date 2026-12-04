// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.enlvon;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class PolicyCardQuery implements Query<SearchPoliciesInput, SearchPoliciesOutput> {
    private final EnlvonClient client;
    private final QueryDefinition definition;

    PolicyCardQuery(EnlvonClient client) {
        this.client = client;
        definition = EnlvonClient.definition("searchPolicies", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<SearchPoliciesOutput> invoke(Call call, SearchPoliciesInput input)
            throws InterruptedException {
        if (input == null
                || input.query == null
                || input.query.isEmpty()
                || !StandardCharsets.UTF_8.newEncoder().canEncode(input.query)
                || input.query.getBytes(StandardCharsets.UTF_8).length > 1024
                || input.topK < 0
                || input.topK > 50)
            return failed("defect", FailureKind.VALIDATION, "Invalid policy query or result limit");
        String token;
        try {
            token = client.token(call);
        } catch (EnlvonClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "Enlvon API key unavailable");
        }
        try (ProviderHttpResponse response = client.lookup(input, token)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Response exceeded configured limit");
            }
            if (status != 200)
                return failed(
                        "providerRejected",
                        status == 401 || status == 403
                                ? FailureKind.AUTHENTICATION
                                : FailureKind.PROVIDER_REJECTION,
                        "Enlvon rejected the search");
            try {
                JsonNode wire =
                        EnlvonClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                return classify(wire, token);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<SearchPoliciesOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new SearchPoliciesOutput(Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "enlvon", "searchPolicies", message));
    }

    private QueryAttempt<SearchPoliciesOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "enlvon", "searchPolicies", "Enlvon request failed"), delay);
    }

    private QueryAttempt<SearchPoliciesOutput> classify(JsonNode wire, String token) {
        JsonNode count = field(wire, "count"), rows = field(wire, "results");
        if (!count.isIntegralNumber()
                || !count.canConvertToLong()
                || !rows.isArray()
                || rows.size() > 50
                || count.longValue() != rows.size()) throw new IllegalArgumentException();
        List<PolicyCard> policies = new ArrayList<>();
        for (JsonNode item : rows) {
            String title = text(item, "标题"),
                    date = text(item, "日期"),
                    source = text(item, "来源"),
                    url = text(item, "原文链接");
            if (title.isEmpty()
                    || title.getBytes(StandardCharsets.UTF_8).length > 2048
                    || date.getBytes(StandardCharsets.UTF_8).length > 128
                    || source.getBytes(StandardCharsets.UTF_8).length > 128
                    || url.getBytes(StandardCharsets.UTF_8).length > 4096)
                throw new IllegalArgumentException();
            if (title.contains(token)
                    || date.contains(token)
                    || source.contains(token)
                    || url.contains(token))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Provider returned the connection credential");
            policies.add(new PolicyCard(title, date, source, url));
        }
        return QueryAttempt.branch(
                "found", new SearchPoliciesOutput(policies), Receipt.empty(), null);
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
