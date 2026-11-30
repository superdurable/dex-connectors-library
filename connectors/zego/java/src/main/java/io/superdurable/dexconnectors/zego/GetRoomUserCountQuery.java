// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zego;

import com.fasterxml.jackson.core.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class GetRoomUserCountQuery implements Query<GetRoomUserCountInput, GetRoomUserCountOutput> {
    private final ZegoClient client;
    private final Clock clock;
    private final java.util.function.Consumer<byte[]> random;
    private static final GetRoomUserCountOutput EMPTY = new GetRoomUserCountOutput(0);
    private final QueryDefinition definition =
            ZegoClient.definition("getRoomUserCount", QueryDefinition.class);

    GetRoomUserCountQuery(
            ZegoClient client, Clock clock, java.util.function.Consumer<byte[]> random) {
        this.clock = clock;
        this.random = Objects.requireNonNull(random);
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<GetRoomUserCountOutput> invoke(Call call, GetRoomUserCountInput input)
            throws InterruptedException {
        if (input == null
                || input.roomId == null
                || input.roomId.isEmpty()
                || input.roomId.length() > 32
                || !input.roomId
                        .chars()
                        .allMatch(
                                c ->
                                        c < 128
                                                && (Character.isLetterOrDigit(c)
                                                        || "!#$%&()+-:;<=>?@[]^_{}|~.".indexOf(c)
                                                                >= 0)))
            return failed("defect", FailureKind.VALIDATION, "Zego roomId is invalid");
        try {
            ZegoClient.Credentials credentials = client.resolveCredentials(call);
            byte[] nonce = new byte[8];
            try {
                random.accept(nonce);
            } catch (RuntimeException unavailable) {
                return retry(
                        FailureKind.AVAILABILITY, "request nonce is unavailable", Duration.ZERO);
            }
            try (ProviderHttpResponse response =
                    client.send(
                            credentials,
                            input.roomId,
                            ZegoClient.hex(nonce),
                            clock.instant().getEpochSecond())) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), clock.instant());
                if (status == 429 || status == 408 || status >= 500) {
                    return status == 429
                            ? retry(FailureKind.RATE_LIMIT, "Zego rate limited the request", delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "ZEGO room service is temporarily unavailable",
                                    delay);
                }
                switch (status) {
                    case 401:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHENTICATION,
                                "ZEGO rejected room query with HTTP 401");
                    case 403:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHORIZATION,
                                "ZEGO rejected room query with HTTP 403");
                    case 200:
                        break;
                    default:
                        return failed(
                                "providerRejected",
                                FailureKind.PROVIDER_REJECTION,
                                "ZEGO rejected room query with HTTP " + status);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Zego response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "Zego response was interrupted",
                            Duration.ZERO);
                }
                try {
                    return decode(body);
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "ZEGO returned invalid room count data");
                }
            }
        } catch (ZegoClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(FailureKind.AVAILABILITY, "ZEGO room query failed", Duration.ZERO);
        }
    }

    private QueryAttempt<GetRoomUserCountOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "zego", "getRoomUserCount", message));
    }

    private QueryAttempt<GetRoomUserCountOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "zego", "getRoomUserCount", message), delay);
    }

    private QueryAttempt<GetRoomUserCountOutput> decode(byte[] body) throws IOException {
        Long code = null;
        Long count = null;
        try (JsonParser parser =
                ZegoClient.JSON
                        .getFactory()
                        .createParser(new String(body, java.nio.charset.StandardCharsets.UTF_8))) {
            if (parser.nextToken() != JsonToken.START_OBJECT)
                throw new IOException("Invalid ZIM room response");
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String field = parser.currentName();
                JsonToken token = parser.nextToken();
                if ("code".equalsIgnoreCase(field)) code = readInteger(parser, token);
                else if ("count".equalsIgnoreCase(field)) count = readInteger(parser, token);
                else parser.skipChildren();
            }
            if (parser.currentToken() != JsonToken.END_OBJECT
                    || parser.nextToken() != null
                    || code == null) throw new IOException("Invalid ZIM room response");
        }
        if (code == 660300006)
            return retry(FailureKind.RATE_LIMIT, "ZEGO room query rate limit", Duration.ZERO);
        if (code == 660300007 || code == 100000004)
            return retry(FailureKind.AVAILABILITY, "ZEGO room query unavailable", Duration.ZERO);
        if (code != 0)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "ZEGO rejected the room query");
        if (count == null || count < 0) throw new IOException("Invalid ZEGO room count");
        return QueryAttempt.branch("found", new GetRoomUserCountOutput(count), Receipt.empty());
    }

    private static Long readInteger(JsonParser parser, JsonToken token) throws IOException {
        if (token == JsonToken.VALUE_NULL) return null;
        if (token != JsonToken.VALUE_NUMBER_INT) throw new IOException("Invalid status number");
        return parser.getLongValue();
    }
}
