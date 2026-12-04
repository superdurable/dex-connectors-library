// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.github.GitHubClient.RequestFailure;
import io.superdurable.dexconnectors.github.GitHubClient.Response;
import io.superdurable.dexconnectors.github.GitHubClient.Session;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressRefusalException;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderTransportException;
import io.superdurable.dexconnectors.sdk.singledispatch.CheckpointException;
import io.superdurable.dexconnectors.sdk.singledispatch.DecisionKind;
import io.superdurable.dexconnectors.sdk.singledispatch.DispatchDecision;
import io.superdurable.dexconnectors.sdk.singledispatch.DispatchNotAllowedException;
import io.superdurable.dexconnectors.sdk.singledispatch.Fence;
import io.superdurable.dexconnectors.sdk.singledispatch.InsufficientAttemptTimeException;
import io.superdurable.dexconnectors.sdk.singledispatch.Marker;
import io.superdurable.dexconnectors.sdk.singledispatch.WriteWindowTimeoutException;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import static io.superdurable.dexconnectors.github.GitHubIssueUpdates.isDefiniteRefusal;
import static io.superdurable.dexconnectors.github.GitHubIssueUpdates.refusal;
import static io.superdurable.dexconnectors.github.GitHubJson.trim;

final class GitHubIssueDispatch {
    private GitHubIssueDispatch() {}

    interface Creation<R, O> {
        String operation();
        String path();
        O requested();
        R record(Response response) throws RequestFailure;
        String providerId(R record);
        MutationAttempt<O> confirmed(R record, Receipt receipt);
        Match<R> readBack(Lookup lookup, String saved) throws RequestFailure, InterruptedException;
    }

    static <R, O> MutationAttempt<O> create(GitHubClient client, Call call, Creation<R, O> creation,
            byte[] payload, Duration timeout) throws InterruptedException {
        Fence fence;
        try {
            fence = new Fence(call, timeout, Fence.DEFAULT_WRITE_WINDOW_FRACTION, call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return localFailure(creation, false);
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED)
            return retry(creation.operation(), FailureKind.AVAILABILITY, Duration.ZERO);
        boolean possibleEarlierSend = decision.getKind() != DecisionKind.SEND_ALLOWED || decision.getMaximumPriorSends() > 0;
        Session session;
        try {
            session = client.openForWrite(call);
        } catch (RequestFailure credentialFailure) {
            if (possibleEarlierSend && !credentialFailure.branch.isEmpty())
                return uncertain(creation, credentialFailure.kind, credentialFailure.receipt);
            if (!possibleEarlierSend) {
                try {
                    fence.recordNotSent();
                } catch (RuntimeException checkpoint) {
                    if (credentialFailure.branch.isEmpty())
                        return retry(creation.operation(), FailureKind.AVAILABILITY, Duration.ZERO);
                    // A terminal credential failure ends the Step even when checkpointing fails.
                }
            }
            return credentialFailure.mutation(creation.operation(), creation.requested());
        }

        Lookup lookup = new Lookup(client, session);
        if (possibleEarlierSend) {
            Marker marker = decision.getMarker();
            String saved = marker != null && call.getId().equals(marker.getCallId()) ? marker.getProviderId() : "";
            try {
                Match<R> match = creation.readBack(lookup, saved);
                if (match.record != null) return confirmedReadBack(creation, match);
                if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED || !saved.isEmpty())
                    return uncertain(creation, FailureKind.AVAILABILITY, match.receipt);
            } catch (RequestFailure readFailure) {
                if (readFailure.branch.isEmpty())
                    return readFailure.mutation(creation.operation(), creation.requested());
                return uncertain(creation, FailureKind.AVAILABILITY, readFailure.receipt);
            }
        }
        return dispatch(call, creation, lookup, fence, payload, decision.getMaximumPriorSends() + 1, possibleEarlierSend);
    }

    private static <R, O> MutationAttempt<O> dispatch(Call call, Creation<R, O> creation,
            Lookup lookup, Fence fence, byte[] payload, int sendCount, boolean possibleEarlierSend) throws InterruptedException {
        Response response;
        CreateRequest sender = new CreateRequest(lookup.session, creation.path(), payload);
        try {
            response = fence.dispatch(sender::send);
        } catch (CheckpointException | InsufficientAttemptTimeException unavailable) {
            return retry(creation.operation(), FailureKind.AVAILABILITY, Duration.ZERO);
        } catch (DispatchNotAllowedException denied) {
            return localFailure(creation, possibleEarlierSend);
        } catch (AddressRefusalException notSent) {
            return unprocessed(creation, fence, FailureKind.TRANSPORT, Duration.ZERO);
        } catch (ProviderTransportException transport) {
            if (transport.isProvablyNotSent()) return unprocessed(creation, fence, FailureKind.TRANSPORT, Duration.ZERO);
            return reconcile(creation, lookup, FailureKind.TRANSPORT, sendCount < call.getMaxSends(), Receipt.empty());
        } catch (WriteWindowTimeoutException timeout) {
            if (timeout.getObservedStatus() == null)
                return reconcile(creation, lookup, FailureKind.TRANSPORT, sendCount < call.getMaxSends(), Receipt.empty());
            response = lookup.session.unreadable(timeout.getObservedStatus(), ProviderHttpHeaders.EMPTY);
        } catch (IOException transport) {
            return reconcile(creation, lookup, FailureKind.TRANSPORT, sendCount < call.getMaxSends(), Receipt.empty());
        }
        Receipt receipt = response.receipt();
        if (response.isSuccess()) {
            if (response.bodyFailure == null) {
                try {
                    R record = creation.record(response);
                    try {
                        fence.recordProviderId(creation.providerId(record));
                    } catch (RuntimeException checkpoint) {
                        // An existing claim remains available for read-back.
                    }
                    return creation.confirmed(record, receipt);
                } catch (RequestFailure unverified) {
                    // A successful HTTP status still proves the POST reached GitHub.
                }
            }
            return reconcileAccepted(creation, lookup, receipt);
        }
        RequestFailure terminal;
        try {
            lookup.client.classify(response, receipt);
            throw new IllegalStateException("Unexpected GitHub creation status");
        } catch (RequestFailure failure) {
            terminal = failure;
        }
        int status = response.status;
        if (terminal.kind == FailureKind.RATE_LIMIT || status == 503)
            return unprocessed(creation, fence, terminal.kind, terminal.delay);
        if (response.bodyFailure != null && status >= 400)
            return reconcile(creation, lookup, FailureKind.AVAILABILITY, sendCount < call.getMaxSends(), receipt);
        if (status == 401 && lookup.session.refreshRejectedCredential())
            return unprocessed(creation, fence, FailureKind.AUTHENTICATION, Duration.ZERO);
        if (isDefiniteRefusal(status)) {
            RequestFailure definite = refusal(status, terminal);
            if (sendCount > 1) return uncertain(creation, definite.kind, receipt);
            try {
                fence.recordCanResend();
            } catch (RuntimeException checkpoint) {
                return retry(creation.operation(), FailureKind.AVAILABILITY, Duration.ZERO);
            }
            return definite.mutation(creation.operation(), creation.requested());
        }
        return reconcile(creation, lookup, FailureKind.AVAILABILITY, sendCount < call.getMaxSends(), receipt);
    }

    private static <R, O> MutationAttempt<O> reconcileAccepted(Creation<R, O> creation, Lookup lookup, Receipt receipt)
            throws InterruptedException {
        try {
            Match<R> match = creation.readBack(lookup, "");
            if (match.record != null) return confirmedReadBack(creation, match);
        } catch (RequestFailure unreadable) {
            // GitHub already confirmed acceptance, so a lookup failure cannot authorize a resend.
        }
        return uncertain(creation, FailureKind.PROTOCOL, receipt);
    }

    private static <R, O> MutationAttempt<O> reconcile(Creation<R, O> creation, Lookup lookup,
            FailureKind kind, boolean belowCap, Receipt receipt) throws InterruptedException {
        try {
            Match<R> match = creation.readBack(lookup, "");
            if (match.record != null) return confirmedReadBack(creation, match);
        } catch (RequestFailure unavailable) {
            if (unavailable.branch.isEmpty()) return retry(creation.operation(), kind, unavailable.delay);
        }
        if (belowCap) return retry(creation.operation(), kind, Duration.ZERO);
        return uncertain(creation, kind, receipt);
    }

    private static <R, O> MutationAttempt<O> confirmedReadBack(Creation<R, O> creation, Match<R> match) {
        return creation.confirmed(match.record, match.receipt.toBuilder().putMetadata("foundByReadBack", "true").build());
    }

    private static <R, O> MutationAttempt<O> localFailure(Creation<R, O> operation, boolean possibleEarlierSend) {
        if (possibleEarlierSend) return uncertain(operation, FailureKind.LOCAL_DEFECT, Receipt.empty());
        return new RequestFailure("defect", FailureKind.LOCAL_DEFECT, Receipt.empty())
                .mutation(operation.operation(), operation.requested());
    }

    private static <R, O> MutationAttempt<O> unprocessed(Creation<R, O> operation, Fence fence,
            FailureKind kind, Duration delay) {
        try {
            fence.recordCanResend();
        } catch (RuntimeException checkpoint) {
            return retry(operation.operation(), FailureKind.AVAILABILITY, delay);
        }
        return retry(operation.operation(), kind, delay);
    }

    private static <O> MutationAttempt<O> retry(String operation, FailureKind kind, Duration delay) {
        return MutationAttempt.retry(failure(operation, kind), delay);
    }

    private static <R, O> MutationAttempt<O> uncertain(Creation<R, O> operation, FailureKind kind, Receipt receipt) {
        return MutationAttempt.uncertain(operation.requested(), failure(operation.operation(), kind), receipt);
    }

    private static Failure failure(String operation, FailureKind kind) {
        return new Failure(kind, GitHubClient.ID, operation, "GitHub creation could not be confirmed");
    }

    static String callMarker(Call call) {
        String digest = GoCompatibleJson.sha256Hex(call.getId().value().getBytes(StandardCharsets.UTF_8));
        return "<!-- dex-connector-call: " + digest + " -->";
    }

    static String markedBody(String body, String marker) throws RequestFailure {
        if (body.indexOf(0) >= 0 || body.codePointCount(0, body.length()) + marker.length() + 2 > 65_536
                || body.codePoints().anyMatch(code -> code >= 0xd800 && code <= 0xdfff))
            throw RequestFailure.invalidInput();
        return trim(body).isEmpty() ? marker : body + "\n\n" + marker;
    }

    static long savedNumber(String saved) throws RequestFailure {
        try {
            long number = Long.parseLong(saved);
            if (number > 0) return number;
        } catch (NumberFormatException invalid) {
            // The saved checkpoint is unusable.
        }
        throw RequestFailure.malformed(Receipt.empty());
    }

    static final class Match<R> {
        final R record;
        final Receipt receipt;

        Match(R record, Receipt receipt) {
            this.record = record;
            this.receipt = receipt;
        }
    }

    static final class Lookup {
        private final GitHubClient client;
        private final Session session;

        Lookup(GitHubClient client, Session session) {
            this.client = client;
            this.session = session;
        }

        Response read(String path, Map<String, List<String>> parameters) throws RequestFailure, InterruptedException {
            Response response;
            try {
                response = session.getForReadBack(path, parameters);
            } catch (RequestFailure failed) {
                if (!failed.branch.isEmpty()) throw failed;
                throw RequestFailure.retry(FailureKind.TRANSPORT, Duration.ZERO);
            }
            client.classify(response, response.receipt());
            return response;
        }

        String account() throws RequestFailure, InterruptedException {
            Response response = read("/user", Collections.emptyMap());
            GitHubJson fields = new GitHubJson(response.receipt());
            JsonNode row = fields.object(response.tryJson());
            String login = fields.text(row, "login");
            if (!GitHubQueries.isLogin(login)) throw RequestFailure.malformed(response.receipt());
            return login;
        }
    }

    private static final class CreateRequest {
        private final Session session;
        private final String path;
        private final byte[] payload;

        CreateRequest(Session session, String path, byte[] payload) {
            this.session = session;
            this.path = path;
            this.payload = payload;
        }

        Response send(java.time.Instant deadline) throws IOException {
            return session.create(path, payload, deadline);
        }
    }
}
