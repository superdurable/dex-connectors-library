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

final class SendGroupRobotMessageOperation
        implements Mutation<SendGroupRobotMessageInput, SentGroupRobotMessage> {
    private static final String ID = "sendGroupRobotMessage", ACCEPTED = "errcode-0";
    private static final Pattern KEY = Pattern.compile("[A-Za-z0-9-]{8,64}");
    private static final SentGroupRobotMessage EMPTY = new SentGroupRobotMessage("", 0);
    private final WeComClient client;
    private final MutationDefinition definition =
            WeComClient.definition(ID, MutationDefinition.class);

    SendGroupRobotMessageOperation(WeComClient client) {
        this.client = client;
        definition.validate();
    }

    public MutationDefinition definition() {
        return definition;
    }

    public String idempotencyKey(CallId id, SendGroupRobotMessageInput input) {
        return id.value();
    }

    public MutationAttempt<SentGroupRobotMessage> invoke(
            Call call, SendGroupRobotMessageInput input) throws InterruptedException {
        if (input == null || !input.valid())
            return failed("defect", FailureKind.VALIDATION, "Invalid group robot message");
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
        if (decision.getMarker() != null && ACCEPTED.equals(decision.getMarker().getProviderId()))
            return sent(input);
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED)
            return uncertain(FailureKind.TRANSPORT, "WeCom post may already exist");
        boolean prior = decision.getMaximumPriorSends() > 0,
                repeat = decision.getMaximumPriorSends() + 1 < call.getMaxSends();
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
            if (!prior) notSent(fence);
            return retry(
                    FailureKind.AUTHENTICATION,
                    "WeCom credentials temporarily unavailable",
                    Duration.ZERO);
        }
        if (material == null || !material.hasRequiredFields())
            return local(fence, prior, FailureKind.AUTHENTICATION);
        if (!"group-robot".equals(material.method))
            return local(fence, prior, FailureKind.VALIDATION);
        if (!KEY.matcher(material.webhookKey.reveal()).matches())
            return local(fence, prior, FailureKind.AUTHENTICATION);
        ProviderHttpRequest request;
        try {
            request =
                    client.robotRequest(
                            material.webhookKey.reveal(),
                            WeComClient.JSON.writeValueAsBytes(input.body()));
        } catch (IOException invalid) {
            return local(fence, prior, FailureKind.LOCAL_DEFECT);
        }
        WeComReply reply;
        try {
            reply =
                    fence.dispatch(
                            deadline -> {
                                try (ProviderHttpResponse response = client.send(request)) {
                                    return WeComReply.read(response, client.byteLimit());
                                }
                            });
        } catch (DispatchNotAllowedException
                | CheckpointException
                | InsufficientAttemptTimeException unavailable) {
            return retry(FailureKind.TRANSPORT, "WeCom post did not start", Duration.ZERO);
        } catch (IOException | AddressRefusalException error) {
            if (error instanceof AddressRefusalException
                    || error instanceof ProviderTransportException
                            && ((ProviderTransportException) error).isProvablyNotSent()) {
                canResend(fence);
                return retry(
                        FailureKind.TRANSPORT,
                        "WeCom was unreachable before posting",
                        Duration.ZERO);
            }
            return unknown(repeat, FailureKind.TRANSPORT, Duration.ZERO);
        }
        if (reply.status == 429 || reply.status == 503) {
            canResend(fence);
            return retry(
                    reply.status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                    "WeCom temporarily refused the post",
                    reply.delay);
        }
        if (WeComReply.definiteRefusal(reply.status))
            return reply.readableRefusal()
                    ? refused(
                            fence,
                            prior,
                            FailureKind.PROVIDER_REJECTION,
                            "WeCom rejected HTTP " + reply.status)
                    : unknown(repeat, FailureKind.PROTOCOL, reply.delay);
        if (!WeComReply.success(reply.status))
            return unknown(repeat, FailureKind.AVAILABILITY, reply.delay);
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
        if (code == -1 || code == 45009 || code == 45033) {
            canResend(fence);
            return retry(
                    kind,
                    "WeCom deferred the post",
                    code == 45009 ? Duration.ofMinutes(1) : Duration.ZERO);
        }
        if (code != 0) {
            String reason = "WeCom rejected the post with errcode " + code;
            if (code == 60020)
                reason +=
                        "; add the Dex Worker's public egress IP to the application's 企业可信IP"
                            + " (Trusted Company IP)";
            return refused(fence, prior, kind, reason);
        }
        try {
            fence.recordProviderId(ACCEPTED);
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            /* A lost checkpoint leaves the existing send claim. */
        }
        return sent(input);
    }

    private static MutationAttempt<SentGroupRobotMessage> sent(SendGroupRobotMessageInput input) {
        return MutationAttempt.branch(
                "sent",
                new SentGroupRobotMessage(input.messageType, input.size()),
                Receipt.empty(),
                null);
    }

    private static void canResend(Fence fence) {
        try {
            fence.recordCanResend();
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            /* The existing claim still counts as a send. */
        }
    }

    private static void notSent(Fence fence) {
        try {
            fence.recordNotSent();
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            /* An unwritten checkpoint preserves the previous marker. */
        }
    }

    private static MutationAttempt<SentGroupRobotMessage> local(
            Fence fence, boolean prior, FailureKind kind) {
        if (prior) return uncertain(kind, "An earlier post may have succeeded");
        notSent(fence);
        return failed("defect", kind, "Invalid WeCom group robot credentials or request");
    }

    private static MutationAttempt<SentGroupRobotMessage> refused(
            Fence fence, boolean prior, FailureKind kind, String message) {
        if (prior) return uncertain(kind, message);
        canResend(fence);
        return failed("providerRejected", kind, message);
    }

    private static MutationAttempt<SentGroupRobotMessage> unknown(
            boolean repeat, FailureKind kind, Duration delay) {
        return repeat
                ? retry(kind, "WeCom post outcome unknown", delay)
                : uncertain(kind, "WeCom post outcome unknown");
    }

    private static Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "wecom", ID, message);
    }

    private static MutationAttempt<SentGroupRobotMessage> uncertain(
            FailureKind kind, String message) {
        return MutationAttempt.uncertain(EMPTY, failure(kind, message), Receipt.empty());
    }

    private static MutationAttempt<SentGroupRobotMessage> failed(
            String branch, FailureKind kind, String message) {
        return MutationAttempt.branch(branch, EMPTY, Receipt.empty(), failure(kind, message));
    }

    private static MutationAttempt<SentGroupRobotMessage> retry(
            FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(failure(kind, message), delay);
    }
}
