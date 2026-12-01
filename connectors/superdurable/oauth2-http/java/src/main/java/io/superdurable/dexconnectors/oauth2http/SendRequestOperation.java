// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.Duration;
import java.util.*;

final class SendRequestOperation implements Mutation<SendRequestInput, SendRequestOutput> {
    private static final String OPERATION = "sendRequest";
    private static final MutationDefinition DEFINITION = OAuth2HttpClient.definition(OPERATION);
    private static final SendRequestOutput EMPTY = new SendRequestOutput(0, "", "", false, false);
    private final OAuth2HttpClient client;

    SendRequestOperation(OAuth2HttpClient client) {
        this.client = client;
    }

    @Override
    public MutationDefinition definition() {
        return DEFINITION;
    }

    @Override
    public String idempotencyKey(CallId call, SendRequestInput input) {
        return call.value();
    }

    @Override
    public MutationAttempt<SendRequestOutput> invoke(Call call, SendRequestInput input)
            throws InterruptedException {
        RequestPlan plan;
        try {
            plan = client.plan(input);
        } catch (IllegalArgumentException invalid) {
            return MutationAttempt.branch(
                    "defect",
                    EMPTY,
                    Receipt.empty(),
                    failure(FailureKind.VALIDATION, invalid.getMessage()));
        }
        boolean priorWrite =
                plan.isWrite() && call.getContext() != null && call.getContext().getAttempt() > 1;
        long deadline = System.nanoTime() + Duration.ofSeconds(25).toNanos();
        OAuth2HttpCredentials credential;
        try {
            credential = client.resolve(call);
        } catch (AddressRefusalException refused) {
            return localFailure(
                    call,
                    priorWrite,
                    "defect",
                    FailureKind.VALIDATION,
                    "The configured token endpoint address is disallowed");
        } catch (ReauthorizationRequiredException reauthorize) {
            return localFailure(
                    call,
                    priorWrite,
                    "rejected",
                    FailureKind.AUTHENTICATION,
                    "The OAuth authorization must be renewed in Dex Web Connections");
        } catch (ConnectionNotSelectedException
                | CredentialBrokerRejectedException
                | ObjectNotFoundException
                | IllegalArgumentException invalid) {
            return localFailure(
                    call,
                    priorWrite,
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "The connection's credentials are unavailable or unusable");
        } catch (IOException | RetryException unavailable) {
            return retry(
                    FailureKind.AVAILABILITY,
                    "The OAuth access token could not be refreshed",
                    Duration.ZERO);
        }
        if (credential == null || !credential.hasAccess())
            return localFailure(
                    call,
                    priorWrite,
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "The connection's credentials are unavailable or unusable");

        List<String> secrets = new ArrayList<>(credential.secrets());
        HttpExchange exchange;
        try {
            exchange = client.exchange(call, plan, credential, deadline);
            if (exchange.status == 401 && deadline - System.nanoTime() > 0) {
                OAuth2HttpCredentials replacement = renewedCredential(call, credential);
                if (replacement != null) {
                    secrets.addAll(replacement.secrets());
                    exchange = client.exchange(call, plan, replacement, deadline);
                }
            }
        } catch (AddressRefusalException refused) {
            return localFailure(
                    call,
                    priorWrite,
                    "defect",
                    FailureKind.VALIDATION,
                    "The configured API address is disallowed");
        } catch (IllegalArgumentException invalid) {
            return retry(
                    FailureKind.AVAILABILITY, "The HTTP request could not be built", Duration.ZERO);
        } catch (IOException unavailable) {
            boolean notSent =
                    unavailable instanceof ProviderTransportException
                            && ((ProviderTransportException) unavailable).isProvablyNotSent();
            return retry(
                    notSent ? FailureKind.AVAILABILITY : FailureKind.TRANSPORT,
                    notSent ? "The API could not be reached" : "The API did not answer completely",
                    Duration.ZERO);
        }
        return classify(call, plan, exchange, secrets, priorWrite);
    }

    private OAuth2HttpCredentials renewedCredential(Call call, OAuth2HttpCredentials current)
            throws InterruptedException {
        try {
            OAuth2HttpCredentials candidate = client.resolveAfterRejection(call);
            if (candidate != null
                    && candidate.hasAccess()
                    && !candidate.accessToken.reveal().equals(current.accessToken.reveal()))
                return candidate;
        } catch (IOException
                | RetryException
                | ReauthorizationRequiredException
                | CredentialBrokerRejectedException
                | ConnectionNotSelectedException
                | IllegalArgumentException unavailable) {
            // Preserve the provider's 401 when renewal produced no replacement.
        }
        return null;
    }

    private static MutationAttempt<SendRequestOutput> classify(
            Call call,
            RequestPlan plan,
            HttpExchange exchange,
            List<String> secrets,
            boolean priorWrite) {
        int status = exchange.status;
        if (status >= 200 && status < 300)
            return MutationAttempt.branch(
                    "completed", exchange.output(secrets), exchange.receipt(call, secrets), null);
        boolean redirect = status >= 300 && status < 400;
        if (redirect && plan.isWrite())
            return retry(FailureKind.PROTOCOL, "The API redirected a write", exchange.retryDelay());
        Failure failure = failure(rejectionKind(status), "The API answered HTTP " + status);
        if (isDefiniteRefusal(status) && priorWrite)
            return MutationAttempt.uncertain(
                    exchange.output(secrets), failure, exchange.receipt(call, secrets));
        if (redirect || isDefiniteRefusal(status))
            return MutationAttempt.branch(
                    "rejected", exchange.output(secrets), exchange.receipt(call, secrets), failure);
        FailureKind kind =
                status == 408 || status == 429
                        ? FailureKind.RATE_LIMIT
                        : status >= 500 ? FailureKind.AVAILABILITY : rejectionKind(status);
        return retry(kind, "The API answered HTTP " + status, exchange.retryDelay());
    }

    private static boolean isDefiniteRefusal(int status) {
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

    private static FailureKind rejectionKind(int status) {
        switch (status) {
            case 401:
                return FailureKind.AUTHENTICATION;
            case 403:
                return FailureKind.AUTHORIZATION;
            case 404:
            case 410:
                return FailureKind.NOT_FOUND;
            case 409:
                return FailureKind.CONFLICT;
            case 400:
            case 422:
                return FailureKind.VALIDATION;
            default:
                return FailureKind.PROVIDER_REJECTION;
        }
    }

    private static MutationAttempt<SendRequestOutput> localFailure(
            Call call, boolean priorWrite, String branch, FailureKind kind, String message) {
        if (priorWrite)
            return MutationAttempt.uncertain(
                    EMPTY, failure(kind, message), HttpExchange.receipt(call, ""));
        return MutationAttempt.branch(branch, EMPTY, Receipt.empty(), failure(kind, message));
    }

    private static MutationAttempt<SendRequestOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(failure(kind, message), delay);
    }

    private static Failure failure(FailureKind kind, String message) {
        return new Failure(kind, OAuth2HttpClient.PROVIDER, OPERATION, message);
    }
}
