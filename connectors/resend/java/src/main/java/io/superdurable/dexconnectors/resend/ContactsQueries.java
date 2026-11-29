// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.ContactsModels.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.sdk.Query;

import java.util.*;

final class ContactsQueries {
    private ContactsQueries() {}

    private static ContactImportCounts decodeContactImportCounts(JsonNode fields) {
        return new ContactImportCounts(
                integer(field(fields, "total")),
                integer(field(fields, "created")),
                integer(field(fields, "updated")),
                integer(field(fields, "skipped")),
                integer(field(fields, "failed")));
    }

    private static ContactImport decodeContactImport(JsonNode fields) {
        return new ContactImport(
                text(field(fields, "id")),
                text(field(fields, "status")),
                text(field(fields, "created_at")),
                text(field(fields, "completed_at")),
                decodeContactImportCounts(object(field(fields, "counts"))));
    }

    private static ContactImportPage decodeContactImportPage(JsonNode fields) {
        return new ContactImportPage(
                records(field(fields, "data"), true, row -> decodeContactImport(object(row))),
                flag(fields, "has_more"));
    }

    private static ContactTopic decodeContactTopic(JsonNode fields) {
        return new ContactTopic(
                text(field(fields, "id")),
                text(field(fields, "name")),
                text(field(fields, "description")),
                text(field(fields, "subscription")));
    }

    private static ContactTopicPage decodeContactTopicPage(JsonNode fields) {
        return new ContactTopicPage(
                records(field(fields, "data"), true, row -> decodeContactTopic(object(row))),
                flag(fields, "has_more"));
    }

    private static Suppression decodeSuppression(JsonNode fields) {
        return new Suppression(
                text(field(fields, "id")),
                text(field(fields, "email")),
                text(field(fields, "origin")),
                text(field(fields, "source_id")),
                text(field(fields, "created_at")));
    }

    private static SuppressionPage decodeSuppressionPage(JsonNode fields) {
        return new SuppressionPage(
                records(field(fields, "data"), true, row -> decodeSuppression(object(row))),
                flag(fields, "has_more"));
    }

    static Query<GetContactImportInput, ContactImport> getContactImport(ResendClient client) {
        return client.resourceQuery(
                "getContactImport",
                "found",
                new ContactImport("", "", "", "", new ContactImportCounts(0, 0, 0, 0, 0)),
                input -> {
                    if (input == null || isBlank(input.id)) return null;
                    return "/contacts/imports/" + encodedSegment(input.id);
                },
                fields -> {
                    ContactImport value = decodeContactImport(fields);
                    if (value.id.isEmpty() || value.status.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<ListContactImportsInput, ContactImportPage> listContactImports(
            ResendClient client) {
        return client.resourceQuery(
                "listContactImports",
                "listed",
                new ContactImportPage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    if (!input.status.isEmpty()
                            && !Arrays.asList("queued", "in_progress", "completed", "failed")
                                    .contains(input.status)) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    if (!input.status.isEmpty())
                        query +=
                                (query.isEmpty() ? "?" : "&")
                                        + "status="
                                        + escape(input.status, true);
                    return "/contacts/imports" + query;
                },
                ContactsQueries::decodeContactImportPage);
    }

    static Query<ListContactSegmentsInput, SegmentPage> listContactSegments(ResendClient client) {
        return client.resourceQuery(
                "listContactSegments",
                "listed",
                new SegmentPage(Collections.emptyList(), false),
                input -> {
                    if (input == null || isBlank(input.contactId)) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    return "/contacts/" + encodedSegment(input.contactId) + "/segments" + query;
                },
                fields ->
                        new SegmentPage(
                                page(fields, ResendClient::decodeSegment),
                                flag(fields, "has_more")));
    }

    static Query<ListSegmentContactsInput, ContactPage> listSegmentContacts(ResendClient client) {
        return client.resourceQuery(
                "listSegmentContacts",
                "listed",
                new ContactPage(Collections.emptyList(), false),
                input -> {
                    if (input == null || isBlank(input.segmentId)) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    return "/segments/" + encodedSegment(input.segmentId) + "/contacts" + query;
                },
                fields ->
                        new ContactPage(
                                page(fields, ResendClient::decodeContact),
                                flag(fields, "has_more")));
    }

    static Query<GetContactTopicsInput, ContactTopicPage> getContactTopics(ResendClient client) {
        return client.resourceQuery(
                "getContactTopics",
                "found",
                new ContactTopicPage(Collections.emptyList(), false),
                input -> {
                    if (input == null || isBlank(input.contactId)) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    return "/contacts/" + encodedSegment(input.contactId) + "/topics" + query;
                },
                ContactsQueries::decodeContactTopicPage);
    }

    static Query<GetSuppressionInput, Suppression> getSuppression(ResendClient client) {
        return client.resourceQuery(
                "getSuppression",
                "found",
                new Suppression("", "", "", "", ""),
                input -> {
                    if (input == null || isBlank(input.suppression)) return null;
                    return "/suppressions/" + encodedSegment(input.suppression);
                },
                fields -> {
                    Suppression value = decodeSuppression(fields);
                    if (value.id.isEmpty() || value.email.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<ListSuppressionsInput, SuppressionPage> listSuppressions(ResendClient client) {
        return client.resourceQuery(
                "listSuppressions",
                "listed",
                new SuppressionPage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    if (!input.origin.isEmpty()
                            && !Arrays.asList("bounce", "complaint", "manual")
                                    .contains(input.origin)) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    if (!input.origin.isEmpty())
                        query +=
                                (query.isEmpty() ? "?" : "&")
                                        + "origin="
                                        + escape(input.origin, true);
                    return "/suppressions" + query;
                },
                ContactsQueries::decodeSuppressionPage);
    }
}
