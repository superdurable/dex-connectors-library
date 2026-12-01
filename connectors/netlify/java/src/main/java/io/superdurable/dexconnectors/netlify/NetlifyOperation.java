// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.Duration;
import java.util.function.Function;

final class NetlifyOperation<I, O> {
    interface ReceiptDecoder<I, O> {
        O decode(I input, byte[] body) throws IOException;
    }

    private final NetlifyClient client;
    private final String operation, method, branch;
    private final int successStatus;
    private final O empty;
    private final Function<I, String> path;
    private final ReceiptDecoder<I, O> decoder;

    NetlifyOperation(
            NetlifyClient client,
            String operation,
            String method,
            int successStatus,
            String branch,
            O empty,
            Function<I, String> path,
            ReceiptDecoder<I, O> decoder) {
        this.client = client;
        this.operation = operation;
        this.method = method;
        this.successStatus = successStatus;
        this.branch = branch;
        this.empty = empty;
        this.path = path;
        this.decoder = decoder;
    }

    Query<I, O> asQuery() {
        QueryDefinition definition = NetlifyClient.definition(operation, QueryDefinition.class);
        definition.validate();
        return new Query<I, O>() {
            public QueryDefinition definition() {
                return definition;
            }

            public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
                return execute(call, input);
            }
        };
    }

    Mutation<I, O> asMutation() {
        MutationDefinition definition =
                NetlifyClient.definition(operation, MutationDefinition.class);
        definition.validate();
        return new Mutation<I, O>() {
            public MutationDefinition definition() {
                return definition;
            }

            public String idempotencyKey(CallId callId, I input) {
                return callId.value();
            }

            public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
                QueryAttempt<O> result = execute(call, input);
                if (result.isRetry())
                    return MutationAttempt.retry(result.getFailure(), result.getRetryAfter());
                return MutationAttempt.branch(
                        result.getBranch(),
                        result.getValue(),
                        result.getReceipt(),
                        result.getFailure());
            }
        };
    }

    private QueryAttempt<O> execute(Call call, I input) throws InterruptedException {
        String resource;
        try {
            resource = path.apply(input);
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, invalid.getMessage());
        }
        try {
            SecretString token = client.resolveKey(call);
            try (ProviderHttpResponse response = client.send(token, method, resource)) {
                int status = response.getStatusCode();
                String message = "Netlify returned HTTP " + status;
                if (status == 408 || status == 409 || status == 429 || status >= 500)
                    return QueryAttempt.retry(
                            failure(
                                    status == 429
                                            ? FailureKind.RATE_LIMIT
                                            : FailureKind.AVAILABILITY,
                                    message),
                            NetlifyClient.retryDelay(response));
                boolean isRead = method.equals("GET");
                if (status != successStatus) {
                    if (!isRead && !isDefiniteRefusal(response))
                        return retry(
                                FailureKind.TRANSPORT,
                                method.equals("DELETE")
                                        ? "site deletion outcome is unknown"
                                        : "deploy cancellation outcome is unknown");
                    return failed(
                            status == 404 && !operation.equals("listSites")
                                    ? "notFound"
                                    : "providerRejected",
                            httpFailure(status),
                            message);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (IOException | BodyTooLargeException invalid) {
                    if (!isRead)
                        return retry(
                                FailureKind.PROTOCOL,
                                method.equals("DELETE")
                                        ? "site deletion receipt is contradictory"
                                        : "response was malformed or oversized");
                    if (invalid instanceof BodyTooLargeException)
                        return failed(
                                "invalidResponse",
                                FailureKind.RESPONSE_TOO_LARGE,
                                "response exceeded the configured limit");
                    return retry(FailureKind.AVAILABILITY, "response was interrupted");
                }
                try {
                    O value = decoder.decode(input, body);
                    if (NetlifyResponses.containsCredential(
                            NetlifyClient.JSON.valueToTree(value), token.reveal()))
                        throw new IOException("credential in response");
                    return QueryAttempt.branch(branch, value, Receipt.empty());
                } catch (IOException invalid) {
                    if (isRead)
                        return failed(
                                "invalidResponse", FailureKind.PROTOCOL, "response was malformed");
                    return retry(
                            FailureKind.PROTOCOL,
                            method.equals("DELETE")
                                    ? "site deletion receipt is contradictory"
                                    : "response was malformed");
                }
            }
        } catch (NetlifyClient.CredentialFailure unavailable) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "connection credentials are unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, "Netlify request failed");
        }
    }

    private boolean isDefiniteRefusal(ProviderHttpResponse response) {
        try {
            return NetlifyResponses.isDefiniteRefusal(
                    response.getStatusCode(), response.readBoundedBody(client.byteLimit()));
        } catch (IOException | BodyTooLargeException invalid) {
            return false;
        }
    }

    private static FailureKind httpFailure(int status) {
        switch (status) {
            case 400:
            case 422:
                return FailureKind.VALIDATION;
            case 401:
                return FailureKind.AUTHENTICATION;
            case 403:
                return FailureKind.AUTHORIZATION;
            case 404:
                return FailureKind.NOT_FOUND;
            default:
                return FailureKind.PROVIDER_REJECTION;
        }
    }

    private Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "netlify", operation, message);
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(branch, empty, Receipt.empty(), failure(kind, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, String message) {
        return QueryAttempt.retry(failure(kind, message), Duration.ZERO);
    }
}
