// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.InboxMessageModels.*;
import io.superdurable.dexconnectors.sdk.Query;

import java.util.*;

final class InboxMessageQueries {
    private InboxMessageQueries() {}

    private static InboxThread decodeInboxThread(JsonNode fields) {
        return new InboxThread(
                text(field(fields, "id")),
                text(field(fields, "subject")),
                text(field(fields, "folder")),
                flag(fields, "read"),
                integer(field(fields, "email_count")),
                flag(fields, "has_attachment"),
                flag(fields, "has_draft"),
                text(field(fields, "received_at")),
                text(field(fields, "matched_email_id")));
    }

    private static InboxThreadPage decodeInboxThreadPage(JsonNode fields) {
        return new InboxThreadPage(
                records(field(fields, "data"), true, row -> decodeInboxThread(object(row))),
                flag(fields, "has_more"));
    }

    private static InboxThreadEmail decodeInboxThreadEmail(JsonNode fields) {
        return new InboxThreadEmail(
                text(field(fields, "id")),
                text(field(fields, "direction")),
                text(field(fields, "from")),
                records(field(fields, "to"), false, ResendClient::text),
                text(field(fields, "subject")),
                flag(fields, "read"),
                text(field(fields, "received_at")));
    }

    private static InboxThreadEmailPage decodeInboxThreadEmailPage(JsonNode fields) {
        return new InboxThreadEmailPage(
                records(field(fields, "data"), true, row -> decodeInboxThreadEmail(object(row))),
                flag(fields, "has_more"));
    }

    private static InboxDraft decodeInboxDraft(JsonNode fields) {
        return new InboxDraft(
                text(field(fields, "id")),
                text(field(fields, "type")),
                text(field(fields, "thread_id")),
                text(field(fields, "reply_to_email_id")),
                text(field(fields, "subject")),
                records(field(fields, "to"), false, ResendClient::text),
                text(field(fields, "created_at")),
                text(field(fields, "updated_at")));
    }

    private static InboxDraftPage decodeInboxDraftPage(JsonNode fields) {
        return new InboxDraftPage(
                records(field(fields, "data"), true, row -> decodeInboxDraft(object(row))),
                flag(fields, "has_more"));
    }

    static Query<ListInboxThreadsInput, InboxThreadPage> listInboxThreads(ResendClient client) {
        return client.resourceQuery(
                "listInboxThreads",
                "listed",
                new InboxThreadPage(Collections.emptyList(), false),
                InboxMessageQueries::route,
                InboxMessageQueries::decodeInboxThreadPage);
    }

    static Query<SearchInboxThreadsInput, InboxThreadPage> searchInboxThreads(ResendClient client) {
        return client.resourceQuery(
                "searchInboxThreads",
                "listed",
                new InboxThreadPage(Collections.emptyList(), false),
                InboxMessageQueries::route,
                InboxMessageQueries::decodeInboxThreadPage);
    }

    static Query<ListInboxThreadEmailsInput, InboxThreadEmailPage> listInboxThreadEmails(
            ResendClient client) {
        return client.resourceQuery(
                "listInboxThreadEmails",
                "listed",
                new InboxThreadEmailPage(Collections.emptyList(), false),
                InboxMessageQueries::route,
                InboxMessageQueries::decodeInboxThreadEmailPage);
    }

    static Query<GetInboxThreadEmailInput, InboxThreadEmail> getInboxThreadEmail(
            ResendClient client) {
        return client.resourceQuery(
                "getInboxThreadEmail",
                "found",
                new InboxThreadEmail("", "", "", Collections.emptyList(), "", false, ""),
                InboxMessageQueries::route,
                fields -> {
                    InboxThreadEmail item = decodeInboxThreadEmail(fields);
                    if (item.id.isEmpty())
                        throw new IllegalArgumentException("Missing Resend identifier");
                    return item;
                });
    }

    static Query<ListInboxDraftsInput, InboxDraftPage> listInboxDrafts(ResendClient client) {
        return client.resourceQuery(
                "listInboxDrafts",
                "listed",
                new InboxDraftPage(Collections.emptyList(), false),
                InboxMessageQueries::route,
                InboxMessageQueries::decodeInboxDraftPage);
    }

    static Query<GetInboxDraftInput, InboxDraft> getInboxDraft(ResendClient client) {
        return client.resourceQuery(
                "getInboxDraft",
                "found",
                new InboxDraft("", "", "", "", "", Collections.emptyList(), "", ""),
                InboxMessageQueries::route,
                fields -> {
                    InboxDraft item = decodeInboxDraft(fields);
                    if (item.id.isEmpty())
                        throw new IllegalArgumentException("Missing Resend identifier");
                    return item;
                });
    }

    private static String route(ListInboxThreadsInput input) {
        if (input == null || isBlank(input.inboxId)) return null;
        Map<String, String> values =
                threadFilters(
                        input.limit,
                        input.after,
                        input.before,
                        input.folders,
                        input.labels,
                        input.read);
        return values == null
                ? null
                : ResourceQueryParameters.append(
                        "/inboxes/" + encodedSegment(input.inboxId) + "/threads", values);
    }

    private static String route(SearchInboxThreadsInput input) {
        if (input == null
                || isBlank(input.inboxId)
                || input.query.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 256)
            return null;
        Map<String, String> values =
                threadFilters(
                        input.limit,
                        input.after,
                        input.before,
                        input.folders,
                        input.labels,
                        input.read);
        if (values == null
                || !listFilter(values, "from", input.from, 20)
                || !listFilter(values, "to", input.to, 20)
                || !listFilter(values, "cc", input.cc, 20)
                || !listFilter(values, "bcc", input.bcc, 20)) return null;
        values.put("query", input.query);
        values.put("start_date", input.startDate);
        values.put("end_date", input.endDate);
        if (input.hasAttachment != null)
            values.put("has_attachment", input.hasAttachment.toString());
        // Go appends /search to the decoded URL path before escaping the full path.
        String inbox =
                encodedSegment(input.inboxId)
                        .replace("%2F", "/")
                        .replace("%2C", ",")
                        .replace("%3B", ";");
        return ResourceQueryParameters.append("/inboxes/" + inbox + "/threads/search", values);
    }

    private static Map<String, String> threadFilters(
            long limit,
            String after,
            String before,
            List<String> folders,
            List<String> labels,
            Boolean read) {
        Map<String, String> values = ResourceQueryParameters.cursors(limit, after, before);
        if (values == null
                || !listFilter(values, "labels", labels, 50)
                || !Arrays.asList("inbox", "archive", "spam", "trash", "sent").containsAll(folders))
            return null;
        values.put("folders", String.join(",", folders));
        if (read != null) values.put("read", read.toString());
        return values;
    }

    private static boolean listFilter(
            Map<String, String> values, String name, List<String> entries, int maximum) {
        if (entries.size() > maximum || entries.stream().anyMatch(ResendClient::isBlank))
            return false;
        values.put(name, String.join(",", entries));
        return true;
    }

    private static String route(ListInboxThreadEmailsInput input) {
        if (input == null || isBlank(input.inboxId) || isBlank(input.threadId)) return null;
        Map<String, String> values =
                ResourceQueryParameters.cursors(input.limit, input.after, input.before);
        return values == null
                ? null
                : ResourceQueryParameters.append(
                        "/inboxes/"
                                + encodedSegment(input.inboxId)
                                + "/threads/"
                                + encodedSegment(input.threadId)
                                + "/emails",
                        values);
    }

    private static String route(GetInboxThreadEmailInput input) {
        if (input == null
                || isBlank(input.inboxId)
                || isBlank(input.threadId)
                || isBlank(input.emailId)) return null;
        return "/inboxes/"
                + encodedSegment(input.inboxId)
                + "/threads/"
                + encodedSegment(input.threadId)
                + "/emails/"
                + encodedSegment(input.emailId);
    }

    private static String route(ListInboxDraftsInput input) {
        if (input == null || isBlank(input.inboxId)) return null;
        Map<String, String> values =
                ResourceQueryParameters.cursors(input.limit, input.after, input.before);
        return values == null
                ? null
                : ResourceQueryParameters.append(
                        "/inboxes/" + encodedSegment(input.inboxId) + "/drafts", values);
    }

    private static String route(GetInboxDraftInput input) {
        if (input == null || isBlank(input.inboxId) || isBlank(input.draftId)) return null;
        return "/inboxes/"
                + encodedSegment(input.inboxId)
                + "/drafts/"
                + encodedSegment(input.draftId);
    }
}
