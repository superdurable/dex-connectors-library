// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import static io.superdurable.dexconnectors.freshdesk.FreshdeskClient.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Receipt;

import java.nio.charset.StandardCharsets;
import java.time.DateTimeException;

final class CreateTicketOperation
        extends LimitedTicketWrite<CreateTicketInput, CreateTicketOutput> {
    CreateTicketOperation(FreshdeskClient client) {
        super(
                client,
                "createTicket",
                new CreateTicketOutput(TicketRecords.EMPTY),
                "created",
                false);
    }

    @Override
    boolean valid(CreateTicketInput input) {
        return input != null
                && nonBlank(input.subject)
                && nonBlank(input.description)
                && input.requester != null
                && TicketFilters.validEmail(input.requester.email)
                && noEdgeSpace(input.requester.name)
                && validText(input.requester.name)
                && noEdgeSpace(input.type)
                && validText(input.type)
                && input.type.getBytes(StandardCharsets.UTF_8).length <= 255
                && validAssignment(input.status, input.priority, input.groupId, input.responderId)
                && TicketFilters.validTags(input.tags);
    }

    @Override
    String writePath(CreateTicketInput input) {
        return "/tickets";
    }

    @Override
    JsonNode payload(CreateTicketInput input) {
        ObjectNode body =
                JSON.createObjectNode()
                        .put("subject", input.subject)
                        .put("description", escapeHtml(input.description))
                        .put("email", input.requester.email);
        if (!input.requester.name.isEmpty()) body.put("name", input.requester.name);
        if (!input.type.isEmpty()) body.put("type", input.type);
        if (input.status != 0) body.put("status", input.status);
        if (input.priority != 0) body.put("priority", input.priority);
        if (input.groupId != 0) body.put("group_id", input.groupId);
        if (input.responderId != 0) body.put("responder_id", input.responderId);
        if (!input.tags.isEmpty()) input.tags.forEach(body.putArray("tags")::add);
        return body;
    }

    @Override
    CreateTicketOutput decode(JsonNode body, CreateTicketInput input) {
        return new CreateTicketOutput(TicketRecords.ticket(body, 0, false));
    }

    @Override
    long identifier(CreateTicketOutput output) {
        return output.ticket.id;
    }

    @Override
    ReadBack<CreateTicketOutput> readBack(
            Call call, Session session, long id, CreateTicketInput input)
            throws InterruptedException {
        Exchange exchange =
                client.exchange(session, "GET", "/tickets/" + id, null, session.deadline);
        if (!exchange.successful()) return failedRead(call, session, id, exchange);
        Receipt receipt = receipt(call, id, exchange, session);
        try {
            return new ReadBack<>(
                    new CreateTicketOutput(TicketRecords.ticket(exchange.body, id, false)),
                    receipt);
        } catch (IllegalArgumentException | DateTimeException malformed) {
            return invalidRead(receipt);
        }
    }
}
