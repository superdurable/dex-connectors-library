// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kf5;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class GetTicketQuery implements Query<GetTicketInput, GetTicketOutput> {
    private final KF5Client client;
    private static final GetTicketOutput EMPTY = new GetTicketOutput(0, "", "", "", "", "");
    private final QueryDefinition definition =
            KF5Client.definition("getTicket", QueryDefinition.class);

    GetTicketQuery(KF5Client client) {
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<GetTicketOutput> invoke(Call call, GetTicketInput input)
            throws InterruptedException {
        if (input == null || input.ticketID <= 0)
            return failed("defect", FailureKind.VALIDATION, "KF5 requires a positive ticket ID");
        try {
            KF5Credentials credentials = client.resolveCredentials(call);
            try (ProviderHttpResponse response = client.send(credentials, input.ticketID)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500) {
                    Duration delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    return status == 429
                            ? retry(FailureKind.RATE_LIMIT, "KF5 rate limited the request", delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "KF5 ticket service is temporarily unavailable",
                                    delay);
                }
                switch (status) {
                    case 404:
                        return failed(
                                "noData", FailureKind.NOT_FOUND, "KF5 did not find the ticket");
                    case 401:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHENTICATION,
                                "KF5 rejected ticket request with HTTP 401");
                    case 403:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHORIZATION,
                                "KF5 rejected ticket request with HTTP 403");
                    case 200:
                        break;
                    default:
                        return failed(
                                "providerRejected",
                                FailureKind.PROVIDER_REJECTION,
                                "KF5 rejected ticket request with HTTP " + status);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "KF5 response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "KF5 response was interrupted",
                            Duration.ZERO);
                }
                try {
                    JsonNode root =
                            KF5Client.JSON.readTree(
                                    new String(body, java.nio.charset.StandardCharsets.UTF_8));
                    if (root == null || !root.isObject())
                        throw new IOException("Missing KF5 fields");
                    GetTicketOutput value = decode(root, input.ticketID);
                    for (String field :
                            Arrays.asList(
                                    value.status,
                                    value.priority,
                                    value.type,
                                    value.createdAt,
                                    value.updatedAt)) {
                        if (field.contains(credentials.email.reveal())
                                || field.contains(credentials.apiToken.reveal()))
                            return failed(
                                    "defect",
                                    FailureKind.AUTHENTICATION,
                                    "KF5 returned connection credentials in metadata");
                    }
                    return QueryAttempt.branch("found", value, Receipt.empty());
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "KF5 returned invalid ticket data");
                }
            }
        } catch (KF5Client.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(FailureKind.AVAILABILITY, "KF5 ticket request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<GetTicketOutput> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, EMPTY, Receipt.empty(), new Failure(kind, "kf5", "getTicket", message));
    }

    private QueryAttempt<GetTicketOutput> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "kf5", "getTicket", message), delay);
    }

    private GetTicketOutput decode(JsonNode fields, long expectedId) throws IOException {
        fields = field(fields, "ticket");
        if (fields == null || !fields.isObject()) throw new IOException("missing ticket");
        JsonNode id = field(fields, "id");
        if (id == null
                || !id.isIntegralNumber()
                || !id.canConvertToLong()
                || id.longValue() != expectedId) throw new IOException("invalid identifier");
        String status = text(fields, "status", 16);
        String priority = text(fields, "priority", 30);
        String type = text(fields, "type", 30);
        String createdAt = text(fields, "created_at", 40);
        String updatedAt = text(fields, "updated_at", 40);
        if (!Arrays.asList("new", "open", "pending", "solved", "closed").contains(status))
            throw new IOException("invalid ticket status");
        return new GetTicketOutput(expectedId, status, priority, type, createdAt, updatedAt);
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
