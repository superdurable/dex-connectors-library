// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.function.ToLongFunction;

final class HarvestCreation<I, O> implements Mutation<I, O> {
    private final HarvestClient client;
    private final String operation, path;
    private final HarvestQuery.Decoder<O> decode;
    private final O empty;
    private final ToLongFunction<O> identifier;
    private final MutationDefinition definition;

    HarvestCreation(
            HarvestClient client,
            String operation,
            String path,
            HarvestQuery.Decoder<O> decode,
            O empty,
            ToLongFunction<O> identifier) {
        this.client = client;
        this.operation = operation;
        this.path = path;
        this.decode = decode;
        this.empty = empty;
        this.identifier = identifier;
        this.definition = HarvestClient.definition(operation, MutationDefinition.class);
        definition.validate();
    }

    @Override
    public MutationDefinition definition() {
        return definition;
    }

    @Override
    public String idempotencyKey(CallId call, I input) {
        return call.value();
    }

    @Override
    public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
        byte[] body;
        try {
            body =
                    HarvestClient.JSON.writeValueAsBytes(
                            createFields(HarvestClient.JSON.valueToTree(input)));
        } catch (IOException | IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, "Invalid Harvest creation fields");
        }
        Fence fence;
        try {
            fence =
                    Fence.requiringDispatchCheckpoint(
                            call,
                            definition.getStepDefaults().getExecuteMethodTimeout(),
                            call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return failed(
                    "defect",
                    FailureKind.LOCAL_DEFECT,
                    "Harvest dispatch checkpoint is unavailable");
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED)
            return retry(FailureKind.TRANSPORT, "Cannot trust the prior create checkpoint");
        String id = decision.getMarker() == null ? "" : decision.getMarker().getProviderId();
        if (!id.isEmpty()) {
            Optional<O> result = recover(call, id);
            if (result.isPresent())
                return MutationAttempt.branch("created", result.get(), Receipt.empty(), null);
        }
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED)
            return MutationAttempt.uncertain(
                    empty,
                    failure(FailureKind.TRANSPORT, "Earlier Harvest creation cannot be confirmed"),
                    Receipt.empty());
        if (!id.isEmpty())
            return retry(FailureKind.TRANSPORT, "Created Harvest record is not visible");
        int prior = decision.getMaximumPriorSends();
        boolean canRepeat = prior + 1 < call.getMaxSends();
        SecretString key;
        try {
            key = client.resolveCredentials(call);
        } catch (IOException invalid) {
            return prior > 0
                    ? retry(
                            FailureKind.AUTHENTICATION,
                            "Cannot authenticate an unconfirmed creation")
                    : failed("defect", FailureKind.AUTHENTICATION, "Invalid Harvest credentials");
        }
        ProviderHttpResponse response;
        try {
            response = fence.dispatch(deadline -> client.send("POST", key, path, body));
        } catch (CheckpointException
                | InsufficientAttemptTimeException
                | DispatchNotAllowedException unavailable) {
            return retry(FailureKind.AVAILABILITY, "Harvest dispatch did not start");
        } catch (IOException | AddressRefusalException problem) {
            if (problem instanceof AddressRefusalException
                    || problem instanceof ProviderTransportException
                            && ((ProviderTransportException) problem).isProvablyNotSent()) {
                try {
                    fence.recordCanResend();
                    return retry(FailureKind.TRANSPORT, "Harvest request was not sent");
                } catch (CheckpointException | DispatchNotAllowedException unavailable) {
                    return unknown(
                            canRepeat, FailureKind.TRANSPORT, "Cannot checkpoint unsent request");
                }
            }
            return unknown(canRepeat, FailureKind.TRANSPORT, "Harvest creation outcome is unknown");
        }
        try (ProviderHttpResponse reply = response) {
            int status = reply.getStatusCode();
            if (status == 429 || status == 503) {
                try {
                    fence.recordCanResend();
                } catch (CheckpointException | DispatchNotAllowedException invalid) {
                    return retry(FailureKind.AVAILABILITY, "Cannot checkpoint deferred creation");
                }
                return MutationAttempt.retry(
                        failure(
                                status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                                "Harvest deferred creation"),
                        ProviderHttp.parseRetryAfter(
                                reply.getHeaders().first("Retry-After"), Instant.now()));
            }
            if (status >= 400) {
                if (prior == 0
                        && Arrays.asList(400, 401, 403, 404, 411, 413, 414, 415, 422)
                                .contains(status)
                        && HarvestRecords.isDefiniteRefusal(reply, client.byteLimit())) {
                    try {
                        fence.recordCanResend();
                    } catch (CheckpointException | DispatchNotAllowedException invalid) {
                        return retry(
                                FailureKind.AVAILABILITY, "Cannot checkpoint provider rejection");
                    }
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Harvest rejected the creation");
                }
                return unknown(
                        canRepeat, FailureKind.AVAILABILITY, "Harvest creation outcome is unknown");
            }
            if (status != 201)
                return unknown(
                        canRepeat, FailureKind.PROTOCOL, "Unexpected Harvest creation status");
            byte[] record = reply.readBoundedBody(client.byteLimit());
            O result;
            try {
                result = decodeRecord(record);
            } catch (IOException invalid) {
                return unknown(
                        canRepeat, FailureKind.PROTOCOL, "Invalid Harvest creation confirmation");
            }
            try {
                fence.recordProviderId(Long.toString(identifier.applyAsLong(result)));
            } catch (CheckpointException | DispatchNotAllowedException ignored) {
                /* The response confirms acceptance even if its ID cannot be checkpointed. */
            }
            return MutationAttempt.branch("created", result, Receipt.empty(), null);
        } catch (IOException | BodyTooLargeException interrupted) {
            return unknown(
                    canRepeat, FailureKind.TRANSPORT, "Harvest creation response was interrupted");
        }
    }

    private Optional<O> recover(Call call, String id) throws InterruptedException {
        if (!id.matches("[1-9][0-9]{0,18}")) return Optional.empty();
        try {
            Long.parseLong(id);
        } catch (NumberFormatException invalid) {
            return Optional.empty();
        }
        try (ProviderHttpResponse response =
                client.send("GET", client.resolveCredentials(call), path + "/" + id)) {
            if (response.getStatusCode() != 200) return Optional.empty();
            return Optional.of(decodeRecord(response.readBoundedBody(client.byteLimit())));
        } catch (IOException | BodyTooLargeException | AddressRefusalException unavailable) {
            return Optional.empty();
        }
    }

    private O decodeRecord(byte[] body) throws IOException {
        JsonNode record = HarvestClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
        if (record == null || !record.isObject()) throw new IOException("Missing Harvest record");
        return decode.read(record);
    }

    private Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "harvest", operation, message);
    }

    private MutationAttempt<O> failed(String branch, FailureKind kind, String message) {
        return MutationAttempt.branch(branch, empty, Receipt.empty(), failure(kind, message));
    }

    private MutationAttempt<O> retry(FailureKind kind, String message) {
        return MutationAttempt.retry(failure(kind, message), Duration.ZERO);
    }

    private MutationAttempt<O> unknown(boolean canRepeat, FailureKind kind, String message) {
        return canRepeat
                ? retry(kind, message)
                : MutationAttempt.uncertain(empty, failure(kind, message), Receipt.empty());
    }

    private ObjectNode createFields(JsonNode fields) {
        if (fields == null || !fields.isObject()) throw new IllegalArgumentException();
        ObjectNode payload = HarvestClient.JSON.createObjectNode();
        Iterator<Map.Entry<String, JsonNode>> it = fields.fields();
        while (it.hasNext()) {
            Map.Entry<String, JsonNode> pair = it.next();
            String name = pair.getKey();
            JsonNode value = pair.getValue();
            if (name.equals("lineItems")) {
                if (!value.isArray() || value.isEmpty() || value.size() > 100)
                    throw new IllegalArgumentException();
                ArrayNode lines = payload.putArray("line_items");
                for (JsonNode item : value) lines.add(createFields(item));
                continue;
            }
            if (value.isNull()) continue;
            if (!validField(name, value)
                    || name.equals("email")
                            && operation.equals("createUser")
                            && value.asText().isEmpty()) throw new IllegalArgumentException();
            if (value.isTextual() && value.textValue().isEmpty()) continue;
            String key =
                    name.equals("categoryId")
                            ? "expense_category_id"
                            : name.replaceAll("([A-Z])", "_$1").toLowerCase(Locale.ROOT);
            payload.set(key, value);
        }
        if (payload.has("due_date")
                && payload.has("payment_term")
                && !payload.get("payment_term").asText().equals("custom"))
            throw new IllegalArgumentException();
        if (payload.has("started_time")
                && minutes(payload.path("started_time").asText())
                        >= minutes(payload.path("ended_time").asText()))
            throw new IllegalArgumentException();
        return payload;
    }

    private static int minutes(String value) {
        if (!value.matches("[0-9]{1,2}:[0-9]{2}")) throw new IllegalArgumentException();
        String[] parts = value.split(":");
        int hours = Integer.parseInt(parts[0]), minutes = Integer.parseInt(parts[1]);
        if (hours > 23 || minutes > 59) throw new IllegalArgumentException();
        return hours * 60 + minutes;
    }

    private static boolean validField(String key, JsonNode value) {
        switch (key) {
            case "clientId":
            case "categoryId":
                return value.isIntegralNumber() && value.asLong() > 0;
            case "isBillable":
            case "taxed":
                return value.isBoolean();
            case "billBy":
                return Arrays.asList("Project", "Tasks", "People", "none").contains(value.asText());
            case "budgetBy":
                return Arrays.asList(
                                "project", "project_cost", "task", "task_fees", "person", "none")
                        .contains(value.asText());
            case "startedTime":
            case "endedTime":
                return minutes(value.asText()) >= 0;
            case "kind":
                return HarvestUpdate.validField("name", value);
            case "description":
                return value.asText().getBytes(StandardCharsets.UTF_8).length <= 5000;
            case "quantity":
            case "hours":
                return HarvestUpdate.validField("totalCost", value);
            case "unitPrice":
                return HarvestUpdate.validField("defaultHourlyRate", value);
            default:
                return HarvestUpdate.validField(key, value);
        }
    }
}
