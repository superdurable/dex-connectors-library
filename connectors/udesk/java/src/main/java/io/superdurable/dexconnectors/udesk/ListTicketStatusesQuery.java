// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.udesk;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.*;
import java.util.*;
import java.util.function.Supplier;

final class ListTicketStatusesQuery
        implements Query<ListTicketStatusesInput, ListTicketStatusesOutput> {
    private static final QueryDefinition DEFINITION =
            UdeskClient.definition("listTicketStatuses", QueryDefinition.class);
    private static final ListTicketStatusesOutput EMPTY =
            new ListTicketStatusesOutput(Collections.emptyList());
    private final UdeskClient client;

    private static final SecureRandom RANDOM = new SecureRandom();
    private final Clock clock;
    private final Supplier<byte[]> nonce;

    ListTicketStatusesQuery(UdeskClient client) {
        this(
                client,
                Clock.systemUTC(),
                () -> {
                    byte[] bytes = new byte[16];
                    RANDOM.nextBytes(bytes);
                    return bytes;
                });
    }

    ListTicketStatusesQuery(UdeskClient client, Clock clock, Supplier<byte[]> nonce) {
        this.clock = clock;
        this.nonce = nonce;
        this.client = Objects.requireNonNull(client);
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<ListTicketStatusesOutput> invoke(Call call, ListTicketStatusesInput input)
            throws InterruptedException {
        UdeskClient.Credentials credentials = client.resolve(call);
        if (credentials == null
                || !UdeskClient.validEmail(credentials.adminEmail.reveal())
                || !UdeskClient.validCredential(credentials.apiToken.reveal()))
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid connection credentials");
        byte[] random;
        try {
            random = nonce.get();
        } catch (java.security.ProviderException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
        if (random == null || random.length != 16)
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        String nonceText = hex(random);
        String timestamp = Long.toString(clock.instant().getEpochSecond());
        String email = credentials.adminEmail.reveal();
        String token = credentials.apiToken.reveal();
        MessageDigest sha256;
        try {
            sha256 = MessageDigest.getInstance("SHA-256");
        } catch (NoSuchAlgorithmException missing) {
            throw new IllegalStateException(missing);
        }
        String signature =
                hex(
                        sha256.digest(
                                (email + "&" + token + "&" + timestamp + "&" + nonceText + "&v2")
                                        .getBytes(StandardCharsets.UTF_8)));
        try {
            String filter = input.enabledOnly == null ? "" : "&enable=" + input.enabledOnly;
            String endpoint =
                    client.origin
                            + "/open_api_v1/tickets/status?email="
                            + java.net.URLEncoder.encode(email, "UTF-8")
                                    .replace("*", "%2A")
                                    .replace("%7E", "~")
                            + filter
                            + "&nonce="
                            + nonceText
                            + "&sign="
                            + signature
                            + "&sign_version=v2&timestamp="
                            + timestamp;
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("GET", endpoint)
                            .header("Accept", "application/json")
                            .build();
            try (ProviderHttpResponse response = client.send(request)) {
                QueryAttempt<ListTicketStatusesOutput> retry = httpRetry(response);
                if (retry != null) return retry;
                if (response.getStatusCode() != 200) return rejected(response);
                byte[] body = response.readBoundedBody(client.byteLimit());
                TicketStatusResponse.Envelope envelope;
                try {
                    envelope =
                            TicketStatusResponse.document(body, TicketStatusResponse.Envelope::new);
                } catch (IOException malformed) {
                    return invalid();
                }
                if (envelope.code == null) return invalid();
                if (envelope.code != 1000)
                    return failed(
                            "providerRejected",
                            envelope.code == 2059
                                    ? FailureKind.AUTHENTICATION
                                    : FailureKind.PROVIDER_REJECTION,
                            "Udesk rejected the status query");
                if (envelope.statuses == null) return invalid();
                List<TicketStatus> statuses = new ArrayList<>(envelope.statuses.size());
                for (TicketStatusResponse.ProviderStatus entry : envelope.statuses) {
                    if (entry.id == null
                            || entry.id <= 0
                            || entry.enabled == null
                            || entry.name.isEmpty()
                            || entry.englishName.isEmpty()) return invalid();
                    statuses.add(
                            new TicketStatus(
                                    entry.id,
                                    entry.name,
                                    entry.englishName,
                                    entry.enabled,
                                    entry.color));
                }
                return QueryAttempt.branch(
                        "listed", new ListTicketStatusesOutput(statuses), Receipt.empty());
            }
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Response exceeded configured limit");

        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private static String hex(byte[] bytes) {
        StringBuilder result = new StringBuilder(bytes.length * 2);
        for (byte value : bytes) {
            result.append(Character.forDigit((value & 255) >>> 4, 16))
                    .append(Character.forDigit(value & 15, 16));
        }
        return result.toString();
    }

    private static QueryAttempt<ListTicketStatusesOutput> httpRetry(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        if (status != 429 && status != 408 && status < 500) return null;
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        return retry(status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY, delay);
    }

    private static QueryAttempt<ListTicketStatusesOutput> rejected(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        return failed(
                "providerRejected",
                status == 401
                        ? FailureKind.AUTHENTICATION
                        : status == 403
                                ? FailureKind.AUTHORIZATION
                                : FailureKind.PROVIDER_REJECTION,
                "Udesk rejected the request");
    }

    private static QueryAttempt<ListTicketStatusesOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
    }

    private static QueryAttempt<ListTicketStatusesOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(
                        kind, "udesk", "listTicketStatuses", "Provider temporarily unavailable"),
                delay);
    }

    private static QueryAttempt<ListTicketStatusesOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "udesk", "listTicketStatuses", message));
    }
}
