// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.*;
import java.time.Duration;
import java.util.regex.Pattern;

final class SendApplicationMessageOperation
        implements Mutation<SendApplicationMessageInput, SentApplicationMessage> {
    private static final String ID = "sendApplicationMessage", ACCEPTED = "errcode-0";
    private static final Pattern CORP = Pattern.compile("[A-Za-z0-9]{4,64}"),
            AGENT = Pattern.compile("[1-9][0-9]{0,9}"),
            MESSAGE_ID = Pattern.compile("[A-Za-z0-9_=+/-]{1,128}");
    private static final SentApplicationMessage EMPTY = SentApplicationMessage.restored("");
    private final WeComClient client;
    private final MutationDefinition definition =
            WeComClient.definition(ID, MutationDefinition.class);

    SendApplicationMessageOperation(WeComClient client) {
        this.client = client;
        definition.validate();
    }

    public MutationDefinition definition() {
        return definition;
    }

    public String idempotencyKey(CallId id, SendApplicationMessageInput input) {
        return id.value();
    }

    public MutationAttempt<SentApplicationMessage> invoke(
            Call call, SendApplicationMessageInput input) throws InterruptedException {
        if (input == null || !input.valid())
            return failed("defect", FailureKind.VALIDATION, "Invalid application message");
        Fence fence;
        try {
            fence =
                    new Fence(
                            call,
                            definition.getStepDefaults().getExecuteMethodTimeout(),
                            Fence.DEFAULT_WRITE_WINDOW_FRACTION,
                            call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.LOCAL_DEFECT, "Missing WeCom dispatch checkpoint");
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED)
            return retry(
                    FailureKind.AVAILABILITY,
                    "WeCom dispatch checkpoint unreadable",
                    Duration.ZERO);
        if (decision.getMarker() != null && !decision.getMarker().getProviderId().isEmpty()) {
            String marker = decision.getMarker().getProviderId();
            return sent(SentApplicationMessage.restored(ACCEPTED.equals(marker) ? "" : marker));
        }
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED)
            return uncertain(FailureKind.TRANSPORT, "WeCom post may already exist");
        boolean prior = decision.getMaximumPriorSends() > 0,
                repeat = decision.getMaximumPriorSends() + 1 < call.getMaxSends();
        if (prior
                && !java.time.Instant.now()
                        .isBefore(
                                call.getContext()
                                        .getFirstAttemptAt()
                                        .plus(Duration.ofMinutes(230))))
            return uncertain(FailureKind.TRANSPORT, "WeCom duplicate-check resend window elapsed");
        WeComCredentials material;
        try {
            material = client.resolve(call);
        } catch (ObjectNotFoundException
                | ReauthorizationRequiredException
                | ConnectionNotSelectedException
                | CredentialBrokerRejectedException
                | IllegalArgumentException invalid) {
            return local(fence, prior, FailureKind.AUTHENTICATION);
        } catch (IOException | RuntimeException unavailable) {
            if (!prior) WeComClient.notSent(fence);
            return retry(
                    FailureKind.AUTHENTICATION,
                    "WeCom credentials temporarily unavailable",
                    Duration.ZERO);
        }
        if (material == null || !material.hasRequiredFields())
            return local(fence, prior, FailureKind.AUTHENTICATION);
        if (!"application".equals(material.method))
            return local(fence, prior, FailureKind.VALIDATION);
        if (!CORP.matcher(material.corpId).matches()
                || !AGENT.matcher(material.agentId).matches()
                || !ProviderHttp.isHeaderSafeCredential(material.corpSecret.reveal()))
            return local(fence, prior, FailureKind.AUTHENTICATION);
        WeComTokenCache.Slot slot = client.tokens.slot(material);
        String token;
        try {
            token = slot.resolve(client, material);
        } catch (WeComTokenCache.TokenFailure error) {
            if (!prior) WeComClient.notSent(fence);
            if (error.retry)
                return retry(
                        error.kind, "WeCom token request temporarily unavailable", Duration.ZERO);
            if (prior)
                return uncertain(
                        error.kind, "An earlier application message may have been delivered");
            return failed(
                    "providerRejected", error.kind, "WeCom rejected the application token request");
        }
        ProviderHttpRequest request =
                client.applicationRequest(token, input.body(Long.parseLong(material.agentId)));
        WeComReply reply;
        try {
            reply = client.dispatch(fence, request);
        } catch (DispatchNotAllowedException
                | CheckpointException
                | InsufficientAttemptTimeException unavailable) {
            return retry(FailureKind.TRANSPORT, "WeCom post did not start", Duration.ZERO);
        } catch (IOException | AddressRefusalException error) {
            if (error instanceof AddressRefusalException
                    || error instanceof ProviderTransportException
                            && ((ProviderTransportException) error).isProvablyNotSent()) {
                WeComClient.canResend(fence);
                return retry(
                        FailureKind.TRANSPORT,
                        "WeCom was unreachable before posting",
                        Duration.ZERO);
            }
            return unknown(repeat, FailureKind.TRANSPORT, Duration.ZERO);
        }
        if (reply.status == 429 || reply.status == 503) {
            WeComClient.canResend(fence);
            return retry(
                    reply.status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                    "WeCom temporarily refused the post",
                    Duration.ZERO);
        }
        if (WeComReply.definiteRefusal(reply.status))
            return reply.readableRefusal()
                    ? refused(
                            fence,
                            prior,
                            FailureKind.PROVIDER_REJECTION,
                            "WeCom rejected HTTP " + reply.status)
                    : unknown(repeat, FailureKind.PROTOCOL, Duration.ZERO);
        if (!WeComReply.success(reply.status))
            return unknown(repeat, FailureKind.AVAILABILITY, Duration.ZERO);
        if (reply.bodyFailure == FailureKind.TRANSPORT)
            return uncertain(FailureKind.TRANSPORT, "WeCom success response was interrupted");
        if (reply.bodyFailure != null) return unknown(repeat, reply.bodyFailure, Duration.ZERO);
        long code;
        try {
            code = WeComReply.parse(reply.body, false).code;
        } catch (IOException invalid) {
            return unknown(repeat, FailureKind.PROTOCOL, Duration.ZERO);
        }
        FailureKind kind = WeComReply.failureKind(code);
        if (code == 40014 || code == 41001 || code == 42001) {
            slot.invalidate(token);
            WeComClient.canResend(fence);
            return retry(kind, "WeCom rejected its cached token", Duration.ZERO);
        }
        if (code == -1 || code == 45009 || code == 45033) {
            WeComClient.canResend(fence);
            return retry(kind, "WeCom deferred the post", Duration.ZERO);
        }
        if (code != 0) {
            String reason = "WeCom rejected the post with errcode " + code;
            if (code == 60020)
                reason +=
                        "; add the Dex Worker's public egress IP to the application's 企业可信IP"
                                + " (Trusted Company IP)";
            return refused(fence, prior, kind, reason);
        }
        SentApplicationMessage output;
        try {
            output = SentApplicationMessage.decode(reply.body, token, material.corpSecret.reveal());
        } catch (IOException invalid) {
            return uncertain(
                    FailureKind.PROTOCOL,
                    "WeCom accepted the application message but returned invalid fields");
        }
        try {
            fence.recordProviderId(
                    MESSAGE_ID.matcher(output.messageId).matches() ? output.messageId : ACCEPTED);
        } catch (CheckpointException | DispatchNotAllowedException error) {
            /* A lost checkpoint leaves the existing send claim. */
        }
        return sent(output);
    }

    private static MutationAttempt<SentApplicationMessage> sent(SentApplicationMessage output) {
        return MutationAttempt.branch("sent", output, Receipt.empty(), null);
    }

    private static MutationAttempt<SentApplicationMessage> local(
            Fence fence, boolean prior, FailureKind kind) {
        if (prior) return uncertain(kind, "An earlier post may have succeeded");
        WeComClient.notSent(fence);
        return failed("defect", kind, "Invalid WeCom application credentials or request");
    }

    private static MutationAttempt<SentApplicationMessage> refused(
            Fence fence, boolean prior, FailureKind kind, String message) {
        if (prior) return uncertain(kind, message);
        WeComClient.canResend(fence);
        return failed("providerRejected", kind, message);
    }

    private static MutationAttempt<SentApplicationMessage> unknown(
            boolean repeat, FailureKind kind, Duration delay) {
        return repeat
                ? retry(kind, "WeCom post outcome unknown", delay)
                : uncertain(kind, "WeCom post outcome unknown");
    }

    private static Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "wecom", ID, message);
    }

    private static MutationAttempt<SentApplicationMessage> uncertain(
            FailureKind kind, String message) {
        return MutationAttempt.uncertain(EMPTY, failure(kind, message), Receipt.empty());
    }

    private static MutationAttempt<SentApplicationMessage> failed(
            String branch, FailureKind kind, String message) {
        return MutationAttempt.branch(branch, EMPTY, Receipt.empty(), failure(kind, message));
    }

    private static MutationAttempt<SentApplicationMessage> retry(
            FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(failure(kind, message), delay);
    }
}
