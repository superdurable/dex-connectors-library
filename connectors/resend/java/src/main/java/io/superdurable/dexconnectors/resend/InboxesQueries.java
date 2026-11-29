// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.InboxesModels.*;
import io.superdurable.dexconnectors.sdk.Query;

import java.util.*;

final class InboxesQueries {
    private InboxesQueries() {}

    private static Inbox decodeInbox(JsonNode fields) {
        return new Inbox(
                text(field(fields, "id")),
                text(field(fields, "name")),
                text(field(fields, "email_address")),
                text(field(fields, "domain_id")),
                text(field(fields, "receiving_address")),
                text(field(fields, "from_name")),
                integer(field(fields, "unread")),
                integer(field(fields, "drafts")),
                text(field(fields, "last_received")),
                text(field(fields, "created_at")),
                text(field(fields, "updated_at")));
    }

    private static InboxPage decodeInboxPage(JsonNode fields) {
        return new InboxPage(
                records(field(fields, "data"), true, row -> decodeInbox(object(row))),
                flag(fields, "has_more"));
    }

    private static InboxThreadReference decodeInboxThreadReference(JsonNode fields) {
        return new InboxThreadReference(
                text(field(fields, "id")), text(field(fields, "folder")), flag(fields, "read"));
    }

    private static InboxLabel decodeInboxLabel(JsonNode fields) {
        return new InboxLabel(
                text(field(fields, "id")),
                text(field(fields, "name")),
                text(field(fields, "color")),
                text(field(fields, "created_at")));
    }

    private static InboxLabelList decodeInboxLabelList(JsonNode fields) {
        return new InboxLabelList(
                records(field(fields, "data"), true, row -> decodeInboxLabel(object(row))));
    }

    private static InboxAgentSettings decodeInboxAgentSettings(JsonNode fields) {
        return new InboxAgentSettings(
                text(field(fields, "tone")),
                records(field(fields, "actions"), true, ResendClient::text));
    }

    static Query<GetInboxInput, Inbox> getInbox(ResendClient client) {
        return client.resourceQuery(
                "getInbox",
                "found",
                new Inbox("", "", "", "", "", "", 0, 0, "", "", ""),
                input -> {
                    if (input == null || isBlank(input.id)) return null;
                    return "/inboxes/" + encodedSegment(input.id);
                },
                fields -> {
                    Inbox value = decodeInbox(fields);
                    if (value.id.isEmpty() || value.emailAddress.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<ListInboxesInput, InboxPage> listInboxes(ResendClient client) {
        return client.resourceQuery(
                "listInboxes",
                "listed",
                new InboxPage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    return "/inboxes" + query;
                },
                InboxesQueries::decodeInboxPage);
    }

    static Query<GetInboxThreadInput, InboxThreadReference> getInboxThread(ResendClient client) {
        return client.resourceQuery(
                "getInboxThread",
                "found",
                new InboxThreadReference("", "", false),
                input -> {
                    if (input == null || isBlank(input.inboxId) || isBlank(input.threadId))
                        return null;
                    return "/inboxes/"
                            + encodedSegment(input.inboxId)
                            + "/threads/"
                            + encodedSegment(input.threadId);
                },
                fields -> {
                    InboxThreadReference value = decodeInboxThreadReference(fields);
                    if (value.id.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<ListInboxLabelsInput, InboxLabelList> listInboxLabels(ResendClient client) {
        return client.resourceQuery(
                "listInboxLabels",
                "listed",
                new InboxLabelList(Collections.emptyList()),
                input -> {
                    if (input == null || isBlank(input.inboxId)) return null;
                    return "/inboxes/" + encodedSegment(input.inboxId) + "/labels";
                },
                InboxesQueries::decodeInboxLabelList);
    }

    static Query<GetInboxAgentInput, InboxAgentSettings> getInboxAgent(ResendClient client) {
        return client.resourceQuery(
                "getInboxAgent",
                "found",
                new InboxAgentSettings("", Collections.emptyList()),
                input -> {
                    if (input == null || isBlank(input.inboxId)) return null;
                    return "/inboxes/" + encodedSegment(input.inboxId) + "/agent";
                },
                InboxesQueries::decodeInboxAgentSettings);
    }
}
