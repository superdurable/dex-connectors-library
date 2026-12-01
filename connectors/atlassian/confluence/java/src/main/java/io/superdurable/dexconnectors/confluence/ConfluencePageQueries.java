// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import static io.superdurable.dexconnectors.confluence.ConfluencePages.encodeQuery;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.time.DateTimeException;
import java.util.Collections;

final class ConfluencePageQueries {
    private ConfluencePageQueries() {}

    static final class Search implements Query<SearchPagesInput, SearchPagesOutput> {
        private final ConfluenceClient client;
        private final QueryDefinition definition = ConfluenceClient.queryDefinition("searchPages");

        Search(ConfluenceClient client) {
            this.client = client;
        }

        @Override public QueryDefinition definition() {
            return definition;
        }

        @Override public QueryAttempt<SearchPagesOutput> invoke(Call call, SearchPagesInput input)
                throws InterruptedException {
            String cql;
            String path;
            try {
                if (input == null) throw new IllegalArgumentException("Confluence search input is required");
                cql = input.filter.cql();
                int limit = input.pageSize == 0 ? 25 : input.pageSize;
                if (limit < 1 || limit > 100)
                    throw new IllegalArgumentException("pageSize must be between 1 and 100");
                String cursor = input.cursor.trim();
                if (!cursor.isEmpty() && !ConfluencePages.isCursor(cursor))
                    throw new IllegalArgumentException("Invalid Confluence search cursor");
                path = "/wiki/rest/api/content/search?cql=" + encodeQuery(cql)
                        + "&limit=" + limit + "&expand=space%2Cversion"
                        + (cursor.isEmpty() ? "" : "&cursor=" + encodeQuery(cursor));
            } catch (IllegalArgumentException | DateTimeException invalid) {
                return ConfluenceClient.ReadFailure.defect(FailureKind.VALIDATION,
                        "Invalid Confluence search input").attempt("searchPages", "defect",
                                new SearchPagesOutput("", Collections.emptyList(), ""), Receipt.empty());
            }

            Receipt receipt = Receipt.empty();
            SearchPagesOutput empty = new SearchPagesOutput(cql, Collections.emptyList(), "");
            try {
                ConfluenceClient.Session session = client.openSession(call);
                ConfluenceClient.Exchange exchange = session.get(path);
                receipt = session.receipt(exchange, "");
                SearchPagesOutput output = ConfluencePages.searchResults(exchange.readDocument(), cql,
                        input.filter.modifiedSince);
                return QueryAttempt.branch("searched", output, receipt, null);
            } catch (ConfluenceClient.ReadFailure failure) {
                return failure.attempt("searchPages", failure.branch, empty, receipt);
            } catch (IllegalArgumentException invalid) {
                return ConfluenceClient.ReadFailure.invalid(FailureKind.PROTOCOL)
                        .attempt("searchPages", "invalidResponse", empty, receipt);
            }
        }
    }

    static final class Get implements Query<GetPageInput, Page> {
        private final ConfluenceClient client;
        private final QueryDefinition definition = ConfluenceClient.queryDefinition("getPage");

        Get(ConfluenceClient client) {
            this.client = client;
        }

        @Override public QueryDefinition definition() {
            return definition;
        }

        @Override public QueryAttempt<Page> invoke(Call call, GetPageInput input) throws InterruptedException {
            GetPageInput request = input == null ? new GetPageInput("", "", "", 0) : input;
            String pageId = request.pageId.trim();
            String representation = request.bodyRepresentation.isEmpty() ? "storage" : request.bodyRepresentation;
            String format = request.bodyFormat.isEmpty() ? "markdown" : request.bodyFormat;
            int limit = request.maxBodyCharacters == 0 ? 32768 : request.maxBodyCharacters;
            if (!ConfluencePages.isId(pageId) || !("storage".equals(representation) || "atlas_doc_format".equals(representation))
                    || !("markdown".equals(format) || "plainText".equals(format)) || limit < 1 || limit > 131072)
                return ConfluenceClient.ReadFailure.defect(FailureKind.VALIDATION, "Invalid Confluence page read input")
                        .attempt("getPage", "defect", ConfluencePages.EMPTY_PAGE, Receipt.empty());

            Receipt receipt = Receipt.empty();
            try {
                ConfluenceClient.Session session = client.openSession(call);
                ConfluenceClient.Exchange exchange = session.get("/wiki/api/v2/pages/" + pageId
                        + "?body-format=" + representation);
                receipt = session.receipt(exchange, pageId);
                Page page = ConfluencePages.readPage(exchange.readDocument(), representation, format, limit);
                return QueryAttempt.branch("found", page, session.receipt(exchange, page.id), null);
            } catch (ConfluenceClient.ReadFailure failure) {
                String branch = "providerRejected".equals(failure.branch) && failure.kind == FailureKind.NOT_FOUND
                        ? "notFound" : failure.branch;
                return failure.attempt("getPage", branch, ConfluencePages.EMPTY_PAGE, receipt);
            } catch (IllegalArgumentException invalid) {
                return ConfluenceClient.ReadFailure.invalid(FailureKind.PROTOCOL)
                        .attempt("getPage", "invalidResponse", ConfluencePages.EMPTY_PAGE, receipt);
            }
        }
    }
}
