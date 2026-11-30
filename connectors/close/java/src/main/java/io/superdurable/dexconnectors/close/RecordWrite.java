// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.Duration;
import java.util.function.Function;

abstract class RecordWrite<I, O> implements Mutation<I, O> {
    private final CloseClient client;
    private final String operation, collection, prefix, validationMessage;
    private final Function<I, String> identifier;
    private final String method, successBranch;
    private final O empty;
    private final MutationDefinition definition;

    RecordWrite(
            CloseClient client,
            String operation,
            String collection,
            String prefix,
            String validationMessage,
            Function<I, String> identifier,
            String method,
            String successBranch,
            O empty) {
        this.client = client;
        this.operation = operation;
        this.collection = collection;
        this.prefix = prefix;
        this.validationMessage = validationMessage;
        this.identifier = identifier;
        this.method = method;
        this.successBranch = successBranch;
        this.empty = empty;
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
        byte[] request;
        try {
            path = ReadPaths.detail(collection, id, prefix);
            request = requestBody(input);
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, validationMessage);
        }
        boolean repeated = call.getContext() != null && call.getContext().getAttempt() > 1;
        try (ProviderHttpResponse response = client.send(call, method, path, request)) {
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
                    return completed(result(id, body));
                }
            } catch (IOException | IllegalArgumentException malformed) {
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
                    if (status == 404) {
                        if ("DELETE".equals(method)) return completed(result(id, null));
                        return failed(
                                "notFound",
                                FailureKind.NOT_FOUND,
                                "provider resource was not found");
                    }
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

    abstract byte[] requestBody(I input);

    abstract O result(String id, byte[] body) throws IOException;

    private MutationAttempt<O> completed(O value) {
        return MutationAttempt.branch(successBranch, value, Receipt.empty(), null);
    }

    private MutationAttempt<O> failed(String branch, FailureKind kind, String message) {
        return MutationAttempt.branch(
                branch, empty, Receipt.empty(), new Failure(kind, "close", operation, message));
    }

    private MutationAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(new Failure(kind, "close", operation, message), delay);
    }
}
