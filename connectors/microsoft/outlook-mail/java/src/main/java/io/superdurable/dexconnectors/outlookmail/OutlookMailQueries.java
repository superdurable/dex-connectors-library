// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.io.IOException;
import java.util.Collections;

final class OutlookMailQueries {
    private static final String SEARCH = "searchMessages";
    private static final String GET = "getMessage";
    private static final SearchMessagesOutput EMPTY_PAGE = new SearchMessagesOutput("", Collections.emptyList(), false, "");
    private static final Message EMPTY_MESSAGE = new Message("", "", "", "", "", null, null, null, null, null,
            "0001-01-01T00:00:00Z", "", false, false, "", null, "", false, "", null, "", false, "", "", null, false);

    private OutlookMailQueries() {}

    static Query<SearchMessagesInput, SearchMessagesOutput> search(OutlookMailClient client) {
        return new SearchMessages(client);
    }

    static Query<GetMessageInput, Message> get(OutlookMailClient client) {
        return new GetMessage(client);
    }

    private static final class SearchMessages implements Query<SearchMessagesInput, SearchMessagesOutput> {
        private final OutlookMailClient client;
        private final QueryDefinition definition = OutlookMailClient.definition(SEARCH);

        SearchMessages(OutlookMailClient client) { this.client = client; }

        @Override public QueryDefinition definition() { return definition; }

        @Override public QueryAttempt<SearchMessagesOutput> invoke(Call call, SearchMessagesInput input) throws InterruptedException {
            MessageRequests.Search request;
            try {
                if (input == null) throw new IllegalArgumentException("Missing Outlook Mail search input");
                request = MessageRequests.search(input);
            } catch (IllegalArgumentException malformed) {
                return invalidInput(SEARCH, EMPTY_PAGE, malformed);
            }
            GraphResponse response = client.openSession(call).get(request.path, request.query, request.cursor, false);
            Receipt receipt = response.receipt(call, "", client.now());
            if (response.outcome != GraphResponse.Outcome.SUCCESS) return rejected(SEARCH, EMPTY_PAGE, response, receipt);
            try {
                return QueryAttempt.branch("searched", MessageResults.page(request.folder, response.body), receipt);
            } catch (IOException malformed) {
                return malformedResponse(SEARCH, EMPTY_PAGE, receipt);
            }
        }
    }

    private static final class GetMessage implements Query<GetMessageInput, Message> {
        private final OutlookMailClient client;
        private final QueryDefinition definition = OutlookMailClient.definition(GET);

        GetMessage(OutlookMailClient client) { this.client = client; }

        @Override public QueryDefinition definition() { return definition; }

        @Override public QueryAttempt<Message> invoke(Call call, GetMessageInput input) throws InterruptedException {
            String id;
            try {
                if (input == null) throw new IllegalArgumentException("Missing Outlook Mail message input");
                id = MessageRequests.messageId(input.messageId);
            } catch (IllegalArgumentException malformed) {
                return invalidInput(GET, EMPTY_MESSAGE, malformed);
            }
            OutlookMailClient.Session session = client.openSession(call);
            String path = "/messages/" + id;
            GraphResponse response = session.get(path, MessageRequests.messageProperties(), null, true);
            Receipt receipt = response.receipt(call, id, client.now());
            if (response.outcome != GraphResponse.Outcome.SUCCESS) return rejected(GET, EMPTY_MESSAGE, response, receipt);
            try {
                Message message = MessageResults.message(response.body);
                if (message.hasAttachments) {
                    GraphResponse listed = session.get(path + "/attachments", MessageRequests.attachmentProperties(), null, false);
                    receipt = listed.receipt(call, id, client.now());
                    if (listed.outcome != GraphResponse.Outcome.SUCCESS) return rejected(GET, EMPTY_MESSAGE, listed, receipt);
                    message = MessageResults.withAttachments(message, listed.body);
                }
                return QueryAttempt.branch("found", message, receipt);
            } catch (IOException malformed) {
                return malformedResponse(GET, EMPTY_MESSAGE, receipt);
            }
        }
    }

    private static <O> QueryAttempt<O> rejected(String operation, O empty, GraphResponse response, Receipt receipt) {
        String detail = response.status == 0 ? "Microsoft Graph request could not be completed"
                : "Microsoft Graph request failed (HTTP " + response.status + ")";
        Failure failure = new Failure(response.failure, OutlookMailClient.GRAPH_PROVIDER, operation, detail);
        switch (response.outcome) {
            case RETRY: case AMBIGUOUS: return QueryAttempt.retry(failure, response.retryAfter);
            case INVALID: return QueryAttempt.branch("invalidResponse", empty, receipt, failure);
            case DEFECT: return QueryAttempt.branch("defect", empty, receipt, failure);
            case MISSING_ITEM:
                if (GET.equals(operation)) return QueryAttempt.branch("notFound", empty, receipt, failure);
                return QueryAttempt.branch("providerRejected", empty, receipt, failure);
            default: return QueryAttempt.branch("providerRejected", empty, receipt, failure);
        }
    }

    private static <O> QueryAttempt<O> invalidInput(String operation, O empty, IllegalArgumentException invalid) {
        return QueryAttempt.branch("defect", empty, Receipt.empty(),
                new Failure(FailureKind.VALIDATION, OutlookMailClient.GRAPH_PROVIDER, operation, invalid.getMessage()));
    }

    private static <O> QueryAttempt<O> malformedResponse(String operation, O empty, Receipt receipt) {
        return QueryAttempt.branch("invalidResponse", empty, receipt,
                new Failure(FailureKind.PROTOCOL, OutlookMailClient.GRAPH_PROVIDER, operation, "Microsoft Graph returned invalid mail data"));
    }
}
