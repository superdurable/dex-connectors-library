// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.hootsuite.HootsuiteClient.Exchange;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressRefusalException;

import java.io.IOException;
import java.time.Duration;

final class DeleteMessageOperation implements Mutation<DeleteMessageInput, DeletedMessage> {
    private static final String OPERATION = "deleteMessage";
    private static final MutationDefinition DEFINITION =
            HootsuiteClient.mutationDefinition(OPERATION);
    private static final DeletedMessage EMPTY = new DeletedMessage("");
    private final HootsuiteClient client;

    DeleteMessageOperation(HootsuiteClient client) {
        this.client = client;
    }

    @Override
    public MutationDefinition definition() {
        return DEFINITION;
    }

    @Override
    public String idempotencyKey(CallId call, DeleteMessageInput input) {
        return call.value();
    }

    @Override
    public MutationAttempt<DeletedMessage> invoke(Call call, DeleteMessageInput input)
            throws InterruptedException {
        String path;
        try {
            if (input == null) throw new IllegalArgumentException();
            path = "/v1/messages/" + HootsuiteClient.messageId(input.id);
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, "Hootsuite message ID must be decimal");
        }
        try {
            HootsuiteCredentials keys = client.resolveCredentials(call);
            Exchange exchange = client.exchange(client.request("DELETE", path, keys).build());
            if (exchange.reflectsCredential(keys))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Hootsuite returned credential material");
            return classify(exchange, input.id);
        } catch (ReauthorizationRequiredException terminal) {
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid Hootsuite credentials");
        } catch (IOException | AddressRefusalException unavailable) {
            return retry(FailureKind.TRANSPORT, "Hootsuite deletion request failed", Duration.ZERO);
        }
    }

    private static MutationAttempt<DeletedMessage> classify(Exchange exchange, String id) {
        int status = exchange.status;
        if (status == 429 || status == 408 || status >= 500)
            return retry(
                    status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                    "Hootsuite temporarily unavailable",
                    exchange.delay);
        if (exchange.readError != null)
            return retry(
                    FailureKind.TRANSPORT,
                    "Hootsuite deletion response is incomplete",
                    Duration.ZERO);
        JsonNode document = exchange.objectBody();
        if (status == 200) {
            if (document == null || document.size() != 1 || !document.path("data").isObject())
                return retry(
                        FailureKind.PROTOCOL,
                        "Hootsuite deletion response is invalid",
                        Duration.ZERO);
        } else {
            if (!isDefiniteRefusalStatus(status) || !isRefusalEnvelope(document))
                return retry(
                        FailureKind.AVAILABILITY,
                        "Hootsuite deletion outcome is unknown",
                        exchange.delay);
            if (status != 404)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Hootsuite rejected HTTP " + status);
        }
        return MutationAttempt.branch("deleted", new DeletedMessage(id), Receipt.empty(), null);
    }

    static boolean isDefiniteRefusalStatus(int status) {
        switch (status) {
            case 400:
            case 401:
            case 403:
            case 404:
            case 411:
            case 413:
            case 414:
            case 415:
            case 422:
                return true;
            default:
                return false;
        }
    }

    private static boolean isRefusalEnvelope(JsonNode document) {
        if (document == null || document.size() != 1) return false;
        JsonNode errors = document.path("errors");
        if (!errors.isArray() || errors.isEmpty()) return false;
        for (JsonNode error : errors) {
            if (error.isNull()) continue;
            if (!error.isObject()) return false;
            JsonNode code = error.path("code");
            if (!code.isMissingNode()
                    && !code.isNull()
                    && (!code.isIntegralNumber() || !code.canConvertToLong())) return false;
        }
        return errors.get(0).path("code").longValue() != 0;
    }

    private static MutationAttempt<DeletedMessage> failed(
            String branch, FailureKind kind, String message) {
        return MutationAttempt.branch(
                branch, EMPTY, Receipt.empty(), new Failure(kind, "hootsuite", OPERATION, message));
    }

    private static MutationAttempt<DeletedMessage> retry(
            FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(new Failure(kind, "hootsuite", OPERATION, message), delay);
    }
}
