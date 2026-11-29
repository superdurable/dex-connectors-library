// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xingyapi;

import com.fasterxml.jackson.core.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class GetInstanceOnlineStatusQuery
        implements Query<GetInstanceOnlineStatusInput, GetInstanceOnlineStatusOutput> {
    private final XingyAPIClient client;
    private static final GetInstanceOnlineStatusOutput EMPTY =
            new GetInstanceOnlineStatusOutput(false, "");
    private final QueryDefinition definition =
            XingyAPIClient.definition("getInstanceOnlineStatus", QueryDefinition.class);

    GetInstanceOnlineStatusQuery(XingyAPIClient client) {
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<GetInstanceOnlineStatusOutput> invoke(
            Call call, GetInstanceOnlineStatusInput input) throws InterruptedException {
        if (input == null
                || input.instanceGUID == null
                || !input.instanceGUID.matches("inst_[A-Za-z0-9_-]{1,128}"))
            return failed(
                    "defect",
                    FailureKind.VALIDATION,
                    "XingyAPI requires an inst_xxxx instance GUID");
        try {
            SecretString credentials = client.resolveCredentials(call);
            try (ProviderHttpResponse response = client.send(credentials, input.instanceGUID)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (status == 429 || status == 408 || status >= 500) {
                    return status == 429
                            ? retry(
                                    FailureKind.RATE_LIMIT,
                                    "XingyAPI rate limited the request",
                                    delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "XingyAPI instance service is temporarily unavailable",
                                    delay);
                }
                switch (status) {
                    case 401:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHENTICATION,
                                "XingyAPI rejected instance request with HTTP 401");
                    case 403:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHORIZATION,
                                "XingyAPI rejected instance request with HTTP 403");
                    case 200:
                        break;
                    default:
                        return failed(
                                "providerRejected",
                                FailureKind.PROVIDER_REJECTION,
                                "XingyAPI rejected instance request with HTTP " + status);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "XingyAPI response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "XingyAPI response was interrupted",
                            Duration.ZERO);
                }
                try {
                    return decode(body, delay);
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "XingyAPI returned invalid instance data");
                }
            }
        } catch (XingyAPIClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(
                    FailureKind.AVAILABILITY, "XingyAPI instance request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<GetInstanceOnlineStatusOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "xingyapi", "getInstanceOnlineStatus", message));
    }

    private QueryAttempt<GetInstanceOnlineStatusOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "xingyapi", "getInstanceOnlineStatus", message), delay);
    }

    private QueryAttempt<GetInstanceOnlineStatusOutput> decode(byte[] body, Duration delay)
            throws IOException {
        Boolean ok = null;
        Long code = null;
        String message = "";
        String accountID = null;
        try (JsonParser parser =
                XingyAPIClient.JSON
                        .getFactory()
                        .createParser(new String(body, java.nio.charset.StandardCharsets.UTF_8))) {
            if (parser.nextToken() != JsonToken.START_OBJECT)
                throw new IOException("Invalid status");
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String field = parser.currentName();
                JsonToken token = parser.nextToken();
                if ("ok".equalsIgnoreCase(field))
                    ok = token == JsonToken.VALUE_NULL ? null : parser.getBooleanValue();
                else if ("code".equalsIgnoreCase(field)) {
                    if (token == JsonToken.VALUE_NULL) code = null;
                    else if (token == JsonToken.VALUE_NUMBER_INT) code = parser.getLongValue();
                    else throw new IOException("Invalid code");
                } else if ("message".equalsIgnoreCase(field)) {
                    if (token == JsonToken.VALUE_STRING) message = parser.getText();
                    else if (token != JsonToken.VALUE_NULL)
                        throw new IOException("Invalid message");
                } else if ("data".equalsIgnoreCase(field)) {
                    if (token == JsonToken.VALUE_NULL) accountID = null;
                    else if (token == JsonToken.START_OBJECT)
                        accountID = readAccountID(parser, accountID);
                    else throw new IOException("Invalid account");
                } else parser.skipChildren();
            }
            if (parser.currentToken() != JsonToken.END_OBJECT
                    || parser.nextToken() != null
                    || ok == null
                    || code == null) throw new IOException("Invalid status");
        }
        if (code == 50001
                && !ok
                && message.equals("no account is currently logged in on this device"))
            return QueryAttempt.branch("checked", EMPTY, Receipt.empty());
        if (code == 50000)
            return retry(
                    FailureKind.AVAILABILITY,
                    "XingyAPI upstream service is temporarily unavailable",
                    delay);
        if (code != 0) {
            FailureKind kind =
                    code == 401
                            ? FailureKind.AUTHENTICATION
                            : code == 40301
                                    ? FailureKind.AUTHORIZATION
                                    : FailureKind.PROVIDER_REJECTION;
            return failed(
                    "providerRejected",
                    kind,
                    "XingyAPI rejected instance request with code " + code);
        }
        if (!ok || accountID == null || !accountID.matches("[0-9]{1,20}"))
            throw new IOException("Invalid account ID");
        return QueryAttempt.branch(
                "checked",
                accountID.equals("0") ? EMPTY : new GetInstanceOnlineStatusOutput(true, accountID),
                Receipt.empty());
    }

    private static String readAccountID(JsonParser parser, String accountID) throws IOException {
        while (parser.nextToken() == JsonToken.FIELD_NAME) {
            String name = parser.currentName();
            JsonToken token = parser.nextToken();
            if ("uin".equalsIgnoreCase(name))
                accountID =
                        token == JsonToken.VALUE_STRING || token == JsonToken.VALUE_NUMBER_INT
                                ? parser.getText()
                                : null;
            parser.skipChildren();
        }
        if (parser.currentToken() != JsonToken.END_OBJECT) throw new IOException("Invalid account");
        return accountID;
    }
}
