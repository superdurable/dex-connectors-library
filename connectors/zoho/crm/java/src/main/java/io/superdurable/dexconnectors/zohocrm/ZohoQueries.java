// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import java.io.IOException;
import java.util.Collections;
import java.util.function.Function;
import java.util.function.Predicate;

final class ZohoQueries {
    private static final ZohoRecord EMPTY_RECORD = new ZohoRecord("", "", null);

    private ZohoQueries() {}

    static Query<FindRecordsInput, FindRecordsOutput> find(ZohoCrmClient client) {
        return new ReadQuery<>(client, "findRecords", "found", new FindRecordsOutput("", null, 0),
                input -> Request.coql(CoqlQueries.findRecords(input)), RecordResults::find,
                result -> result.records.isEmpty());
    }

    static Query<GetRecordInput, ZohoRecord> get(ZohoCrmClient client) {
        return new ReadQuery<>(client, "getRecord", "found", EMPTY_RECORD, ZohoQueries::recordRequest,
                RecordResults::get, result -> result == null);
    }

    static Query<ListModifiedRecordsInput, ListModifiedRecordsOutput> modified(ZohoCrmClient client) {
        return new ReadQuery<>(client, "listModifiedRecords", "listed",
                new ListModifiedRecordsOutput("", null, false, ""),
                input -> Request.coql(CoqlQueries.listModifiedRecords(input)),
                RecordResults::modified, result -> false);
    }

    static Query<ListModuleFieldsInput, ListModuleFieldsOutput> fields(ZohoCrmClient client) {
        return new ReadQuery<>(client, "listModuleFields", "listed", new ListModuleFieldsOutput("", null),
                input -> {
                    CoqlQueries.requireApiName(input.module);
                    return Request.get("/settings/fields?" + query("module", input.module), "");
                }, RecordResults::moduleFields, result -> false);
    }

    private static Request recordRequest(GetRecordInput input) {
        CoqlQueries.requireApiName(input.module);
        if (!CoqlQueries.isRecordId(input.recordId)) throw new IllegalArgumentException("Invalid Zoho CRM record ID");
        CoqlQueries.validateFields(input.fields, 0, false);
        String path = "/" + input.module + "/" + input.recordId;
        if (!input.fields.isEmpty()) path += "?" + query("fields", String.join(",", input.fields));
        return Request.get(path, input.recordId);
    }

    private static String query(String name, String value) {
        return ProviderHttp.encodeQueryValues(Collections.singletonMap(name, Collections.singletonList(value)));
    }

    private static final class Request {
        private final String method;
        private final String path;
        private final byte[] payload;
        private final String recordId;

        private Request(String method, String path, byte[] payload, String recordId) {
            this.method = method;
            this.path = path;
            this.payload = payload;
            this.recordId = recordId;
        }

        private static Request get(String path, String recordId) {
            return new Request("GET", path, null, recordId);
        }

        private static Request coql(String statement) {
            try {
                byte[] payload = RecordResults.JSON.writeValueAsBytes(
                        RecordResults.JSON.createObjectNode().put("select_query", statement));
                return new Request("POST", "/coql", payload, "");
            } catch (IOException impossible) {
                throw new IllegalStateException("Failed to encode Zoho CRM query", impossible);
            }
        }
    }

    private interface Projection<I, O> {
        O read(I input, byte[] response) throws IOException;
    }

    private static final class ReadQuery<I, O> implements Query<I, O> {
        private final ZohoCrmClient client;
        private final String operation;
        private final String successBranch;
        private final O empty;
        private final Function<I, Request> prepare;
        private final Projection<I, O> project;
        private final Predicate<O> isMissing;
        private final QueryDefinition definition;

        private ReadQuery(ZohoCrmClient client, String operation, String successBranch, O empty,
                Function<I, Request> prepare, Projection<I, O> project, Predicate<O> isMissing) {
            this.client = client;
            this.operation = operation;
            this.successBranch = successBranch;
            this.empty = empty;
            this.prepare = prepare;
            this.project = project;
            this.isMissing = isMissing;
            this.definition = ZohoCrmClient.definition(operation);
        }

        @Override public QueryDefinition definition() {
            return definition;
        }

        @Override public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
            final Request request;
            try {
                if (input == null) throw new IllegalArgumentException("Missing Zoho CRM input");
                request = prepare.apply(input);
            } catch (IllegalArgumentException invalid) {
                return QueryAttempt.branch("defect", empty, Receipt.empty(),
                        failure(FailureKind.VALIDATION, invalid.getMessage()));
            }
            CrmResponse response = client.exchange(call, request.method, request.path, request.payload);
            Receipt receipt = response.receipt(call, request.recordId);
            boolean isRecordRead = "getRecord".equals(operation);
            if (response.failure != null) {
                Failure problem = failure(response.failure, "Zoho CRM request failed");
                if (response.failureBranch.isEmpty()) return QueryAttempt.retry(problem, response.retryAfter);
                String branch = isRecordRead && response.error.isInvalidRecordId() ? "notFound" : response.failureBranch;
                return QueryAttempt.branch(branch, empty, receipt, problem);
            }
            try {
                O value = project.read(input, response.body);
                if (isMissing.test(value)) {
                    return QueryAttempt.branch("notFound", value == null ? empty : value, receipt,
                            isRecordRead ? failure(FailureKind.NOT_FOUND, "Zoho CRM returned no matching record") : null);
                }
                return QueryAttempt.branch(successBranch, value, receipt);
            } catch (IOException malformed) {
                return QueryAttempt.branch("invalidResponse", empty, receipt,
                        failure(FailureKind.PROTOCOL, "Zoho CRM returned invalid data"));
            }
        }

        private Failure failure(FailureKind kind, String message) {
            return new Failure(kind, ZohoCrmClient.CONNECTOR_ID, operation, message);
        }
    }
}
