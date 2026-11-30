// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.IOException;
import java.time.Duration;

final class SendMessageOperation implements Mutation<SendMessageInput, SentMessage> {
    private static final SentMessage EMPTY = new SentMessage("");
    private final MailgunClient client;
    private final MutationDefinition definition =
            MailgunClient.definition("sendMessage", MutationDefinition.class);

    SendMessageOperation(MailgunClient client) {
        this.client = client;
        definition.validate();
    }

    @Override
    public MutationDefinition definition() {
        return definition;
    }

    @Override
    public String idempotencyKey(CallId id, SendMessageInput input) {
        return id.value();
    }

    @Override
    public MutationAttempt<SentMessage> invoke(Call call, SendMessageInput input)
            throws InterruptedException {
        MessageForm form;
        try {
            form = MessageForm.encode(input);
        } catch (IllegalArgumentException invalid) {
            return MutationAttempt.branch(
                    "defect",
                    EMPTY,
                    Receipt.empty(),
                    failure(FailureKind.VALIDATION, "Invalid message"));
        }
        Fence fence;
        try {
            fence =
                    new Fence(
                            call,
                            definition.getStepDefaults().getExecuteMethodTimeout(),
                            Fence.DEFAULT_WRITE_WINDOW_FRACTION,
                            call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return MutationAttempt.branch(
                    "defect",
                    EMPTY,
                    Receipt.empty(),
                    failure(FailureKind.LOCAL_DEFECT, "Invalid dispatch checkpoint"));
        }
        Receipt receipt = Receipt.newBuilder().callId(call.getId()).provider("mailgun").build();
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED)
            return retry(FailureKind.TRANSPORT, "Send checkpoint cannot be trusted", Duration.ZERO);
        String saved = decision.getMarker() == null ? "" : decision.getMarker().getProviderId();
        if (!saved.isEmpty()) return accepted(receipt, saved);
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED)
            return MutationAttempt.uncertain(
                    EMPTY,
                    failure(FailureKind.TRANSPORT, "Message may already be queued"),
                    receipt);
        int prior = decision.getMaximumPriorSends();
        boolean canRepeat = prior + 1 < call.getMaxSends();
        SendResponse response;
        try {
            response = fence.dispatch(deadline -> dispatch(call, input.domainName, form));
        } catch (MailgunClient.CredentialFailure unavailable) {
            Failure failure =
                    failure(FailureKind.AUTHENTICATION, "Mailgun credentials unavailable");
            return prior > 0
                    ? MutationAttempt.uncertain(EMPTY, failure, receipt)
                    : MutationAttempt.branch("defect", EMPTY, receipt, failure);
        } catch (DispatchNotAllowedException
                | CheckpointException
                | InsufficientAttemptTimeException unavailable) {
            return retry(
                    FailureKind.AVAILABILITY, "Dispatch checkpoint unavailable", Duration.ZERO);
        } catch (IOException | AddressRefusalException unavailable) {
            if (unavailable instanceof AddressRefusalException
                    || unavailable instanceof ProviderTransportException
                            && ((ProviderTransportException) unavailable).isProvablyNotSent())
                return canResend(fence)
                        ? retry(
                                FailureKind.TRANSPORT,
                                "Mailgun send did not reach the provider",
                                Duration.ZERO)
                        : checkpointUnavailable();
            return unknown(canRepeat, receipt, FailureKind.TRANSPORT, Duration.ZERO);
        }
        int status = response.status;
        if (status == 429 || status == 503) {
            if (!canResend(fence)) return checkpointUnavailable();
            return retry(
                    status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                    "Mailgun temporarily refused the send",
                    response.delay);
        }
        if (response.oversized)
            return retry(
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Send response exceeded the limit",
                    Duration.ZERO);
        if (status == 200 || status == 202) {
            String id;
            try {
                id = SendReply.confirmedId(response.body);
            } catch (IOException | IllegalArgumentException invalid) {
                return unknown(canRepeat, receipt, FailureKind.PROTOCOL, Duration.ZERO);
            }
            try {
                fence.recordProviderId(id);
            } catch (CheckpointException | DispatchNotAllowedException unavailable) {
                return checkpointUnavailable();
            }
            return accepted(receipt, id);
        }
        if (SendReply.refuses(status, response.body)) {
            Failure refused =
                    failure(FailureKind.PROVIDER_REJECTION, "Mailgun rejected the message");
            if (prior > 0) return MutationAttempt.uncertain(EMPTY, refused, receipt);
            return canResend(fence)
                    ? MutationAttempt.branch("providerRejected", EMPTY, receipt, refused)
                    : checkpointUnavailable();
        }
        return unknown(canRepeat, receipt, FailureKind.TRANSPORT, response.delay);
    }

    private SendResponse dispatch(Call call, String domain, MessageForm form)
            throws IOException, InterruptedException {
        try (ProviderHttpResponse reply =
                client.send(
                        call,
                        "POST",
                        "/v3/" + domain + "/messages",
                        form.bytes(),
                        "multipart/form-data; boundary=" + form.boundary)) {
            int status = reply.getStatusCode();
            Duration delay = MailgunClient.retryDelay(reply);
            try {
                return new SendResponse(
                        status, delay, reply.readBoundedBody(client.byteLimit()), false);
            } catch (BodyTooLargeException limit) {
                return new SendResponse(status, delay, new byte[0], true);
            } catch (IOException interrupted) {
                return new SendResponse(
                        status == 429 || status == 503 ? status : 0, delay, new byte[0], false);
            }
        }
    }

    private static final class SendResponse {
        final int status;
        final Duration delay;
        final byte[] body;
        final boolean oversized;

        SendResponse(int status, Duration delay, byte[] body, boolean oversized) {
            this.status = status;
            this.delay = delay;
            this.body = body;
            this.oversized = oversized;
        }
    }

    private static boolean canResend(Fence fence) {
        try {
            fence.recordCanResend();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            return false;
        }
    }

    private static Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "mailgun", "sendMessage", message);
    }

    private static MutationAttempt<SentMessage> checkpointUnavailable() {
        return retry(FailureKind.AVAILABILITY, "Send checkpoint unavailable", Duration.ZERO);
    }

    private static MutationAttempt<SentMessage> accepted(Receipt receipt, String id) {
        return MutationAttempt.branch(
                "sent",
                new SentMessage(id),
                receipt.toBuilder().providerObjectId(id).build(),
                null);
    }

    private static MutationAttempt<SentMessage> retry(
            FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(failure(kind, message), delay);
    }

    private static MutationAttempt<SentMessage> unknown(
            boolean canRepeat, Receipt receipt, FailureKind kind, Duration delay) {
        Failure unknown = failure(kind, "Message delivery unconfirmed");
        return canRepeat
                ? MutationAttempt.retry(unknown, delay)
                : MutationAttempt.uncertain(EMPTY, unknown, receipt);
    }
}
