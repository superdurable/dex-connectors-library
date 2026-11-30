// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oceanbase;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;
import java.util.function.Supplier;

final class ListInstancesOperation implements Query<ListInstancesInput, ListInstancesOutput> {
    private final OceanBaseClient client;
    private final Supplier<Instant> clock;
    private final Supplier<byte[]> nonce;
    private final QueryDefinition definition =
            OceanBaseClient.definition("listInstances", QueryDefinition.class);

    ListInstancesOperation(
            OceanBaseClient client, Supplier<Instant> clock, Supplier<byte[]> nonce) {
        this.client = client;
        this.clock = clock;
        this.nonce = nonce;
        definition.validate();
    }

    public QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<ListInstancesOutput> invoke(Call call, ListInstancesInput input)
            throws InterruptedException {
        long page = input == null || input.pageNumber == 0 ? 1 : input.pageNumber,
                size = input == null || input.pageSize == 0 ? 10 : input.pageSize;
        if (page < 1 || size < 1 || size > 100)
            return failed("defect", FailureKind.VALIDATION, "invalid page selection");
        OceanBaseClient.Credentials keys;
        try {
            keys = client.credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            keys = null;
        }
        if (keys == null
                || !valid(keys.accessKeyId.reveal())
                || !valid(keys.accessKeySecret.reveal())
                || !keys.projectId.reveal().matches("[A-Za-z0-9_-]{1,128}"))
            return failed("defect", FailureKind.AUTHENTICATION, "invalid credentials");
        byte[] id = randomBytes();
        if (id == null) return failed("defect", FailureKind.AVAILABILITY, "request ID unavailable");
        id[6] = (byte) ((id[6] & 15) | 64);
        id[8] = (byte) ((id[8] & 63) | 128);
        java.nio.ByteBuffer buf = java.nio.ByteBuffer.wrap(id);
        String path =
                "/api/v2/instances?pageNumber="
                        + page
                        + "&pageSize="
                        + size
                        + "&requestId="
                        + new UUID(buf.getLong(), buf.getLong());
        String url = client.baseUrl + path;
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder("GET", url)
                        .header("Accept", "application/json")
                        .header("X-Ob-Project-Id", keys.projectId.reveal());
        try {
            DigestChallenge challenge;
            try (ProviderHttpResponse first = client.transport.send(request.build())) {
                if (first.getStatusCode() != 401) return classify(first, page, size, keys);
                challenge = DigestChallenge.parse(first.getHeaders().first("WWW-Authenticate"));
            }
            if (challenge == null)
                return failed(
                        "providerRejected",
                        FailureKind.AUTHENTICATION,
                        "unsupported Digest challenge");
            byte[] bytes = randomBytes();
            if (bytes == null)
                return failed("defect", FailureKind.AVAILABILITY, "Digest nonce unavailable");
            java.net.URI uri = java.net.URI.create(url);
            String auth =
                    challenge.authorization(
                            keys.accessKeyId.reveal(),
                            keys.accessKeySecret.reveal(),
                            uri.getRawPath() + "?" + uri.getRawQuery(),
                            bytes);
            try (ProviderHttpResponse second =
                    client.transport.send(request.header("Authorization", auth).build())) {
                return classify(second, page, size, keys);
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, "provider request interrupted", Duration.ZERO);
        }
    }

    private byte[] randomBytes() {
        byte[] b = nonce.get();
        return b != null && b.length == 16 ? b : null;
    }

    private static boolean valid(String value) {
        return value != null
                && !value.isEmpty()
                && value.length() <= 512
                && value.chars().allMatch(c -> c > 32 && c < 127);
    }

    private QueryAttempt<ListInstancesOutput> classify(
            ProviderHttpResponse response, long page, long size, OceanBaseClient.Credentials keys)
            throws IOException {
        int status = response.getStatusCode();
        if (status == 429 || status == 408 || status >= 500)
            return retry(
                    status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                    "provider temporarily unavailable",
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), clock.get()));
        if (status != 200)
            return failed(
                    "providerRejected",
                    status == 401
                            ? FailureKind.AUTHENTICATION
                            : status == 403
                                    ? FailureKind.AUTHORIZATION
                                    : FailureKind.PROVIDER_REJECTION,
                    "provider rejected the request");
        byte[] body;
        try {
            body = response.readBoundedBody(client.byteLimit);
        } catch (BodyTooLargeException tooLarge) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "response exceeded configured limit");
        }
        try {
            CatalogPage data = CatalogPage.parse(body);
            if (!data.success())
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "provider rejected the instance query");
            return QueryAttempt.branch("listed", data.decode(page, size, keys), Receipt.empty());
        } catch (IOException | IllegalArgumentException | ArithmeticException invalid) {
            return failed("invalidResponse", FailureKind.PROTOCOL, "invalid catalog page");
        }
    }

    private QueryAttempt<ListInstancesOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListInstancesOutput(Collections.emptyList(), 0, 0, 0),
                Receipt.empty(),
                new Failure(kind, "oceanbase", "listInstances", message));
    }

    private QueryAttempt<ListInstancesOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "oceanbase", "listInstances", message), delay);
    }
}
