// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.*;
import java.time.Duration;

final class PublishMessageOperation implements Mutation<PublishMessageInput, PublishedMessage> {
    private static final PublishedMessage EMPTY = new PublishedMessage(false);
    private final RabbitMQClient client;
    private final MutationDefinition definition =
            RabbitMQClient.definition("publishMessage", MutationDefinition.class);

    PublishMessageOperation(RabbitMQClient client) {
        this.client = client;
        definition.validate();
    }

    public MutationDefinition definition() {
        return definition;
    }

    public String idempotencyKey(CallId id, PublishMessageInput input) {
        return id.value();
    }

    public MutationAttempt<PublishedMessage> invoke(Call call, PublishMessageInput input)
            throws InterruptedException {
        if (input == null
                || !RabbitMQClient.identity(input.virtualHost)
                || !RabbitMQClient.identity(input.routingKey)
                || !RabbitMQClient.bounded(input.exchange, 255)
                || !RabbitMQClient.bounded(input.payload, 1 << 20))
            return failed("defect", FailureKind.VALIDATION, "Invalid RabbitMQ publish input");
        Fence fence;
        try {
            fence =
                    new Fence(
                            call,
                            definition.getStepDefaults().getExecuteMethodTimeout(),
                            Fence.DEFAULT_WRITE_WINDOW_FRACTION,
                            call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.LOCAL_DEFECT, "Missing publish checkpoint");
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED) return checkpointUnavailable();
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED) return unknown(false);
        int prior = decision.getMaximumPriorSends();
        boolean canRepeat = prior + 1 < call.getMaxSends();
        String path =
                "/api/exchanges/"
                        + RabbitMQClient.segment(input.virtualHost)
                        + "/"
                        + RabbitMQClient.segment(input.exchange)
                        + "/publish";
        ObjectNode body = RabbitMQClient.JSON.createObjectNode();
        body.putObject("properties");
        body.put("routing_key", input.routingKey)
                .put("payload", input.payload)
                .put("payload_encoding", "string");
        ProviderHttpRequest request;
        try {
            request =
                    client.request(call, "POST", path, RabbitMQClient.JSON.writeValueAsBytes(body));
        } catch (RabbitMQClient.CredentialFailure invalid) {
            return prior > 0
                    ? unknown(canRepeat)
                    : failed(
                            "defect",
                            FailureKind.AUTHENTICATION,
                            "RabbitMQ credentials unavailable");
        } catch (IOException invalid) {
            return failed("defect", FailureKind.LOCAL_DEFECT, "Invalid RabbitMQ publish payload");
        }
        PublishReply reply;
        try {
            reply = fence.dispatch(deadline -> send(request));
        } catch (DispatchNotAllowedException
                | CheckpointException
                | InsufficientAttemptTimeException error) {
            return retry(FailureKind.TRANSPORT, "RabbitMQ message was not sent", Duration.ZERO);
        } catch (IOException | AddressRefusalException error) {
            if ((error instanceof AddressRefusalException
                            || error instanceof ProviderTransportException
                                    && ((ProviderTransportException) error).isProvablyNotSent())
                    && release(fence))
                return retry(
                        FailureKind.TRANSPORT,
                        "RabbitMQ unreachable before dispatch",
                        Duration.ZERO);
            return unknown(canRepeat);
        }
        return classify(reply, fence, prior, canRepeat);
    }

    private static final class PublishReply {
        final int status;
        final Duration delay;
        final ManagementReply body;

        PublishReply(int status, Duration delay, ManagementReply body) {
            this.status = status;
            this.delay = delay;
            this.body = body;
        }
    }

    private PublishReply send(ProviderHttpRequest request)
            throws IOException, InterruptedException {
        try (ProviderHttpResponse response = client.send(request)) {
            int status = response.getStatusCode();
            ManagementReply body = null;
            if (status != 429 && status != 408 && status < 500) {
                try {
                    body =
                            ManagementReply.read(
                                    response.readBoundedBody(client.byteLimit()),
                                    status == 200
                                            ? ManagementReply.Kind.PUBLISH
                                            : ManagementReply.Kind.REFUSAL);
                } catch (IOException invalid) {
                    return new PublishReply(status, Duration.ZERO, null);
                }
            }
            return new PublishReply(status, RabbitMQClient.retryDelay(response), body);
        }
    }

    private MutationAttempt<PublishedMessage> classify(
            PublishReply response, Fence fence, int prior, boolean canRepeat) {
        int status = response.status;
        if (status == 429 || status == 503) {
            if (!release(fence)) return checkpointUnavailable();
            return retry(
                    status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                    "RabbitMQ temporarily refused publish",
                    response.delay);
        }
        if (status == 408 || status >= 500) return unknown(canRepeat);
        ManagementReply reply = response.body;
        if (reply == null) return unknown(canRepeat);
        if (status == 200) {
            if (reply.routed == null || !reply.routed && prior > 0) return unknown(canRepeat);
            return MutationAttempt.branch(
                    reply.routed ? "published" : "unroutable",
                    new PublishedMessage(reply.routed),
                    Receipt.empty(),
                    null);
        }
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
                if (reply.error.isEmpty()) return unknown(canRepeat);
                if (!release(fence)) return checkpointUnavailable();
                if (prior == 0)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "RabbitMQ rejected HTTP " + status);
                break;
            default:
                break;
        }
        return unknown(canRepeat);
    }

    private static boolean release(Fence fence) {
        try {
            fence.recordCanResend();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            return false;
        }
    }

    private static MutationAttempt<PublishedMessage> checkpointUnavailable() {
        return retry(FailureKind.AVAILABILITY, "RabbitMQ checkpoint unavailable", Duration.ZERO);
    }

    private static Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "rabbitmq", "publishMessage", message);
    }

    private static MutationAttempt<PublishedMessage> failed(
            String branch, FailureKind kind, String message) {
        return MutationAttempt.branch(branch, EMPTY, Receipt.empty(), failure(kind, message));
    }

    private static MutationAttempt<PublishedMessage> retry(
            FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(failure(kind, message), delay);
    }

    private static MutationAttempt<PublishedMessage> unknown(boolean canRepeat) {
        Failure failure = failure(FailureKind.TRANSPORT, "RabbitMQ publish outcome unconfirmed");
        return canRepeat
                ? MutationAttempt.retry(failure, Duration.ZERO)
                : MutationAttempt.uncertain(EMPTY, failure, Receipt.empty());
    }
}
