// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meiqia;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class GetConversationQuery implements Query<GetConversationInput, GetConversationOutput> {
    private final MeiqiaClient client;
    private static final GetConversationOutput EMPTY = new GetConversationOutput(0, "", "", "");
    private final QueryDefinition definition =
            MeiqiaClient.definition("getConversation", QueryDefinition.class);

    GetConversationQuery(MeiqiaClient client) {
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<GetConversationOutput> invoke(Call call, GetConversationInput input)
            throws InterruptedException {
        if (input == null || input.conversationID <= 0)
            return failed(
                    "defect", FailureKind.VALIDATION, "Meiqia requires a positive conversation ID");
        try {
            SecretString credentials = client.resolveCredentials(call);
            try (ProviderHttpResponse response = client.send(credentials, input.conversationID)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500) {
                    Duration delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    return status == 429
                            ? retry(
                                    FailureKind.RATE_LIMIT,
                                    "Meiqia rate limited the request",
                                    delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "Meiqia conversation service is temporarily unavailable",
                                    delay);
                }
                switch (status) {
                    case 404:
                        return failed(
                                "noData",
                                FailureKind.NOT_FOUND,
                                "Meiqia did not find the conversation");
                    case 401:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHENTICATION,
                                "Meiqia rejected conversation request with HTTP 401");
                    case 403:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHORIZATION,
                                "Meiqia rejected conversation request with HTTP 403");
                    case 200:
                        break;
                    default:
                        return failed(
                                "providerRejected",
                                FailureKind.PROVIDER_REJECTION,
                                "Meiqia rejected conversation request with HTTP " + status);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Meiqia response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "Meiqia response was interrupted",
                            Duration.ZERO);
                }
                try {
                    JsonNode root =
                            MeiqiaClient.JSON.readTree(
                                    new String(body, java.nio.charset.StandardCharsets.UTF_8));
                    if (root == null || !root.isObject())
                        throw new IOException("Missing Meiqia fields");
                    GetConversationOutput value = decode(root, input.conversationID);
                    for (String field :
                            Arrays.asList(value.startedAt, value.endedAt, value.mainChannel)) {
                        if (field.contains(credentials.reveal()))
                            return failed(
                                    "defect",
                                    FailureKind.AUTHENTICATION,
                                    "Meiqia returned connection credentials in metadata");
                    }
                    return QueryAttempt.branch("found", value, Receipt.empty());
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Meiqia returned invalid conversation data");
                }
            }
        } catch (MeiqiaClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(
                    FailureKind.AVAILABILITY, "Meiqia conversation request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<GetConversationOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "meiqia", "getConversation", message));
    }

    private QueryAttempt<GetConversationOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "meiqia", "getConversation", message), delay);
    }

    private GetConversationOutput decode(JsonNode fields, long expectedId) throws IOException {
        JsonNode id = field(fields, "conv_id");
        if (id == null
                || !id.isIntegralNumber()
                || !id.canConvertToLong()
                || id.longValue() != expectedId) throw new IOException("invalid identifier");
        String startedAt = text(fields, "conv_start_tm", 64);
        String endedAt = text(fields, "conv_end_tm", 64);
        String mainChannel = text(fields, "main_channel", 64);
        if (startedAt.isEmpty()) throw new IOException("missing conversation start time");
        return new GetConversationOutput(expectedId, startedAt, endedAt, mainChannel);
    }

    private static String text(JsonNode fields, String name, int limit) throws IOException {
        JsonNode value = field(fields, name);
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()
                || value.textValue().getBytes(java.nio.charset.StandardCharsets.UTF_8).length
                        > limit) throw new IOException("invalid provider field");
        return value.textValue();
    }

    private static JsonNode field(JsonNode fields, String name) {
        JsonNode value = null;
        Iterator<Map.Entry<String, JsonNode>> entries = fields.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> entry = entries.next();
            if (entry.getKey().equalsIgnoreCase(name)) value = entry.getValue();
        }
        return value;
    }
}
