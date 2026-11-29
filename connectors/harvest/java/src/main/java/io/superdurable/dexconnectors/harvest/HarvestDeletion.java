// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.function.*;

final class HarvestDeletion<I, O> implements Mutation<I, O> {
    private final HarvestClient client;
    private final String operation, collection, suffix;
    private final ToLongFunction<I> getId;
    private final LongFunction<O> result;
    private final MutationDefinition definition;

    HarvestDeletion(
            HarvestClient client,
            String operation,
            String collection,
            String suffix,
            ToLongFunction<I> getId,
            LongFunction<O> result) {
        this.client = client;
        this.operation = operation;
        this.collection = collection;
        this.suffix = suffix;
        this.getId = getId;
        this.result = result;
        this.definition = HarvestClient.definition(operation, MutationDefinition.class);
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
        long id = input == null ? 0 : getId.applyAsLong(input);
        if (id <= 0) return failed("defect", FailureKind.VALIDATION, "Harvest ID must be positive");
        try {
            SecretString key = client.resolveCredentials(call);
            try (ProviderHttpResponse response =
                    client.send("DELETE", key, collection + "/" + id + suffix)) {
                int status = response.getStatusCode();
                switch (status) {
                    case 200:
                    case 204:
                        return deleted(id);
                    case 429:
                    case 503:
                        return retry(
                                status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                                "Harvest deferred the deletion",
                                ProviderHttp.parseRetryAfter(
                                        response.getHeaders().first("Retry-After"), Instant.now()));
                    case 400:
                    case 401:
                    case 403:
                    case 404:
                    case 411:
                    case 413:
                    case 414:
                    case 415:
                    case 422:
                        if (HarvestRecords.isDefiniteRefusal(response, client.byteLimit())) {
                            if (status != 404)
                                return failed(
                                        "providerRejected",
                                        FailureKind.PROVIDER_REJECTION,
                                        "Harvest rejected the deletion");
                            if (call.getContext() != null && call.getContext().getAttempt() > 1)
                                return deleted(id);
                            return failed(
                                    "notFound",
                                    FailureKind.NOT_FOUND,
                                    "Harvest record was not found");
                        }
                        break;
                    default:
                        if (status < 400)
                            return retry(
                                    FailureKind.PROTOCOL,
                                    "Unexpected Harvest deletion status",
                                    Duration.ZERO);
                }
                return retry(
                        FailureKind.AVAILABILITY,
                        "Harvest deletion outcome is unknown",
                        Duration.ZERO);
            }
        } catch (HarvestClient.CredentialFailure unavailable) {
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid Harvest credentials");
        } catch (IOException unavailable) {
            return retry(FailureKind.TRANSPORT, "Harvest request failed", Duration.ZERO);
        }
    }

    private MutationAttempt<O> deleted(long id) {
        return MutationAttempt.branch("deleted", result.apply(id), Receipt.empty(), null);
    }

    private MutationAttempt<O> failed(String branch, FailureKind kind, String message) {
        return MutationAttempt.branch(
                branch,
                result.apply(0),
                Receipt.empty(),
                new Failure(kind, "harvest", operation, message));
    }

    private MutationAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(new Failure(kind, "harvest", operation, message), delay);
    }
}
