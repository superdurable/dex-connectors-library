// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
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
                        if (isDefiniteRefusal(response)) {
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

    private boolean isDefiniteRefusal(ProviderHttpResponse response) {
        try {
            byte[] body = response.readBoundedBody(Math.min(client.byteLimit(), 65536));
            JsonNode envelope =
                    HarvestClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
            if (envelope == null
                    || !envelope.isObject()
                    || envelope.size() != 1
                    || !envelope.has("error")) return false;
            JsonNode error = envelope.get("error");
            if (error.isTextual()) {
                return error.textValue()
                        .codePoints()
                        .anyMatch(code ->
                                !(Character.isSpaceChar(code)
                                        || code >= 9 && code <= 13
                                        || code == 0x85));
            }
            JsonNode code = null, status = null;
            Iterator<Map.Entry<String, JsonNode>> fields = error.fields();
            while (fields.hasNext()) {
                Map.Entry<String, JsonNode> field = fields.next();
                if (field.getKey().equalsIgnoreCase("code")) code = field.getValue();
                if (field.getKey().equalsIgnoreCase("status")) status = field.getValue();
            }
            return code != null
                    && code.isIntegralNumber()
                    && code.canConvertToInt()
                    && code.intValue() == response.getStatusCode()
                    && status != null
                    && status.isTextual()
                    && !status.textValue().isEmpty();
        } catch (IOException | BodyTooLargeException invalid) {
            return false;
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
