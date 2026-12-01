// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import static io.superdurable.dexconnectors.freshdesk.FreshdeskClient.*;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;

import java.io.IOException;
import java.time.DateTimeException;
import java.util.ArrayList;
import java.util.List;

final class UpdateTicketOperation extends TicketMutation<UpdateTicketInput, UpdateTicketOutput> {
    UpdateTicketOperation(FreshdeskClient client) {
        super(client, "updateTicket", new UpdateTicketOutput(TicketRecords.EMPTY, false));
    }

    @Override
    public MutationAttempt<UpdateTicketOutput> invoke(Call call, UpdateTicketInput input)
            throws InterruptedException {
        if (!valid(input)) return defect("Invalid Freshdesk ticket update fields");
        Session session;
        try {
            session = client.startSession(call);
        } catch (SessionFailure problem) {
            Failure cause = failure(operation, problem.kind, problem.getMessage());
            if (problem.branch.isEmpty()
                    || (call.getContext() != null && call.getContext().getAttempt() > 1))
                return MutationAttempt.retry(cause);
            return MutationAttempt.branch(problem.branch, empty, Receipt.empty(), cause);
        }

        String path = "/tickets/" + input.ticketId;
        Exchange read = client.exchange(session, "GET", path, null, session.deadline);
        Receipt receipt = receipt(call, input.ticketId, read, session);
        if (!read.successful()) return rejectedOrRetry(read, receipt, empty);
        Ticket current;
        try {
            current = TicketRecords.ticket(read.body, input.ticketId, false);
        } catch (IllegalArgumentException | DateTimeException malformed) {
            return retryInvalidTicket();
        }
        ObjectNode changes = changes(input, current);
        if (changes.isEmpty())
            return MutationAttempt.branch(
                    "updated", new UpdateTicketOutput(current, true), receipt, null);
        byte[] body;
        try {
            body = JSON.writeValueAsBytes(changes);
        } catch (IOException invalid) {
            return MutationAttempt.retry(
                    failure(
                            operation,
                            FailureKind.LOCAL_DEFECT,
                            "Freshdesk ticket update could not be encoded"));
        }
        Exchange write = client.exchange(session, "PUT", path, body, session.deadline);
        receipt = receipt(call, input.ticketId, write, session);
        if (!write.successful())
            return rejectedOrRetry(write, receipt, new UpdateTicketOutput(current, false));
        try {
            Ticket updated = TicketRecords.ticket(write.body, input.ticketId, false);
            return MutationAttempt.branch(
                    "updated", new UpdateTicketOutput(updated, false), receipt, null);
        } catch (IllegalArgumentException | DateTimeException malformed) {
            return retryInvalidTicket();
        }
    }

    private MutationAttempt<UpdateTicketOutput> rejectedOrRetry(
            Exchange exchange, Receipt receipt, UpdateTicketOutput value) {
        if (exchange.definitelyRefused() || exchange.readError == FailureKind.LOCAL_DEFECT) {
            String branch =
                    exchange.status == 404
                            ? "notFound"
                            : exchange.readError == FailureKind.LOCAL_DEFECT
                                    ? "defect"
                                    : "providerRejected";
            return MutationAttempt.branch(branch, value, receipt, exchange.failure(operation));
        }
        return retry(exchange);
    }

    private MutationAttempt<UpdateTicketOutput> retryInvalidTicket() {
        return MutationAttempt.retry(
                failure(operation, FailureKind.PROTOCOL, "Freshdesk returned an invalid ticket"));
    }

    private static boolean valid(UpdateTicketInput input) {
        if (input == null
                || input.ticketId <= 0
                || !validAssignment(input.status, input.priority, input.groupId, input.responderId)
                || !TicketFilters.validTags(input.addTags)
                || !TicketFilters.validTags(input.removeTags)) return false;
        for (String tag : input.addTags) if (contains(input.removeTags, tag)) return false;
        return input.status != 0
                || input.priority != 0
                || input.groupId != 0
                || input.responderId != 0
                || !input.addTags.isEmpty()
                || !input.removeTags.isEmpty();
    }

    private static ObjectNode changes(UpdateTicketInput input, Ticket current) {
        ObjectNode changes = JSON.createObjectNode();
        changed(changes, "status", input.status, current.status);
        changed(changes, "priority", input.priority, current.priority);
        changed(changes, "group_id", input.groupId, current.groupId);
        changed(changes, "responder_id", input.responderId, current.responderId);
        List<String> tags = new ArrayList<>();
        for (String tag : current.tags) if (!contains(input.removeTags, tag)) tags.add(tag);
        for (String tag : input.addTags) if (!contains(tags, tag)) tags.add(tag);
        if (!tags.equals(current.tags)) tags.forEach(changes.putArray("tags")::add);
        return changes;
    }

    private static void changed(ObjectNode fields, String key, long desired, long current) {
        if (desired != 0 && desired != current) fields.put(key, desired);
    }

    private static boolean contains(List<String> tags, String sought) {
        return tags.stream().anyMatch(tag -> TicketFilters.equalFold(tag, sought));
    }
}
