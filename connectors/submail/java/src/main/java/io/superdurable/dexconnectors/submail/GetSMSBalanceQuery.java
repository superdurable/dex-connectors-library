// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.submail;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class GetSMSBalanceQuery implements Query<GetSMSBalanceInput, SMSBalance> {
    private final SubmailClient client;
    private static final SMSBalance EMPTY = new SMSBalance("", "");
    private final QueryDefinition definition =
            SubmailClient.definition("getSMSBalance", QueryDefinition.class);

    GetSMSBalanceQuery(SubmailClient client) {
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<SMSBalance> invoke(Call call, GetSMSBalanceInput input)
            throws InterruptedException {
        try {
            SubmailCredentials credentials = client.resolveCredentials(call);
            try (ProviderHttpResponse response = client.send(credentials)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500) {
                    Duration delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    return status == 429
                            ? retry(
                                    FailureKind.RATE_LIMIT,
                                    "Submail rate limited the request",
                                    delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "SUBMAIL balance service is temporarily unavailable",
                                    delay);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Submail response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.TRANSPORT,
                            "Submail response was interrupted",
                            Duration.ZERO);
                }
                if (status != 200)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Submail rejected the balance request");
                try {
                    String text =
                            java.nio.charset.StandardCharsets.UTF_8
                                    .newDecoder()
                                    .decode(java.nio.ByteBuffer.wrap(body))
                                    .toString();
                    return decode(SubmailClient.JSON.readTree(text));
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Submail returned invalid balance data");
                }
            }
        } catch (SubmailClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(FailureKind.TRANSPORT, "SUBMAIL balance request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<SMSBalance> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "submail", "getSMSBalance", message));
    }

    private QueryAttempt<SMSBalance> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "submail", "getSMSBalance", message), delay);
    }

    private QueryAttempt<SMSBalance> decode(JsonNode root) throws IOException {
        String status = text(root, "status"),
                general = text(root, "balance"),
                transactional = text(root, "transactional_balance");
        text(root, "code");
        if (status.equals("error"))
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "SUBMAIL rejected the balance request");
        if (!status.equals("success")
                || !general.matches("[0-9]{1,30}")
                || !transactional.matches("[0-9]{1,30}"))
            throw new IOException("invalid balance data");
        return QueryAttempt.branch(
                "found", new SMSBalance(general, transactional), Receipt.empty());
    }

    private static String text(JsonNode root, String key) throws IOException {
        JsonNode value = field(root, key);
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()) throw new IOException("invalid balance field");
        return value.textValue();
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
