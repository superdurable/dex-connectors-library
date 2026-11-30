// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gowu;

import com.fasterxml.jackson.core.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class GetAccessClientQuery implements Query<GetAccessClientInput, AccessClientResult> {
    private final GowuClient client;
    private final Clock clock;
    private final java.util.function.Consumer<byte[]> random;
    private static final AccessClientResult EMPTY = new AccessClientResult("", 0);
    private final QueryDefinition definition =
            GowuClient.definition("getAccessClient", QueryDefinition.class);

    GetAccessClientQuery(
            GowuClient client, Clock clock, java.util.function.Consumer<byte[]> random) {
        this.clock = clock;
        this.random = Objects.requireNonNull(random);
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<AccessClientResult> invoke(Call call, GetAccessClientInput input)
            throws InterruptedException {
        try {
            GowuClient.Credentials credentials = client.resolveCredentials(call);
            byte[] nonce = new byte[16];
            try {
                random.accept(nonce);
            } catch (RuntimeException unavailable) {
                return retry(
                        FailureKind.AVAILABILITY, "request nonce is unavailable", Duration.ZERO);
            }
            try (ProviderHttpResponse response =
                    client.send(
                            credentials, GowuClient.hex(nonce), clock.instant().getEpochSecond())) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), clock.instant());
                if (status == 429 || status == 408 || status >= 500) {
                    return status == 429
                            ? retry(FailureKind.RATE_LIMIT, "Gowu rate limited the request", delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "Gowu application API is temporarily unavailable",
                                    delay);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Gowu response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "Gowu response was interrupted",
                            Duration.ZERO);
                }
                if (status != 200) {
                    FailureKind kind;
                    switch (status) {
                        case 401:
                            kind = FailureKind.AUTHENTICATION;
                            break;
                        case 403:
                            kind = FailureKind.AUTHORIZATION;
                            break;
                        case 400:
                        case 404:
                        case 412:
                            kind = FailureKind.VALIDATION;
                            break;
                        default:
                            kind = FailureKind.PROVIDER_REJECTION;
                    }
                    return failed(
                            "providerRejected",
                            kind,
                            "Gowu rejected application query with HTTP " + status);
                }
                try {
                    return decode(body, credentials.appKey);
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Gowu returned invalid application data");
                }
            }
        } catch (GowuClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(FailureKind.AVAILABILITY, "Gowu application query failed", Duration.ZERO);
        }
    }

    private QueryAttempt<AccessClientResult> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "gowu", "getAccessClient", message));
    }

    private QueryAttempt<AccessClientResult> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "gowu", "getAccessClient", message), delay);
    }

    private QueryAttempt<AccessClientResult> decode(byte[] body, String appKey) throws IOException {
        String returnedKey = null;
        String remark = "";
        Long count = null;
        try (JsonParser parser =
                GowuClient.JSON
                        .getFactory()
                        .createParser(new String(body, java.nio.charset.StandardCharsets.UTF_8))) {
            if (parser.nextToken() != JsonToken.START_OBJECT)
                throw new IOException("Invalid application response");
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String name = parser.currentName();
                JsonToken token = parser.nextToken();
                if ("appKey".equalsIgnoreCase(name)) returnedKey = readText(parser, token);
                else if ("remark".equalsIgnoreCase(name)) remark = readText(parser, token);
                else if ("apiCallCount".equalsIgnoreCase(name)) {
                    if (token == JsonToken.VALUE_NULL) count = null;
                    else if (token == JsonToken.VALUE_NUMBER_INT) count = parser.getLongValue();
                    else throw new IOException("Invalid call count");
                } else parser.skipChildren();
            }
            if (parser.currentToken() != JsonToken.END_OBJECT
                    || parser.nextToken() != null
                    || !appKey.equals(returnedKey)
                    || count == null
                    || count < 0
                    || remark.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 256)
                throw new IOException("Invalid application response");
        }
        return QueryAttempt.branch("found", new AccessClientResult(remark, count), Receipt.empty());
    }

    private static String readText(JsonParser parser, JsonToken token) throws IOException {
        if (token == JsonToken.VALUE_NULL) return "";
        if (token != JsonToken.VALUE_STRING) throw new IOException("Invalid application field");
        return parser.getText();
    }
}
