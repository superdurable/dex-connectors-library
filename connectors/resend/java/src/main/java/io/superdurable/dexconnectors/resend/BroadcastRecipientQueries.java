// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.BroadcastRecipientModels.*;
import io.superdurable.dexconnectors.sdk.Query;

import java.util.*;

final class BroadcastRecipientQueries {
    private BroadcastRecipientQueries() {}

    private static BroadcastRecipient decodeBroadcastRecipient(JsonNode fields) {
        return new BroadcastRecipient(
                text(field(fields, "id")),
                text(field(fields, "contact_id")),
                text(field(fields, "email")),
                integer(field(fields, "count")),
                text(field(fields, "bounce_type")));
    }

    private static BroadcastRecipientPage decodeBroadcastRecipientPage(JsonNode fields) {
        return new BroadcastRecipientPage(
                records(field(fields, "data"), true, row -> decodeBroadcastRecipient(object(row))),
                flag(fields, "has_more"));
    }

    static Query<ListBroadcastRecipientsInput, BroadcastRecipientPage> listBroadcastRecipients(
            ResendClient client) {
        return client.resourceQuery(
                "listBroadcastRecipients",
                "listed",
                new BroadcastRecipientPage(Collections.emptyList(), false),
                BroadcastRecipientQueries::route,
                BroadcastRecipientQueries::decodeBroadcastRecipientPage);
    }

    private static String route(ListBroadcastRecipientsInput input) {
        if (input == null
                || isBlank(input.id)
                || !Arrays.asList(
                                "sent",
                                "delivered",
                                "opened",
                                "clicked",
                                "bounced",
                                "complained",
                                "unsubscribed",
                                "suppressed")
                        .contains(input.type)) return null;
        if (!input.bounceType.isEmpty()
                && (!"bounced".equals(input.type)
                        || !Arrays.asList("permanent", "transient", "undetermined")
                                .contains(input.bounceType))) return null;
        Map<String, String> values = ResourceQueryParameters.cursors(input.limit, input.after, "");
        if (values == null) return null;
        values.put("type", input.type);
        values.put("email", input.email);
        values.put("bounce_type", input.bounceType);
        return ResourceQueryParameters.append(
                "/broadcasts/" + encodedSegment(input.id) + "/recipients", values);
    }
}
