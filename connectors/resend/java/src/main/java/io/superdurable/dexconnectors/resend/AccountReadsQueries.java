// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.AccountReadsModels.*;
import io.superdurable.dexconnectors.sdk.Query;

import java.util.*;

final class AccountReadsQueries {
    private AccountReadsQueries() {}

    private static DomainClaimRecord decodeDomainClaimRecord(JsonNode fields) {
        return new DomainClaimRecord(
                text(field(fields, "type")),
                text(field(fields, "name")),
                text(field(fields, "value")),
                text(field(fields, "ttl")));
    }

    private static DomainClaim decodeDomainClaim(JsonNode fields) {
        return new DomainClaim(
                text(field(fields, "id")),
                text(field(fields, "name")),
                text(field(fields, "status")),
                text(field(fields, "domain_id")),
                text(field(fields, "region")),
                decodeDomainClaimRecord(object(field(fields, "record"))));
    }

    private static RequestLog decodeRequestLog(JsonNode fields) {
        return new RequestLog(
                text(field(fields, "id")),
                text(field(fields, "created_at")),
                text(field(fields, "endpoint")),
                text(field(fields, "method")),
                integer(field(fields, "response_status")),
                optionalText(field(fields, "user_agent")));
    }

    private static RequestLogPage decodeRequestLogPage(JsonNode fields) {
        return new RequestLogPage(
                records(field(fields, "data"), true, row -> decodeRequestLog(object(row))),
                flag(fields, "has_more"));
    }

    private static BroadcastClickedLink decodeBroadcastClickedLink(JsonNode fields) {
        return new BroadcastClickedLink(
                text(field(fields, "id")),
                text(field(fields, "url")),
                integer(field(fields, "clicks")),
                integer(field(fields, "unique_clicks")));
    }

    private static BroadcastClickedLinkPage decodeBroadcastClickedLinkPage(JsonNode fields) {
        return new BroadcastClickedLinkPage(
                records(
                        field(fields, "data"),
                        true,
                        row -> decodeBroadcastClickedLink(object(row))),
                flag(fields, "has_more"));
    }

    static Query<GetDomainClaimInput, DomainClaim> getDomainClaim(ResendClient client) {
        return client.resourceQuery(
                "getDomainClaim",
                "found",
                new DomainClaim("", "", "", "", "", new DomainClaimRecord("", "", "", "")),
                input -> {
                    if (input == null || isBlank(input.domainId)) return null;
                    return "/domains/" + encodedSegment(input.domainId) + "/claim";
                },
                fields -> {
                    DomainClaim value = decodeDomainClaim(fields);
                    if (value.id.isEmpty() || value.name.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<GetLogInput, RequestLog> getLog(ResendClient client) {
        return client.resourceQuery(
                "getLog",
                "found",
                new RequestLog("", "", "", "", 0, null),
                input -> {
                    if (input == null || isBlank(input.id)) return null;
                    return "/logs/" + encodedSegment(input.id);
                },
                fields -> {
                    RequestLog value = decodeRequestLog(fields);
                    if (value.id.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<ListLogsInput, RequestLogPage> listLogs(ResendClient client) {
        return client.resourceQuery(
                "listLogs",
                "listed",
                new RequestLogPage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    return "/logs" + query;
                },
                AccountReadsQueries::decodeRequestLogPage);
    }

    static Query<ListBroadcastClickedLinksInput, BroadcastClickedLinkPage>
            listBroadcastClickedLinks(ResendClient client) {
        return client.resourceQuery(
                "listBroadcastClickedLinks",
                "listed",
                new BroadcastClickedLinkPage(Collections.emptyList(), false),
                input -> {
                    if (input == null || isBlank(input.id)) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    return "/broadcasts/" + encodedSegment(input.id) + "/clicked-links" + query;
                },
                AccountReadsQueries::decodeBroadcastClickedLinkPage);
    }
}
