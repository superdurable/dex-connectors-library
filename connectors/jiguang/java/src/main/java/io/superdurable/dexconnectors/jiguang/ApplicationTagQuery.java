// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jiguang;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class ApplicationTagQuery implements Query<ListApplicationTagsInput, ApplicationTags> {
    private final JiguangClient client;
    private final QueryDefinition definition;

    ApplicationTagQuery(JiguangClient client) {
        this.client = client;
        definition = JiguangClient.definition("listApplicationTags", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<ApplicationTags> invoke(Call call, ListApplicationTagsInput input)
            throws InterruptedException {
        String path = "/v3/tags/";
        try (ProviderHttpResponse response = client.send(call, path)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429 && delay.isZero()) {
                String reset = response.getHeaders().first("X-Rate-Limit-Reset");
                if (reset != null && reset.matches("[+]?[0-9]+")) {
                    try {
                        long seconds = Long.parseLong(reset);
                        if (seconds > 0 && seconds <= 3600) delay = Duration.ofSeconds(seconds);
                    } catch (NumberFormatException ignored) {
                        /* An overflowing reset header supplies no delay. */
                    }
                }
            }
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
                        FailureKind.PROVIDER_REJECTION,
                        "JPush rejected the request");
            try {
                JsonNode wire =
                        JiguangClient.JSON.readTree(
                                StandardCharsets.UTF_8
                                        .newDecoder()
                                        .decode(ByteBuffer.wrap(body))
                                        .toString());
                if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
                JsonNode tags = field(wire, "tags");
                List<String> names = new ArrayList<>();
                if (!tags.isNull()) {
                    if (!tags.isArray() || tags.size() > 1000) throw new IllegalArgumentException();
                    for (JsonNode tag : tags) {
                        if (!tag.isTextual()
                                || tag.textValue().isEmpty()
                                || tag.textValue().getBytes(StandardCharsets.UTF_8).length > 40)
                            throw new IllegalArgumentException();
                        names.add(tag.textValue());
                    }
                }
                ApplicationTags output = new ApplicationTags(names);
                return QueryAttempt.branch("listed", output, Receipt.empty(), null);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (JiguangClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
    }

    private QueryAttempt<ApplicationTags> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ApplicationTags(Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "jiguang", "listApplicationTags", message));
    }

    private QueryAttempt<ApplicationTags> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "jiguang", "listApplicationTags", "Jiguang request failed"),
                delay);
    }

    private static JsonNode field(JsonNode wire, String key) {
        JsonNode result = null;
        Iterator<Map.Entry<String, JsonNode>> fields = wire.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> entry = fields.next();
            if (entry.getKey().equalsIgnoreCase(key)) result = entry.getValue();
        }
        if (result == null) throw new IllegalArgumentException();
        return result;
    }
}
