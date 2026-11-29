// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shixiseng;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class ListIndustriesQuery implements Query<ListIndustriesInput, ListIndustriesOutput> {
    private final ShixisengClient client;
    private static final ListIndustriesOutput EMPTY =
            new ListIndustriesOutput(Collections.emptyList());
    private final QueryDefinition definition =
            ShixisengClient.definition("listIndustries", QueryDefinition.class);

    ListIndustriesQuery(ShixisengClient client) {
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<ListIndustriesOutput> invoke(Call call, ListIndustriesInput input)
            throws InterruptedException {
        try {
            ShixisengCredentials credentials = client.resolveCredentials(call);
            ProviderHttpRequest request = client.signedRequest(credentials);
            try (ProviderHttpResponse response = client.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500) {
                    Duration delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    return status == 429
                            ? retry(
                                    FailureKind.RATE_LIMIT,
                                    "Shixiseng rate limited the request",
                                    delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "Shixiseng industry service is temporarily unavailable",
                                    delay);
                }
                if (status != 200)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Shixiseng rejected the industry request");
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Shixiseng response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "Shixiseng response was interrupted",
                            Duration.ZERO);
                }
                try {
                    JsonNode root =
                            ShixisengClient.JSON.readTree(
                                    new String(body, java.nio.charset.StandardCharsets.UTF_8));
                    return decode(
                            root,
                            credentials,
                            request,
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now()));
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Shixiseng returned invalid industry data");
                }
            }
        } catch (ShixisengClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(
                    FailureKind.AVAILABILITY, "Shixiseng industry request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<ListIndustriesOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "shixiseng", "listIndustries", message));
    }

    private QueryAttempt<ListIndustriesOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "shixiseng", "listIndustries", message), delay);
    }

    private QueryAttempt<ListIndustriesOutput> decode(
            JsonNode root,
            ShixisengCredentials credentials,
            ProviderHttpRequest request,
            Duration retryAfter)
            throws IOException {
        JsonNode code = field(root, "code");
        if (code == null || !code.isIntegralNumber() || !code.canConvertToLong())
            throw new IOException("invalid response code");
        if (code.longValue() == 300)
            return retry(
                    FailureKind.AVAILABILITY, "Shixiseng reported an internal failure", retryAfter);
        if (code.longValue() != 100)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Shixiseng rejected the industry request");
        JsonNode labels = field(field(root, "msg"), "industry_list");
        if (labels == null || !labels.isArray() || labels.isEmpty() || labels.size() > 256)
            throw new IOException("invalid industry list");
        List<String> names = new ArrayList<>();
        List<String> privateValues =
                Arrays.asList(
                        credentials.appID.reveal(),
                        credentials.appSecret.reveal(),
                        request.getHeaders().get("Authorization"),
                        request.getUrl().substring(request.getUrl().indexOf("?sign=") + 6));
        for (JsonNode label : labels) {
            if (!label.isTextual()) throw new IOException("invalid label");
            String name = label.textValue();
            if (name.isEmpty()
                    || name.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 256
                    || ShixisengClient.isSpace(name.codePointAt(0))
                    || ShixisengClient.isSpace(name.codePointBefore(name.length()))
                    || privateValues.stream().anyMatch(name::contains))
                throw new IOException("invalid label");
            names.add(name);
        }
        return QueryAttempt.branch("found", new ListIndustriesOutput(names), Receipt.empty());
    }

    private static JsonNode field(JsonNode fields, String name) {
        if (fields == null || !fields.isObject()) return null;
        JsonNode value = null;
        Iterator<Map.Entry<String, JsonNode>> entries = fields.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> entry = entries.next();
            if (entry.getKey().equalsIgnoreCase(name)) value = entry.getValue();
        }
        return value;
    }
}
