// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.*;
import java.util.function.*;

final class LimitedRecordWrite<I, O> implements Mutation<I, O> {
    private final CloseClient client;
    private final MutationDefinition definition;
    private final String operation, collection, prefix, branch;
    private final Function<I, byte[]> encode;
    private final Function<I, String> draftId;
    private final Function<JsonNode, O> decode;
    private final Function<O, String> resultField;
    private final O empty;

    private LimitedRecordWrite(
            CloseClient client,
            String operation,
            String collection,
            String prefix,
            String branch,
            Function<I, byte[]> encode,
            Function<I, String> draftId,
            Function<JsonNode, O> decode,
            Function<O, String> resultField,
            O empty) {
        this.client = client;
        this.operation = operation;
        this.collection = collection;
        this.prefix = prefix;
        this.branch = branch;
        this.encode = encode;
        this.draftId = draftId;
        this.decode = decode;
        this.resultField = resultField;
        this.empty = empty;
        definition = CloseClient.definition(operation, MutationDefinition.class);
        definition.validate();
    }

    static <I, O> LimitedRecordWrite<I, O> create(
            CloseClient client,
            String operation,
            String collection,
            String prefix,
            String branch,
            Function<I, byte[]> encode,
            Function<JsonNode, O> decode,
            Function<O, String> identifier,
            O empty) {
        return new LimitedRecordWrite<>(
                client,
                operation,
                collection,
                prefix,
                branch,
                encode,
                null,
                decode,
                identifier,
                empty);
    }

    static <I, O> LimitedRecordWrite<I, O> sendDraft(
            CloseClient client,
            String operation,
            String collection,
            Function<I, String> draftId,
            Function<JsonNode, O> decode,
            Function<O, String> status,
            O empty) {
        return new LimitedRecordWrite<>(
                client,
                operation,
                collection,
                "acti_",
                "sent",
                i -> "{\"status\":\"outbox\"}".getBytes(StandardCharsets.UTF_8),
                draftId,
                decode,
                status,
                empty);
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
        String path;
        byte[] body;
        try {
            if (input == null) throw new IllegalArgumentException();
            path =
                    draftId == null
                            ? collection
                            : ReadPaths.detail(collection, draftId.apply(input), prefix);
            body = encode.apply(input);
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, "Invalid Close write input");
        }
        Fence fence;
        try {
            fence =
                    Fence.requiringDispatchCheckpoint(
                            call,
                            definition.getStepDefaults().getExecuteMethodTimeout(),
                            call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.LOCAL_DEFECT, "Invalid dispatch fence");
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED)
            return retry(FailureKind.TRANSPORT, "Dispatch checkpoint could not be trusted");
        int prior = decision.getMaximumPriorSends();
        SecretString key;
        try {
            key = client.resolveKey(call);
        } catch (IOException invalid) {
            return prior > 0
                    ? retry(FailureKind.TRANSPORT, "Earlier write remains unconfirmed")
                    : failed(
                            "defect",
                            FailureKind.AUTHENTICATION,
                            "Connection credentials unavailable");
        }
        String saved = decision.getMarker() == null ? "" : decision.getMarker().getProviderId();
        String lookup = null;
        if (draftId != null && prior > 0) lookup = path;
        if (draftId == null && !saved.isEmpty()) {
            try {
                lookup = ReadPaths.detail(collection, saved, prefix);
            } catch (IllegalArgumentException invalid) {
                return unknown(false, FailureKind.PROTOCOL, "Invalid saved provider ID");
            }
        }
        if (lookup != null) {
            Optional<MutationAttempt<O>> result = readBack(key, lookup);
            if (result.isPresent()) return result.get();
        }
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED)
            return unknown(false, FailureKind.TRANSPORT, "Earlier write cannot be confirmed");
        boolean canRepeat = prior + 1 < call.getMaxSends();
        ProviderHttpResponse response;
        try {
            response =
                    fence.dispatch(
                            deadline ->
                                    client.send(key, draftId == null ? "POST" : "PUT", path, body));
        } catch (CheckpointException
                | DispatchNotAllowedException
                | InsufficientAttemptTimeException unavailable) {
            return retry(FailureKind.AVAILABILITY, "Write was not dispatched");
        } catch (IOException | AddressRefusalException error) {
            if (error instanceof AddressRefusalException
                    || error instanceof ProviderTransportException
                            && ((ProviderTransportException) error).isProvablyNotSent()) {
                if (!recordCanResend(fence))
                    return retry(FailureKind.AVAILABILITY, "Dispatch checkpoint unavailable");
                return retry(FailureKind.TRANSPORT, "Write was not dispatched");
            }
            return unknown(canRepeat, FailureKind.TRANSPORT, "Write outcome is unknown");
        }
        try (ProviderHttpResponse reply = response) {
            int status = reply.getStatusCode();
            if (status == 429 || status == 503) {
                if (!recordCanResend(fence))
                    return retry(FailureKind.AVAILABILITY, "Retry checkpoint unavailable");
                return MutationAttempt.retry(
                        failure(
                                status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                                "Provider did not process write"),
                        CloseClient.retryDelay(reply));
            }
            if (status == 408 || status >= 500)
                return unknown(canRepeat, FailureKind.AVAILABILITY, "Write outcome is unknown");
            if (status != 200 && !(draftId == null && status == 201))
                return refusal(reply, fence, prior);
            byte[] bytes = reply.readBoundedBody(client.byteLimit());
            O value;
            try {
                value = decode(bytes);
            } catch (IOException | IllegalArgumentException invalid) {
                return unknown(canRepeat, FailureKind.PROTOCOL, "Provider did not confirm write");
            }
            if (!confirmed(value))
                return unknown(
                        canRepeat, FailureKind.PROTOCOL, "Provider did not confirm draft send");
            if (draftId == null) {
                try {
                    fence.recordProviderId(resultField.apply(value));
                } catch (CheckpointException | DispatchNotAllowedException ignored) {
                    /* The response already confirms creation. */
                }
            }
            return accepted(value);
        } catch (IOException | BodyTooLargeException interrupted) {
            return unknown(canRepeat, FailureKind.TRANSPORT, "Write response was interrupted");
        }
    }

    private Optional<MutationAttempt<O>> readBack(SecretString key, String path) {
        try (ProviderHttpResponse response = client.send(key, "GET", path, null)) {
            if (response.getStatusCode() == 404)
                return draftId == null
                        ? Optional.empty()
                        : Optional.of(
                                unknown(
                                        false,
                                        FailureKind.NOT_FOUND,
                                        "Draft disappeared after a possible send"));
            if (response.getStatusCode() == 200) {
                O value = decode(response.readBoundedBody(client.byteLimit()));
                return confirmed(value) ? Optional.of(accepted(value)) : Optional.empty();
            }
        } catch (IOException | IllegalArgumentException unavailable) {
            return Optional.of(retry(FailureKind.AVAILABILITY, "Write read-back unavailable"));
        }
        return Optional.of(retry(FailureKind.AVAILABILITY, "Write read-back unavailable"));
    }

    private MutationAttempt<O> refusal(ProviderHttpResponse response, Fence fence, int prior) {
        int status = response.getStatusCode();
        if (prior == 0
                && Arrays.asList(400, 401, 403, 404, 411, 413, 414, 415, 422).contains(status)) {
            try {
                WriteEnvelope envelope =
                        WriteEnvelope.parse(response.readBoundedBody(client.byteLimit()));
                if (envelope != null && envelope.confirmsRefusal()) {
                    if (!recordCanResend(fence))
                        return retry(FailureKind.AVAILABILITY, "Refusal checkpoint unavailable");
                    return failed(
                            "providerRejected",
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION,
                            "Provider rejected write");
                }
            } catch (IOException | BodyTooLargeException invalid) {
                return retry(FailureKind.TRANSPORT, "Write outcome is unknown");
            }
        }
        return retry(FailureKind.TRANSPORT, "Write outcome is unknown");
    }

    private boolean confirmed(O value) {
        return draftId == null
                || Arrays.asList("outbox", "sent").contains(resultField.apply(value));
    }

    private O decode(byte[] body) throws IOException {
        return decode.apply(CloseClient.JSON.readTree(new String(body, StandardCharsets.UTF_8)));
    }

    private static boolean recordCanResend(Fence fence) {
        try {
            fence.recordCanResend();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            return false;
        }
    }

    private Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "close", operation, message);
    }

    private MutationAttempt<O> accepted(O value) {
        return MutationAttempt.branch(branch, value, Receipt.empty(), null);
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
}
