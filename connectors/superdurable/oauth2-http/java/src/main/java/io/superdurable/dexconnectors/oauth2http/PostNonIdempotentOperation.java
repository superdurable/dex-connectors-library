// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class PostNonIdempotentOperation
        implements Mutation<PostNonIdempotentInput, SendRequestOutput> {
    private static final String OPERATION = "postNonIdempotent";
    private static final MutationDefinition DEFINITION = OAuth2HttpClient.definition(OPERATION);
    private static final double WRITE_WINDOW = 5.0 / 6.0;
    private static final int MAX_POSSIBLE_SENDS = 1;
    private static final SendRequestOutput EMPTY = new SendRequestOutput(0, "", "", false, false);
    private final OAuth2HttpClient client;

    PostNonIdempotentOperation(OAuth2HttpClient client) {
        this.client = client;
    }

    @Override
    public MutationDefinition definition() {
        return DEFINITION;
    }

    @Override
    public String idempotencyKey(CallId call, PostNonIdempotentInput input) {
        return call.value();
    }

    @Override
    public MutationAttempt<SendRequestOutput> invoke(Call call, PostNonIdempotentInput input)
            throws InterruptedException {
        RequestPlan plan;
        try {
            if (input == null) throw new IllegalArgumentException("POST request input is required");
            plan =
                    client.plan(
                            new SendRequestInput(
                                    "POST",
                                    input.path,
                                    input.url,
                                    input.query,
                                    input.headers,
                                    input.body,
                                    ""));
        } catch (IllegalArgumentException invalid) {
            return branch(
                    "defect", EMPTY, FailureKind.VALIDATION, invalid.getMessage(), Receipt.empty());
        }

        Fence fence;
        try {
            fence =
                    new Fence(
                            call,
                            DEFINITION.getStepDefaults().getExecuteMethodTimeout(),
                            WRITE_WINDOW,
                            MAX_POSSIBLE_SENDS);
        } catch (IllegalArgumentException invalid) {
            return branch(
                    "defect",
                    EMPTY,
                    FailureKind.LOCAL_DEFECT,
                    "The single-dispatch checkpoint is unavailable",
                    Receipt.empty());
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED)
            return retry(
                    FailureKind.AVAILABILITY,
                    "The single-dispatch checkpoint could not be read",
                    Duration.ZERO);
        if (decision.getKind() != DecisionKind.SEND_ALLOWED
                || decision.getMaximumPriorSends() >= MAX_POSSIBLE_SENDS) {
            return uncertain(
                    EMPTY,
                    FailureKind.TRANSPORT,
                    "An earlier attempt may have sent the POST",
                    HttpExchange.receipt(call, ""));
        }

        long deadline = System.nanoTime() + Duration.ofSeconds(25).toNanos();
        OAuth2HttpCredentials keys;
        try {
            keys = client.resolve(call);
            if (keys == null || !keys.hasAccess())
                throw new IllegalArgumentException("Invalid OAuth HTTP credentials");
        } catch (AddressRefusalException refused) {
            recordNotSent(fence);
            return branch(
                    "defect",
                    EMPTY,
                    FailureKind.VALIDATION,
                    "The configured token endpoint address is disallowed",
                    Receipt.empty());
        } catch (ReauthorizationRequiredException reauthorize) {
            recordNotSent(fence);
            return branch(
                    "rejected",
                    EMPTY,
                    FailureKind.AUTHENTICATION,
                    "The OAuth authorization must be renewed in Dex Web Connections",
                    Receipt.empty());
        } catch (ConnectionNotSelectedException
                | CredentialBrokerRejectedException
                | ObjectNotFoundException
                | IllegalArgumentException invalid) {
            recordNotSent(fence);
            return branch(
                    "defect",
                    EMPTY,
                    FailureKind.AUTHENTICATION,
                    "The connection's credentials are unavailable or unusable",
                    Receipt.empty());
        } catch (IOException | RetryException unavailable) {
            if (!recordNotSent(fence))
                return retry(
                        FailureKind.AVAILABILITY,
                        "The no-send checkpoint could not be recorded",
                        Duration.ZERO);
            return retry(
                    FailureKind.AVAILABILITY,
                    "The OAuth access token could not be refreshed",
                    Duration.ZERO);
        }

        HttpExchange exchange;
        try {
            exchange = fence.dispatch(ignored -> client.exchange(call, plan, keys, deadline));
        } catch (CheckpointException | InsufficientAttemptTimeException didNotSend) {
            return retry(
                    FailureKind.AVAILABILITY, "The POST dispatch did not start", Duration.ZERO);
        } catch (DispatchNotAllowedException didNotSend) {
            return retry(
                    FailureKind.LOCAL_DEFECT,
                    "The single-dispatch checkpoint prohibited the POST",
                    Duration.ZERO);
        } catch (AddressRefusalException refused) {
            recordCanResend(fence);
            return branch(
                    "defect",
                    EMPTY,
                    FailureKind.VALIDATION,
                    "The configured API address is disallowed",
                    HttpExchange.receipt(call, ""));
        } catch (IllegalArgumentException invalid) {
            return retryUnprocessed(
                    fence, FailureKind.AVAILABILITY, "The POST could not be built", Duration.ZERO);
        } catch (ProviderTransportException unavailable) {
            if (unavailable.isProvablyNotSent())
                return retryUnprocessed(
                        fence, FailureKind.AVAILABILITY, "The POST was not sent", Duration.ZERO);
            return incomplete(call, keys, unavailable.getStatusCode(), unavailable.getHeaders());
        } catch (WriteWindowTimeoutException timeout) {
            return incomplete(call, keys, timeout.getObservedStatus(), null);
        } catch (IOException unavailable) {
            return incomplete(call, keys, null, null);
        }
        return classify(call, fence, keys, exchange, deadline);
    }

    private MutationAttempt<SendRequestOutput> classify(
            Call call,
            Fence fence,
            OAuth2HttpCredentials keys,
            HttpExchange exchange,
            long deadline)
            throws InterruptedException {
        int status = exchange.status;
        if (status == 429 || status == 503) {
            FailureKind kind = status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY;
            return retryUnprocessed(
                    fence, kind, "The API deferred the POST", exchange.retryDelay());
        }
        List<String> secrets = keys.secrets();
        SendRequestOutput output = exchange.output(secrets);
        Receipt receipt = exchange.receipt(call, secrets);
        if (status >= 200 && status < 300)
            return MutationAttempt.branch("completed", output, receipt, null);
        if (status == 401 && refreshAllowsRetry(call, keys, deadline))
            return retryUnprocessed(
                    fence,
                    FailureKind.AUTHENTICATION,
                    "The POST was refused and the OAuth renewal can proceed",
                    Duration.ZERO);
        if (HttpExchange.isDefiniteRefusal(status)) {
            recordCanResend(fence);
            return branch(
                    "rejected",
                    output,
                    HttpExchange.rejectionKind(status),
                    "The API answered HTTP " + status,
                    receipt);
        }
        FailureKind kind =
                status >= 500 ? FailureKind.AVAILABILITY : HttpExchange.rejectionKind(status);
        return uncertain(
                output,
                kind,
                "The API answered HTTP " + status + " without confirming the POST outcome",
                receipt);
    }

    private boolean refreshAllowsRetry(Call call, OAuth2HttpCredentials keys, long deadline)
            throws InterruptedException {
        if (deadline - System.nanoTime() <= 0) return true;
        try {
            OAuth2HttpCredentials replacement = client.resolveAfterRejection(call);
            return replacement != null
                    && replacement.hasAccess()
                    && !replacement.accessToken.reveal().equals(keys.accessToken.reveal());
        } catch (CredentialBrokerUnavailableException
                | ExchangePendingException
                | RefreshFailedException
                | OutcomeUnknownException
                | ObjectConflictException
                | RetryException temporarilyUnavailable) {
            return true;
        } catch (IOException
                | ReauthorizationRequiredException
                | RejectedCredentialNotRefreshedException
                | ConnectionNotSelectedException
                | CredentialBrokerRejectedException
                | IllegalArgumentException terminal) {
            return false;
        }
    }

    private static MutationAttempt<SendRequestOutput> incomplete(
            Call call, OAuth2HttpCredentials keys, Integer status, ProviderHttpHeaders headers) {
        HttpExchange partial =
                new HttpExchange(
                        status == null ? 0 : status,
                        headers == null ? ProviderHttpHeaders.EMPTY : headers,
                        new byte[0],
                        false);
        List<String> secrets = keys.secrets();
        return uncertain(
                partial.output(secrets),
                FailureKind.TRANSPORT,
                "The POST may have reached the API without a complete answer",
                partial.receipt(call, secrets));
    }

    private static MutationAttempt<SendRequestOutput> retryUnprocessed(
            Fence fence, FailureKind kind, String message, Duration delay) {
        if (!recordCanResend(fence))
            return retry(
                    FailureKind.AVAILABILITY,
                    "The retry checkpoint could not be recorded",
                    Duration.ZERO);
        return retry(kind, message, delay);
    }

    private static boolean recordNotSent(Fence fence) {
        try {
            fence.recordNotSent();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException ignored) {
            // No provider request was sent.
            return false;
        }
    }

    private static boolean recordCanResend(Fence fence) {
        try {
            fence.recordCanResend();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException ignored) {
            // The earlier claim prevents an unconfirmed resend.
            return false;
        }
    }

    private static MutationAttempt<SendRequestOutput> branch(
            String route,
            SendRequestOutput output,
            FailureKind kind,
            String message,
            Receipt receipt) {
        return MutationAttempt.branch(route, output, receipt, failure(kind, message));
    }

    private static MutationAttempt<SendRequestOutput> uncertain(
            SendRequestOutput output, FailureKind kind, String message, Receipt receipt) {
        return MutationAttempt.uncertain(output, failure(kind, message), receipt);
    }

    private static MutationAttempt<SendRequestOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(failure(kind, message), delay);
    }

    private static Failure failure(FailureKind kind, String message) {
        return new Failure(kind, OAuth2HttpClient.PROVIDER, OPERATION, message);
    }
}
