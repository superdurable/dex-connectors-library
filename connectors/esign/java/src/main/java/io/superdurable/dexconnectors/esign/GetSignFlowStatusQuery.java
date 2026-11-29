// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.esign;

import com.fasterxml.jackson.core.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class GetSignFlowStatusQuery
        implements Query<GetSignFlowStatusInput, GetSignFlowStatusOutput> {
    private final ESignClient client;
    private final Clock clock;
    private static final GetSignFlowStatusOutput EMPTY = new GetSignFlowStatusOutput("", 0);
    private final QueryDefinition definition =
            ESignClient.definition("getSignFlowStatus", QueryDefinition.class);

    GetSignFlowStatusQuery(ESignClient client, Clock clock) {
        this.clock = clock;
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<GetSignFlowStatusOutput> invoke(Call call, GetSignFlowStatusInput input)
            throws InterruptedException {
        if (input == null
                || input.signFlowId == null
                || !input.signFlowId.matches("[A-Za-z0-9_-]{1,128}"))
            return failed("defect", FailureKind.VALIDATION, "eSign signFlowId is invalid");
        try {
            ESignClient.Credentials credentials = client.resolveCredentials(call);
            try (ProviderHttpResponse response =
                    client.send(credentials, input.signFlowId, clock.millis())) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (status == 429 || status == 408 || status >= 500) {
                    return status == 429
                            ? retry(FailureKind.RATE_LIMIT, "ESign rate limited the request", delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "eSign status is temporarily unavailable",
                                    delay);
                }
                switch (status) {
                    case 401:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHENTICATION,
                                "ESign rejected status request with HTTP 401");
                    case 403:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHORIZATION,
                                "ESign rejected status request with HTTP 403");
                    case 200:
                        break;
                    default:
                        return failed(
                                "providerRejected",
                                FailureKind.PROVIDER_REJECTION,
                                "ESign rejected status request with HTTP " + status);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "ESign response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "ESign response was interrupted",
                            Duration.ZERO);
                }
                try {
                    return decode(body, input.signFlowId);
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "eSign returned invalid status data");
                }
            }
        } catch (ESignClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(FailureKind.AVAILABILITY, "ESign status request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<GetSignFlowStatusOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "esign", "getSignFlowStatus", message));
    }

    private QueryAttempt<GetSignFlowStatusOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "esign", "getSignFlowStatus", message), delay);
    }

    private QueryAttempt<GetSignFlowStatusOutput> decode(byte[] body, String flowId)
            throws IOException {
        Long code = null;
        Long status = null;
        try (JsonParser parser =
                ESignClient.JSON
                        .getFactory()
                        .createParser(new String(body, java.nio.charset.StandardCharsets.UTF_8))) {
            if (parser.nextToken() != JsonToken.START_OBJECT)
                throw new IOException("Invalid signing flow response");
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String field = parser.currentName();
                JsonToken token = parser.nextToken();
                if ("code".equalsIgnoreCase(field)) code = readInteger(parser, token);
                else if ("data".equalsIgnoreCase(field)) {
                    if (token == JsonToken.VALUE_NULL) status = null;
                    else if (token == JsonToken.START_OBJECT) status = readStatus(parser, status);
                    else throw new IOException("Invalid status data");
                } else parser.skipChildren();
            }
            if (parser.currentToken() != JsonToken.END_OBJECT
                    || parser.nextToken() != null
                    || code == null) throw new IOException("Invalid signing flow response");
        }
        if (code != 0)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "eSign rejected the status request with code " + code);
        if (status == null || status < 0) throw new IOException("Invalid signing status");
        return QueryAttempt.branch(
                "found", new GetSignFlowStatusOutput(flowId, status), Receipt.empty());
    }

    private static Long readStatus(JsonParser parser, Long status) throws IOException {
        while (parser.nextToken() == JsonToken.FIELD_NAME) {
            String name = parser.currentName();
            JsonToken token = parser.nextToken();
            if ("signFlowStatus".equalsIgnoreCase(name)) status = readInteger(parser, token);
            else parser.skipChildren();
        }
        if (parser.currentToken() != JsonToken.END_OBJECT)
            throw new IOException("Invalid status data");
        return status;
    }

    private static Long readInteger(JsonParser parser, JsonToken token) throws IOException {
        if (token == JsonToken.VALUE_NULL) return null;
        if (token != JsonToken.VALUE_NUMBER_INT) throw new IOException("Invalid status number");
        return parser.getLongValue();
    }
}
