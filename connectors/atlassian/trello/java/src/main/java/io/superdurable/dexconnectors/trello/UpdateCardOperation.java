// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import static io.superdurable.dexconnectors.trello.CardRecords.*;
import static io.superdurable.dexconnectors.trello.CardWrites.*;
import static io.superdurable.dexconnectors.trello.TrelloClient.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.Receipt;

import java.time.DateTimeException;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

final class UpdateCardOperation extends CardMutation<UpdateCardInput, UpdateCardOutput> {
    UpdateCardOperation(TrelloClient client) {
        super(client, "updateCard");
    }

    @Override
    public MutationAttempt<UpdateCardOutput> invoke(Call call, UpdateCardInput input)
            throws InterruptedException {
        UpdateCardOutput echo =
                new UpdateCardOutput(input == null ? "" : trimSpace(input.cardId), null);
        Changes changes;
        try {
            if (input == null) throw new IllegalArgumentException("Trello input is required");
            changes = new Changes(input, echo.cardId);
        } catch (DateTimeException | IllegalArgumentException invalid) {
            return defect(echo, invalid.getMessage());
        }
        Session session;
        try {
            session = client.startSession(call);
        } catch (SessionFailure problem) {
            Failure cause = failure(operation, problem.kind, problem.getMessage());
            return problem.branch.isEmpty()
                    ? MutationAttempt.retry(cause)
                    : MutationAttempt.branch(problem.branch, echo, Receipt.empty(), cause);
        }
        String detailPath = CardQueries.cardPath(echo.cardId);
        if (changes.hasLabelChanges()) {
            Exchange initial = client.exchange(session, "GET", detailPath, null, session.deadline);
            Receipt receipt = receipt(call, echo.cardId, initial, session);
            if (!initial.successful()) return failedRead(initial, echo, receipt, false);
            Card current = readCard(initial, echo.cardId);
            if (current == null) return invalidRead();
            try {
                changes.resolveLabels(current);
            } catch (IllegalArgumentException invalid) {
                return defect(echo, receipt, invalid.getMessage());
            }
        }
        Exchange write =
                client.exchange(
                        session,
                        "PUT",
                        "/cards/" + echo.cardId,
                        encode(changes.fields),
                        session.deadline);
        if (!write.accepted())
            return failedWrite(write, echo, receipt(call, echo.cardId, write, session));
        if (write.readError == FailureKind.PROTOCOL
                || write.readError == FailureKind.RESPONSE_TOO_LARGE)
            return MutationAttempt.retry(write.failure(operation));
        Exchange readBack = client.exchange(session, "GET", detailPath, null, session.deadline);
        Receipt receipt = receipt(call, echo.cardId, readBack, session);
        if (!readBack.successful()) return failedRead(readBack, echo, receipt, true);
        Card card = readCard(readBack, echo.cardId);
        if (card == null) return invalidRead();
        if (!changes.matches(card)) {
            return retry(
                    FailureKind.PROTOCOL,
                    "Trello read-back did not confirm the requested changes",
                    Duration.ZERO);
        }
        return MutationAttempt.branch(
                "updated", new UpdateCardOutput(echo.cardId, card), receipt, null);
    }

    private MutationAttempt<UpdateCardOutput> failedWrite(
            Exchange response, UpdateCardOutput echo, Receipt receipt) {
        if (response.readError == FailureKind.LOCAL_DEFECT)
            return MutationAttempt.branch("defect", echo, receipt, response.failure(operation));
        if (response.status == 429)
            return MutationAttempt.retry(response.failure(operation), response.retryDelay());
        if (response.hasIncompleteBody)
            return retry(
                    FailureKind.TRANSPORT,
                    "Trello update response was incomplete",
                    response.retryDelay());
        if (response.definitelyRefused()) {
            return MutationAttempt.branch(
                    response.status == 404 ? "notFound" : "providerRejected",
                    echo,
                    receipt,
                    response.failure(operation));
        }
        return retry(
                FailureKind.AVAILABILITY,
                "Trello update outcome is unknown",
                response.retryDelay());
    }

    private MutationAttempt<UpdateCardOutput> failedRead(
            Exchange response, UpdateCardOutput echo, Receipt receipt, boolean afterWrite) {
        if (response.accepted() && response.readError == null) return invalidRead();
        Failure cause = response.readFailure(operation);
        if (afterWrite || response.shouldRetryRead())
            return MutationAttempt.retry(cause, response.readRetryDelay());
        if (response.readError == FailureKind.LOCAL_DEFECT)
            return MutationAttempt.branch("defect", echo, receipt, cause);
        if (response.status >= 400 && response.status < 500) {
            return MutationAttempt.branch(
                    response.status == 404 ? "notFound" : "providerRejected", echo, receipt, cause);
        }
        return MutationAttempt.retry(cause, response.readRetryDelay());
    }

    private MutationAttempt<UpdateCardOutput> invalidRead() {
        return retry(FailureKind.PROTOCOL, "Trello returned an unusable card", Duration.ZERO);
    }

    private static Card readCard(Exchange response, String expectedId) {
        try {
            return CardQueries.decodeDetail(response.body, expectedId);
        } catch (DateTimeException | IllegalArgumentException invalid) {
            return null;
        }
    }

    private static final class Changes {
        final ObjectNode fields = JSON.createObjectNode();
        final List<String> addLabels;
        final List<String> removeLabels;
        final List<String> memberIds;
        List<String> labelIds;

        Changes(UpdateCardInput input, String id) {
            requiredId(id);
            String list = trimSpace(input.listId);
            String board = trimSpace(input.boardId);
            if (!list.isEmpty()) fields.put("idList", requiredId(list));
            if (!board.isEmpty()) {
                if (list.isEmpty()) throw new IllegalArgumentException("boardId requires listId");
                fields.put("idBoard", requiredId(board));
            }
            setPosition(fields, input.position);
            if (input.isClosed != null) fields.put("closed", input.isClosed);
            if (input.isDueComplete != null) fields.put("dueComplete", input.isDueComplete);
            if (input.due != null && input.shouldClearDue)
                throw new IllegalArgumentException("Set either due or shouldClearDue");
            if (input.due != null) fields.put("due", formatTime(input.due));
            if (input.shouldClearDue) fields.putNull("due");
            addLabels = validatedIds(input.addLabelIds);
            removeLabels = validatedIds(input.removeLabelIds);
            if ((input.labelIds != null && hasLabelChanges())
                    || addLabels.stream().anyMatch(idToAdd -> contains(removeLabels, idToAdd))) {
                throw new IllegalArgumentException("Overlapping changes to Trello labels");
            }
            labelIds = input.labelIds == null ? null : validatedIds(input.labelIds);
            memberIds = input.memberIds == null ? null : validatedIds(input.memberIds);
            if (labelIds != null) fields.put("idLabels", String.join(",", labelIds));
            if (memberIds != null) fields.put("idMembers", String.join(",", memberIds));
            if (fields.isEmpty() && !hasLabelChanges())
                throw new IllegalArgumentException("Set at least one card change");
        }

        boolean hasLabelChanges() {
            return !addLabels.isEmpty() || !removeLabels.isEmpty();
        }

        void resolveLabels(Card card) {
            if (card.hasMoreLabels)
                throw new IllegalArgumentException(
                        "Set the full list when the card has more than 50 labels");
            List<String> result = new ArrayList<>(card.labelIds);
            result.removeIf(id -> contains(removeLabels, id));
            for (String id : addLabels) if (!contains(result, id)) result.add(id);
            if (result.size() > MAXIMUM_IDS)
                throw new IllegalArgumentException("The card would hold more than 50 labels");
            fields.put("idLabels", String.join(",", result));
            labelIds = result;
        }

        boolean matches(Card card) {
            if (!matchesId("idList", card.listId)
                    || !matchesId("idBoard", card.boardId)
                    || !matchesFlag("closed", card.isClosed)
                    || !matchesFlag("dueComplete", card.isDueComplete)) return false;
            JsonNode due = fields.get("due");
            if (due != null
                    && !Objects.equals(
                            due.isNull() ? null : due.textValue(),
                            card.due == null ? null : formatTime(card.due))) return false;
            return (labelIds == null || (!card.hasMoreLabels && sameIds(card.labelIds, labelIds)))
                    && (memberIds == null || sameIds(card.memberIds, memberIds));
        }

        private boolean matchesId(String field, String actual) {
            return !fields.has(field) || actual.equalsIgnoreCase(fields.get(field).asText());
        }

        private boolean matchesFlag(String field, boolean actual) {
            return !fields.has(field) || fields.get(field).asBoolean() == actual;
        }
    }

    private static boolean contains(List<String> ids, String expected) {
        return ids.stream().anyMatch(id -> id.equalsIgnoreCase(expected));
    }

    private static boolean sameIds(List<String> actual, List<String> expected) {
        return actual.size() == expected.size()
                && expected.stream().allMatch(id -> contains(actual, id));
    }
}
