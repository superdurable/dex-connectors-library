// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import static io.superdurable.dexconnectors.freshdesk.FreshdeskClient.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Receipt;

import java.time.DateTimeException;

final class AddNoteOperation extends LimitedTicketWrite<AddNoteInput, AddNoteOutput> {
    AddNoteOperation(FreshdeskClient client) {
        super(
                client,
                "addNote",
                new AddNoteOutput(TicketRecords.EMPTY_CONVERSATION),
                "added",
                true);
    }

    @Override
    boolean valid(AddNoteInput input) {
        return input != null && input.ticketId > 0 && nonBlank(input.body);
    }

    @Override
    String writePath(AddNoteInput input) {
        return "/tickets/" + input.ticketId + (input.isPublicReply ? "/reply" : "/notes");
    }

    @Override
    JsonNode payload(AddNoteInput input) {
        ObjectNode body = JSON.createObjectNode().put("body", escapeHtml(input.body));
        if (!input.isPublicReply) body.put("private", true);
        return body;
    }

    @Override
    AddNoteOutput decode(JsonNode body, AddNoteInput input) {
        TicketConversation found = TicketRecords.conversation(body);
        if (found.ticketId != 0 && found.ticketId != input.ticketId)
            throw new IllegalArgumentException(
                    "Freshdesk returned a conversation for another ticket");
        boolean isPrivate =
                !input.isPublicReply
                        && (body.path("private").isNull()
                                || body.path("private").isMissingNode()
                                || found.isPrivate);
        return new AddNoteOutput(
                new TicketConversation(
                        found.id,
                        input.ticketId,
                        found.userId,
                        input.isPublicReply ? 0 : 2,
                        isPrivate,
                        found.isIncoming,
                        found.body,
                        found.isBodyTruncated,
                        found.createdAt));
    }

    @Override
    long identifier(AddNoteOutput output) {
        return output.conversation.id;
    }

    @Override
    ReadBack<AddNoteOutput> readBack(Call call, Session session, long id, AddNoteInput input)
            throws InterruptedException {
        String path = "/tickets/" + input.ticketId + "/conversations";
        Receipt lastReceipt = Receipt.empty();
        for (int page = 1; page <= 10; page++) {
            Exchange exchange =
                    client.exchange(
                            session,
                            "GET",
                            path + "?page=" + page + "&per_page=100",
                            null,
                            session.deadline);
            if (!exchange.successful()) return failedRead(call, session, id, exchange);
            lastReceipt = receipt(call, id, exchange, session);
            if (!exchange.body.isArray() && !exchange.body.isNull())
                return invalidRead(lastReceipt);
            for (JsonNode conversation : exchange.body) {
                if (acceptedId(conversation) != id) continue;
                try {
                    return new ReadBack<>(decode(conversation, input), lastReceipt);
                } catch (IllegalArgumentException | DateTimeException malformed) {
                    return invalidRead(lastReceipt);
                }
            }
            if (!exchange.hasNextPage()) break;
        }
        return invalidRead(lastReceipt);
    }
}
