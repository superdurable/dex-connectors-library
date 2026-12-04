// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.io.IOException;
import java.time.Duration;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.Function;
import java.util.regex.Pattern;

final class DraftDelivery {
    private static final Duration CONFIRMATION_DELAY = Duration.ofSeconds(3);
    private static final Pattern KEY_PATTERN = Pattern.compile("[A-Za-z0-9._:-]{1,128}");
    private static final String PHASE = "outlookMailSendPhase";
    private static final String DRAFT_ID = "outlookMailDraftMessageId";
    private static final String SEND_COUNT = "outlookMailSendCount";
    private static final String DRAFT_READY = "draftReady";
    private static final String DISPATCHED = "sendDispatched";

    private final Call call;
    private final OutlookMailClient client;
    private final OutlookMailClient.Session session;
    private final String operation;
    private final String marker;
    private final String createPath;
    private final Function<String, ObjectNode> createPayload;
    private final boolean markedOnCreation;
    private final int priorSends;

    private DraftDelivery(Call call, OutlookMailClient client, String operation, String marker, String createPath,
            Function<String, ObjectNode> createPayload, boolean markedOnCreation, int priorSends) throws InterruptedException {
        this.call = call;
        this.client = client;
        this.session = client.openSession(call);
        this.operation = operation;
        this.marker = marker;
        this.createPath = createPath;
        this.createPayload = createPayload;
        this.markedOnCreation = markedOnCreation;
        this.priorSends = priorSends;
    }

    static MutationAttempt<SentMessage> send(Call call, OutlookMailClient client, String operation, String createPath,
            Function<String, ObjectNode> createPayload, boolean markedOnCreation) throws InterruptedException {
        String key = call.getIdempotencyKey();
        if (!KEY_PATTERN.matcher(key).matches()) {
            return MutationAttempt.branch("defect", pending("", ""), Receipt.empty(),
                    failure(operation, FailureKind.LOCAL_DEFECT, "The Outlook Mail draft has no usable idempotency key"));
        }
        Checkpoint checkpoint;
        try {
            checkpoint = Checkpoint.read(call);
        } catch (RuntimeException unreadable) {
            return MutationAttempt.retry(failure(operation, FailureKind.AVAILABILITY,
                    "Dex could not read the Outlook Mail send checkpoint"));
        }
        DraftDelivery delivery = new DraftDelivery(call, client, operation, marker(key), createPath, createPayload,
                markedOnCreation, checkpoint.priorSends);
        GraphResponse connectionFailure = delivery.session.sessionError();
        if (connectionFailure != null)
            return delivery.beforeDispatch(connectionFailure, pending(delivery.marker, ""), Receipt.empty());
        return MessageRequests.isGraphId(checkpoint.draftId) ? delivery.resume(checkpoint) : delivery.findOrCreate();
    }

    private static String marker(String key) { return "dex-" + key; }

    private MutationAttempt<SentMessage> resume(Checkpoint checkpoint) throws InterruptedException {
        GraphResponse read = session.get("/messages/" + checkpoint.draftId,
                Collections.singletonMap("$select", DraftMessages.PROPERTIES), null, false);
        if (read.outcome == GraphResponse.Outcome.MISSING_ITEM) return findOrCreate();
        Receipt receipt = receipt(read, checkpoint.draftId);
        if (read.outcome != GraphResponse.Outcome.SUCCESS) {
            if (checkpoint.wasDispatched && !retryable(read)) {
                return MutationAttempt.uncertain(pending(marker, checkpoint.draftId),
                        failure(read.failure, "The Outlook Mail send could not be confirmed"), receipt);
            }
            return beforeDispatch(read, pending(marker, checkpoint.draftId), receipt);
        }
        try {
            DraftMessages.Draft draft = DraftMessages.read(read.body);
            if (!draft.isDraft) {
                return MutationAttempt.branch("sent", draft.result(marker, true), checkpoint.wasDispatched
                        ? receipt : receipt(read, draft.id));
            }
            return dispatch(draft);
        } catch (IOException malformed) {
            return MutationAttempt.retry(failure(FailureKind.PROTOCOL, "Microsoft Graph returned invalid draft data"));
        }
    }

    private MutationAttempt<SentMessage> findOrCreate() throws InterruptedException {
        Map<String, String> query = new LinkedHashMap<>();
        query.put("$filter", "singleValueExtendedProperties/Any(ep: ep/id eq '" + DraftMessages.PROPERTY_ID
                + "' and ep/value eq '" + marker + "')");
        query.put("$select", DraftMessages.PROPERTIES);
        query.put("$top", "10");
        GraphResponse lookup = session.get("/messages", query, null, false);
        if (lookup.outcome != GraphResponse.Outcome.SUCCESS)
            return beforeDispatch(lookup, pending(marker, ""), receipt(lookup, ""));
        DraftMessages.Draft existing;
        try {
            existing = DraftMessages.bestMatch(lookup.body);
        } catch (IOException malformed) {
            return MutationAttempt.retry(failure(FailureKind.PROTOCOL, "Microsoft Graph returned an invalid draft lookup"));
        }
        if (existing != null) {
            if (!existing.isDraft) return MutationAttempt.branch("sent", existing.result(marker, true), receipt(lookup, existing.id));
            return dispatch(existing);
        }
        GraphResponse created = session.write("POST", createPath, createPayload.apply(marker));
        if (!markedOnCreation && created.outcome == GraphResponse.Outcome.INVALID) return refuseUnusableReply(created);
        if (created.outcome != GraphResponse.Outcome.SUCCESS)
            return beforeDispatch(created, pending(marker, ""), receipt(created, ""));
        DraftMessages.Draft draft;
        try {
            draft = DraftMessages.read(created.body);
        } catch (IOException malformed) {
            if (!markedOnCreation) return refuseUnusableReply(created);
            return MutationAttempt.retry(failure(FailureKind.PROTOCOL, "The created Outlook Mail draft is invalid"));
        }
        if (!markedOnCreation && draft.recipients.isEmpty()) return refuseUnusableReply(created);
        rememberDraft(draft.id);
        if (!markedOnCreation) {
            GraphResponse marked = session.write("PATCH", "/messages/" + draft.id, DraftMessages.markerPayload(marker));
            if (marked.outcome == GraphResponse.Outcome.MISSING_ITEM)
                return MutationAttempt.retry(failure(marked.failure, "The Outlook Mail reply draft disappeared"));
            if (marked.outcome != GraphResponse.Outcome.SUCCESS)
                return beforeDispatch(marked, draft.result(marker, false), receipt(marked, draft.id));
        }
        return dispatch(draft);
    }

    private MutationAttempt<SentMessage> refuseUnusableReply(GraphResponse created) {
        return beforeDispatch(GraphResponse.failure(GraphResponse.Outcome.REJECTED, FailureKind.PROTOCOL),
                pending(marker, ""), receipt(created, ""));
    }

    private MutationAttempt<SentMessage> dispatch(DraftMessages.Draft draft) throws InterruptedException {
        SentMessage sent = draft.result(marker, false);
        if (priorSends >= call.getMaxSends()) {
            return MutationAttempt.uncertain(sent, failure(FailureKind.TRANSPORT,
                    "The Outlook Mail send cap was reached before the earlier dispatch could be confirmed"),
                    new Receipt(call.getId(), OutlookMailClient.GRAPH_PROVIDER,
                            io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp.fromInstant(client.now()),
                            call.getIdempotencyKey(), draft.id, "", null));
        }
        try {
            record(DISPATCHED, draft.id, priorSends + 1);
        } catch (RuntimeException checkpointFailed) {
            return MutationAttempt.retry(failure(FailureKind.AVAILABILITY, "Dex could not record the Outlook Mail send checkpoint"));
        }
        GraphResponse response = session.write("POST", "/messages/" + draft.id + "/send", null);
        Receipt receipt = receipt(response, draft.id);
        if (response.status >= 200 && response.status < 300) return MutationAttempt.branch("sent", sent, receipt);
        Failure problem = failure(response.failure, "Microsoft Graph could not confirm the draft send");
        if (response.status == 429 || response.status == 503
                || response.status == 0 && response.outcome == GraphResponse.Outcome.RETRY) {
            rememberDraft(draft.id);
            return MutationAttempt.retry(problem, response.retryAfter);
        }
        boolean definite = response.status == 0 ? response.outcome == GraphResponse.Outcome.DEFECT
                : OutlookMailUpdates.isDefiniteRefusal(response.status);
        if (definite && priorSends == 0) {
            rememberDraft(draft.id);
            return MutationAttempt.branch("providerRejected", sent, receipt, problem);
        }
        return MutationAttempt.retry(problem, CONFIRMATION_DELAY);
    }

    private MutationAttempt<SentMessage> beforeDispatch(GraphResponse response, SentMessage pending, Receipt receipt) {
        Failure problem = failure(response.failure, "Microsoft Graph could not prepare or confirm the draft send");
        if (retryable(response)) return MutationAttempt.retry(problem, response.retryAfter);
        if (priorSends > 0) return MutationAttempt.uncertain(pending, problem, receipt);
        String branch = "providerRejected";
        if (response.outcome == GraphResponse.Outcome.DEFECT) branch = "defect";
        if (response.outcome == GraphResponse.Outcome.MISSING_ITEM && !markedOnCreation) branch = "notFound";
        return MutationAttempt.branch(branch, pending, receipt, problem);
    }

    private static boolean retryable(GraphResponse response) {
        return response.outcome == GraphResponse.Outcome.RETRY || response.outcome == GraphResponse.Outcome.AMBIGUOUS
                || response.outcome == GraphResponse.Outcome.INVALID;
    }

    private void rememberDraft(String id) {
        try {
            record(DRAFT_READY, id, priorSends);
        } catch (RuntimeException unavailable) {
            // The next attempt can find a marked draft or retain its dispatch checkpoint.
        }
    }

    private void record(String phase, String id, int sends) {
        ObjectNode checkpoint = MessageResults.JSON.createObjectNode().put(PHASE, phase).put(DRAFT_ID, id);
        if (sends != 0) checkpoint.put(SEND_COUNT, sends);
        call.getContext().recordHeartbeat(checkpoint);
    }

    private Receipt receipt(GraphResponse response, String id) {
        return response.receipt(call, id, client.now());
    }

    static SentMessage pending(String marker, String draftId) {
        return new SentMessage(draftId, "", "", "", null, marker, false);
    }

    private Failure failure(FailureKind kind, String detail) {
        return failure(operation, kind, detail);
    }

    static Failure failure(String operation, FailureKind kind, String detail) {
        return new Failure(kind, OutlookMailClient.GRAPH_PROVIDER, operation, detail);
    }

    private static final class Checkpoint {
        private final String draftId;
        private final boolean wasDispatched;
        private final int priorSends;

        private Checkpoint(String draftId, boolean wasDispatched, int priorSends) {
            this.draftId = draftId;
            this.wasDispatched = wasDispatched;
            this.priorSends = wasDispatched ? Math.max(1, priorSends) : priorSends;
        }

        static Checkpoint read(Call call) {
            if (!call.getContext().hasLastHeartbeatValue()) return new Checkpoint("", false, 0);
            JsonNode checkpoint = call.getContext().getLastHeartbeatValue(JsonNode.class);
            if (checkpoint == null || !checkpoint.isObject())
                throw new IllegalArgumentException("The Outlook Mail send checkpoint is invalid");
            String phase = checkpoint.path(PHASE).asText();
            JsonNode id = checkpoint.path(DRAFT_ID);
            JsonNode sends = checkpoint.path(SEND_COUNT);
            if (!(DISPATCHED.equals(phase) || DRAFT_READY.equals(phase))
                    || !(id.isMissingNode() || id.isNull() || id.isTextual())
                    || !(sends.isMissingNode() || sends.isNull()
                            || sends.isIntegralNumber() && sends.canConvertToInt() && sends.intValue() >= 0)) {
                throw new IllegalArgumentException("The Outlook Mail send checkpoint is invalid");
            }
            return new Checkpoint(id.asText(""), DISPATCHED.equals(phase), sends.asInt(0));
        }
    }
}
