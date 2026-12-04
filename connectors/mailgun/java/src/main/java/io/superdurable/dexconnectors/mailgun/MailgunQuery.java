// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.Duration;
import java.util.function.Function;

final class MailgunQuery<I, O> implements Query<I, O> {
    private final MailgunClient client;
    private final String operation;
    private final O empty;
    private final QueryDefinition definition;

    private final Function<I, String> path;
    private final Function<byte[], O> decode;

    MailgunQuery(
            MailgunClient client,
            String operation,
            O empty,
            Function<I, String> path,
            Function<byte[], O> decode) {
        this.client = client;
        this.operation = operation;
        this.empty = empty;
        this.path = path;
        this.decode = decode;
        definition = MailgunClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        if (input == null) return failed("defect", FailureKind.VALIDATION, "Missing Mailgun input");
        String path;
        try {
            path = this.path.apply(input);
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, "Invalid Mailgun filters");
        }
        try (ProviderHttpResponse response = client.send(call, "GET", path, null)) {
            if (response.getStatusCode() != 200) return classify(response);
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "provider response exceeded configured limit");
            } catch (IOException interrupted) {
                return retry(
                        FailureKind.AVAILABILITY,
                        "provider response was interrupted",
                        Duration.ZERO);
            }
            try {
                return QueryAttempt.branch("listed", decode.apply(body), Receipt.empty());
            } catch (IllegalArgumentException invalid) {
                return failed(
                        "invalidResponse", FailureKind.PROTOCOL, "provider returned unusable JSON");
            }
        } catch (MailgunClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "connection credentials are unavailable");
        } catch (IOException | AddressRefusalException unavailable) {
            return retry(FailureKind.AVAILABILITY, "provider request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<O> classify(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT,
                    "provider rate limit",
                    MailgunClient.retryDelay(response));
        if (status == 408 || status >= 500)
            return retry(
                    FailureKind.AVAILABILITY,
                    "provider temporarily unavailable",
                    MailgunClient.retryDelay(response));
        return failed(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "provider rejected HTTP " + status);
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, empty, Receipt.empty(), new Failure(kind, "mailgun", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "mailgun", operation, message), delay);
    }
}
