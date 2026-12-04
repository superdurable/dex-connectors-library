// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

final class SendMessageOperation<I extends MessageInput> implements Mutation<I, SentMessage> {
    private static final SentMessage EMPTY = new SentMessage("");
    private final WhatsAppClient client;
    private final String operation;
    private final MutationDefinition definition;

    SendMessageOperation(WhatsAppClient client, String operation) {
        this.client = client;
        this.operation = operation;
        this.definition = WhatsAppClient.definition(operation, MutationDefinition.class);
        definition.validate();
    }

    public MutationDefinition definition() {
        return definition;
    }

    public String idempotencyKey(CallId id, I input) {
        return id.value();
    }

    public MutationAttempt<SentMessage> invoke(Call call, I input) throws InterruptedException {
        ObjectNode payload = input == null ? null : input.payload();
        if (payload == null)
            return failed("defect", FailureKind.VALIDATION, "Invalid WhatsApp message");
        byte[] body =
                payload.toString()
                        .replace("&", "\\u0026")
                        .replace("<", "\\u003c")
                        .replace(">", "\\u003e")
                        .replace("\u2028", "\\u2028")
                        .replace("\u2029", "\\u2029")
                        .getBytes(StandardCharsets.UTF_8);
        if (body.length > 65536)
            return failed("defect", FailureKind.VALIDATION, "Message request exceeds 65536 bytes");
        Fence fence;
        try {
            fence =
                    new Fence(
                            call,
                            definition.getStepDefaults().getExecuteMethodTimeout(),
                            Fence.DEFAULT_WRITE_WINDOW_FRACTION,
                            call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.LOCAL_DEFECT, "Meta dispatch fence unavailable");
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED)
            return retry(
                    FailureKind.AVAILABILITY, "Meta dispatch checkpoint unreadable", Duration.ZERO);
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED
                || decision.getKind() == DecisionKind.READ_BACK_THEN_RESEND_ALLOWED) {
            if (decision.getMarker() != null
                    && GraphReply.validMessageId(decision.getMarker().getProviderId()))
                return accepted(decision.getMarker().getProviderId());
            if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED)
                return uncertain(FailureKind.TRANSPORT, "Earlier message may have been sent");
        }
        boolean prior = decision.getMaximumPriorSends() > 0,
                repeat = decision.getMaximumPriorSends() + 1 < call.getMaxSends();
        SecretString token;
        try {
            token = client.resolve(call);
        } catch (ObjectNotFoundException
                | ReauthorizationRequiredException
                | ConnectionNotSelectedException
                | CredentialBrokerRejectedException
                | IllegalArgumentException terminal) {
            return credentialFailure(fence, prior, true);
        } catch (IOException | RuntimeException unavailable) {
            return credentialFailure(fence, prior, false);
        }
        if (token == null || !ProviderHttp.isHeaderSafeCredential(token.reveal()))
            return credentialFailure(fence, prior, true);
        ProviderHttpRequest request = client.messageRequest(input.sender(), token.reveal(), body);
        Reply reply;
        try {
            reply = fence.dispatch(deadline -> exchange(request));
        } catch (DispatchNotAllowedException
                | CheckpointException
                | InsufficientAttemptTimeException unavailable) {
            return retry(FailureKind.TRANSPORT, "Meta dispatch did not start", Duration.ZERO);
        } catch (IOException | AddressRefusalException error) {
            if (error instanceof AddressRefusalException
                    || error instanceof ProviderTransportException
                            && ((ProviderTransportException) error).isProvablyNotSent()) {
                recordCanResend(fence);
                return retry(
                        FailureKind.TRANSPORT, "Meta unreachable before sending", Duration.ZERO);
            }
            return unknown(repeat, FailureKind.TRANSPORT, Duration.ZERO);
        }
        FailureKind graphError =
                reply.status >= 400 && reply.status < 500 && reply.body != null
                        ? GraphReply.retryKind(reply.body)
                        : null;
        boolean limited = reply.status == 429 || graphError == FailureKind.RATE_LIMIT;
        if (limited || reply.status == 503) {
            if (!recordCanResend(fence))
                return retry(
                        FailureKind.AVAILABILITY,
                        "Meta retry checkpoint unavailable",
                        Duration.ZERO);
            return retry(
                    limited ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                    "Meta did not process the send",
                    reply.delay);
        }
        GraphReply confirmation = reply.body == null ? null : GraphReply.confirmation(reply.body);
        if (reply.status >= 200 && reply.status < 300) {
            if (reply.body == null)
                return uncertain(FailureKind.TRANSPORT, "Meta acceptance body unreadable");
            if (confirmation == null
                    || !confirmation.complete()
                    || confirmation.messageId().contains(token.reveal()))
                return uncertain(FailureKind.PROTOCOL, "Meta acceptance confirmation incomplete");
            try {
                fence.recordProviderId(confirmation.messageId());
            } catch (CheckpointException | DispatchNotAllowedException unavailable) {
                /* An unwritten acceptance leaves the send claim. */
            }
            return accepted(confirmation.messageId());
        }
        if (confirmation != null)
            return uncertain(FailureKind.PROTOCOL, "Contradictory Meta send confirmation");
        if (reply.body != null && graphError == null && definiteRefusal(reply.status)) {
            FailureKind kind =
                    reply.status == 401
                            ? FailureKind.AUTHENTICATION
                            : reply.status == 403
                                    ? FailureKind.AUTHORIZATION
                                    : FailureKind.PROVIDER_REJECTION;
            if (prior) return uncertain(kind, "Earlier message may have been sent");
            recordCanResend(fence);
            return failed("providerRejected", kind, "Meta refused the message");
        }
        return unknown(repeat, FailureKind.AVAILABILITY, reply.delay);
    }

    private Reply exchange(ProviderHttpRequest request) throws IOException, InterruptedException {
        try (ProviderHttpResponse response = client.send(request)) {
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (IOException unreadable) {
                body = null;
            }
            return new Reply(response.getStatusCode(), WhatsAppClient.retryDelay(response), body);
        }
    }

    private static final class Reply {
        final int status;
        final Duration delay;
        final byte[] body;

        Reply(int status, Duration delay, byte[] body) {
            this.status = status;
            this.delay = delay;
            this.body = body;
        }
    }

    private MutationAttempt<SentMessage> credentialFailure(
            Fence fence, boolean prior, boolean terminal) {
        if (!prior) {
            try {
                fence.recordNotSent();
            } catch (CheckpointException | DispatchNotAllowedException unavailable) {
                /* Keep the previous marker. */
            }
        }
        if (!terminal)
            return retry(
                    prior ? FailureKind.AUTHENTICATION : FailureKind.AVAILABILITY,
                    "Meta credentials temporarily unavailable",
                    Duration.ZERO);
        return prior
                ? uncertain(FailureKind.AUTHENTICATION, "Earlier message may have been sent")
                : failed("defect", FailureKind.AUTHENTICATION, "Invalid Meta credentials");
    }

    private static boolean recordCanResend(Fence fence) {
        try {
            fence.recordCanResend();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            return false;
        }
    }

    private static boolean definiteRefusal(int status) {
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

    private static MutationAttempt<SentMessage> accepted(String id) {
        return MutationAttempt.branch("sent", new SentMessage(id), Receipt.empty(), null);
    }

    private Failure failure(FailureKind kind, String text) {
        return new Failure(kind, "whatsapp-business", operation, text);
    }

    private MutationAttempt<SentMessage> retry(FailureKind kind, String text, Duration delay) {
        return MutationAttempt.retry(failure(kind, text), delay);
    }

    private MutationAttempt<SentMessage> uncertain(FailureKind kind, String text) {
        return MutationAttempt.uncertain(EMPTY, failure(kind, text), Receipt.empty());
    }

    private MutationAttempt<SentMessage> unknown(boolean repeat, FailureKind kind, Duration delay) {
        return repeat
                ? retry(kind, "Meta message outcome unknown", delay)
                : uncertain(kind, "Meta send cap reached after an unknown outcome");
    }

    private MutationAttempt<SentMessage> failed(String branch, FailureKind kind, String text) {
        return MutationAttempt.branch(branch, EMPTY, Receipt.empty(), failure(kind, text));
    }
}
