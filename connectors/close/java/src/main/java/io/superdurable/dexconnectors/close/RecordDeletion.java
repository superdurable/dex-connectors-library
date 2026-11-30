// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.Duration;
import java.util.function.Function;

final class RecordDeletion<I, O> implements Mutation<I, O> {
    private final CloseClient client;
    private final String operation, collection, prefix, validationMessage;
    private final Function<I, String> identifier;
    private final Function<String, O> result;
    private final MutationDefinition definition;

    RecordDeletion(
            CloseClient client,
            String operation,
            String collection,
            String prefix,
            String validationMessage,
            Function<I, String> identifier,
            Function<String, O> result) {
        this.client = client;
        this.operation = operation;
        this.collection = collection;
        this.prefix = prefix;
        this.validationMessage = validationMessage;
        this.identifier = identifier;
        this.result = result;
        this.definition = CloseClient.definition(operation, MutationDefinition.class);
        definition.validate();
    }

    @Override
    public MutationDefinition definition() {
        return definition;
    }

    @Override
    public String idempotencyKey(CallId id, I input) {
        return id.value();
    }

    @Override
    public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
        String id = input == null ? null : identifier.apply(input);
        String path;
        try {
            path = ReadPaths.detail(collection, id, prefix);
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, validationMessage);
        }
        boolean repeated = call.getContext() != null && call.getContext().getAttempt() > 1;
        try (ProviderHttpResponse response = client.send(call, "DELETE", path)) {
            int status = response.getStatusCode();
            if (status == 429)
                return retry(
                        FailureKind.RATE_LIMIT,
                        "provider rate limit",
                        CloseClient.retryDelay(response));
            if (status == 408 || status == 409 || status >= 500)
                return retry(
                        FailureKind.AVAILABILITY,
                        "provider temporarily unavailable",
                        CloseClient.retryDelay(response));
            if (status != 200) return refusal(response, id, repeated);
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return retry(
                        FailureKind.RESPONSE_TOO_LARGE,
                        "provider response exceeded configured limit",
                        Duration.ZERO);
            } catch (IOException interrupted) {
                return retry(
                        FailureKind.TRANSPORT, "provider response was interrupted", Duration.ZERO);
            }
            try {
                WriteEnvelope envelope = WriteEnvelope.parse(body);
                if (envelope != null) {
                    if (envelope.contradictsSuccess())
                        return retry(
                                FailureKind.PROTOCOL,
                                "provider write response is contradictory",
                                Duration.ZERO);
                    return deleted(id);
                }
            } catch (IOException malformed) {
                return retry(
                        FailureKind.PROTOCOL, "provider returned unusable JSON", Duration.ZERO);
            }
            return retry(FailureKind.PROTOCOL, "provider returned unusable JSON", Duration.ZERO);
        } catch (CloseClient.CredentialFailure invalid) {
            if (repeated)
                return retry(
                        FailureKind.TRANSPORT,
                        "an earlier write remains unconfirmed",
                        Duration.ZERO);
            return failed(
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "connection credentials are unavailable or invalid");
        } catch (IOException error) {
            return retry(FailureKind.TRANSPORT, "provider request failed", Duration.ZERO);
        }
    }

    private MutationAttempt<O> refusal(ProviderHttpResponse response, String id, boolean repeated) {
        int status = response.getStatusCode();
        if (!repeated
                && (status == 400
                        || status == 401
                        || status == 403
                        || status == 404
                        || status == 411
                        || status == 413
                        || status == 414
                        || status == 415
                        || status == 422)) {
            try {
                WriteEnvelope envelope =
                        WriteEnvelope.parse(response.readBoundedBody(client.byteLimit()));
                if (envelope != null && envelope.confirmsRefusal()) {
                    if (status == 404) return deleted(id);
                    FailureKind kind =
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION;
                    return failed("providerRejected", kind, "provider rejected HTTP " + status);
                }
            } catch (IOException unreadable) {
                return retry(
                        FailureKind.TRANSPORT, "provider write outcome is unknown", Duration.ZERO);
            }
        }
        return retry(FailureKind.TRANSPORT, "provider write outcome is unknown", Duration.ZERO);
    }

    private MutationAttempt<O> deleted(String id) {
        return MutationAttempt.branch("deleted", result.apply(id), Receipt.empty(), null);
    }

    private MutationAttempt<O> failed(String branch, FailureKind kind, String message) {
        return MutationAttempt.branch(
                branch,
                result.apply(""),
                Receipt.empty(),
                new Failure(kind, "close", operation, message));
    }

    private MutationAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(new Failure(kind, "close", operation, message), delay);
    }
}
