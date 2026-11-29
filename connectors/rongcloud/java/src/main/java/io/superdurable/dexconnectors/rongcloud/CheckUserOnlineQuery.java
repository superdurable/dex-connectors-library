// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rongcloud;

import com.fasterxml.jackson.core.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class CheckUserOnlineQuery implements Query<CheckUserOnlineInput, CheckUserOnlineOutput> {
    private final RongCloudClient client;
    private final Clock clock;
    private final java.util.function.Consumer<byte[]> random;
    private static final CheckUserOnlineOutput EMPTY = new CheckUserOnlineOutput(false);
    private final QueryDefinition definition =
            RongCloudClient.definition("checkUserOnline", QueryDefinition.class);

    CheckUserOnlineQuery(
            RongCloudClient client, Clock clock, java.util.function.Consumer<byte[]> random) {
        this.clock = clock;
        this.random = Objects.requireNonNull(random);
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<CheckUserOnlineOutput> invoke(Call call, CheckUserOnlineInput input)
            throws InterruptedException {
        if (input == null || input.userId == null || !input.userId.matches("[A-Za-z0-9]{1,64}"))
            return failed("defect", FailureKind.VALIDATION, "RongCloud userId is invalid");
        try {
            RongCloudClient.Credentials credentials = client.resolveCredentials(call);
            byte[] nonce = new byte[9];
            try {
                random.accept(nonce);
            } catch (RuntimeException unavailable) {
                return failed("defect", FailureKind.AVAILABILITY, "request nonce is unavailable");
            }
            try (ProviderHttpResponse response =
                    client.send(
                            credentials,
                            input.userId,
                            RongCloudClient.hex(nonce),
                            clock.millis())) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (status == 429 || status == 408 || status >= 500) {
                    return status == 429
                            ? retry(
                                    FailureKind.RATE_LIMIT,
                                    "RongCloud rate limited the request",
                                    delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "RongCloud status is temporarily unavailable",
                                    delay);
                }
                switch (status) {
                    case 401:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHENTICATION,
                                "RongCloud rejected status request with HTTP 401");
                    case 403:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHORIZATION,
                                "RongCloud rejected status request with HTTP 403");
                    case 200:
                        break;
                    default:
                        return failed(
                                "providerRejected",
                                FailureKind.PROVIDER_REJECTION,
                                "RongCloud rejected status request with HTTP " + status);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "RongCloud response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "RongCloud response was interrupted",
                            Duration.ZERO);
                }
                try {
                    return decode(body, delay);
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "RongCloud returned invalid status data");
                }
            }
        } catch (RongCloudClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(
                    FailureKind.AVAILABILITY, "RongCloud status request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<CheckUserOnlineOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "rongcloud", "checkUserOnline", message));
    }

    private QueryAttempt<CheckUserOnlineOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "rongcloud", "checkUserOnline", message), delay);
    }

    private QueryAttempt<CheckUserOnlineOutput> decode(byte[] body, Duration delay)
            throws IOException {
        Long code = null;
        String status = null;
        try (JsonParser parser =
                RongCloudClient.JSON
                        .getFactory()
                        .createParser(new String(body, java.nio.charset.StandardCharsets.UTF_8))) {
            if (parser.nextToken() != JsonToken.START_OBJECT)
                throw new IOException("Invalid IM user response");
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String field = parser.currentName();
                JsonToken token = parser.nextToken();
                if ("code".equalsIgnoreCase(field)) code = readInteger(parser, token);
                else if ("status".equalsIgnoreCase(field)) {
                    if (token == JsonToken.VALUE_NULL) status = null;
                    else if (token == JsonToken.VALUE_STRING) status = parser.getText();
                    else throw new IOException("Invalid online status");
                } else parser.skipChildren();
            }
            if (parser.currentToken() != JsonToken.END_OBJECT
                    || parser.nextToken() != null
                    || code == null) throw new IOException("Invalid IM user response");
        }
        if (code == 1008 || code == 20607)
            return retry(FailureKind.RATE_LIMIT, "RongCloud rate limited the query", delay);
        if (code == 1050)
            return retry(FailureKind.AVAILABILITY, "RongCloud timed out internally", delay);
        if (code != 200)
            return failed(
                    "providerRejected",
                    code == 1001 || code == 1004
                            ? FailureKind.AUTHENTICATION
                            : FailureKind.PROVIDER_REJECTION,
                    "RongCloud rejected the query with code " + code);
        if (!"0".equals(status) && !"1".equals(status))
            throw new IOException("Invalid RongCloud status");
        return QueryAttempt.branch(
                "checked", new CheckUserOnlineOutput("1".equals(status)), Receipt.empty());
    }

    private static Long readInteger(JsonParser parser, JsonToken token) throws IOException {
        if (token == JsonToken.VALUE_NULL) return null;
        if (token != JsonToken.VALUE_NUMBER_INT) throw new IOException("Invalid status number");
        return parser.getLongValue();
    }
}
