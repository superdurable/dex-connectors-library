// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.io.IOException;
import java.time.format.DateTimeFormatter;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.BiFunction;
import java.util.function.Function;

final class ZohoMutations {
    private static final Set<String> TRIGGERS = new HashSet<>(Arrays.asList("workflow", "approval", "blueprint"));
    private static final Set<Integer> REFUSAL_STATUS = new HashSet<>(Arrays.asList(400, 401, 403, 404, 411, 413, 414, 415, 422));
    private static final Set<String> REFUSAL_CODE = new HashSet<>(Arrays.asList(
            "OAUTH_SCOPE_MISMATCH", "NO_PERMISSION", "AUTHORIZATION_FAILED", "INVALID_MODULE",
            "NOT_SUPPORTED", "INVALID_URL_PATTERN", "INVALID_REQUEST_METHOD"));

    private ZohoMutations() {}

    static Mutation<UpsertRecordInput, UpsertRecordOutput> upsert(ZohoCrmClient client) {
        return new WriteMutation<>(client, "upsertRecord", "upserted", true, ZohoMutations::upsertRequest,
                (request, result) -> new UpsertRecordOutput(request.module, result.id,
                        "insert".equals(result.action), result.duplicateField, result.createdAt, result.modifiedAt, null),
                (module, errors) -> new UpsertRecordOutput(module, "", false, "", "", "", errors));
    }

    static Mutation<UpdateRecordInput, UpdateRecordOutput> update(ZohoCrmClient client) {
        return new WriteMutation<>(client, "updateRecord", "updated", false, ZohoMutations::updateRequest,
                (request, result) -> new UpdateRecordOutput(request.module, result.id, result.modifiedAt, null),
                (module, errors) -> new UpdateRecordOutput(module, "", "", errors));
    }

    private static WriteRequest upsertRequest(UpsertRecordInput input) {
        CoqlQueries.requireApiName(input.module);
        ObjectNode body = body(input.fields, input.triggers, input.shouldSkipAutomation);
        CoqlQueries.validateFields(input.duplicateCheckFields, 1, false);
        if (input.duplicateCheckFields.size() > 3)
            throw new IllegalArgumentException("Zoho CRM upserts accept up to three duplicate-check fields");
        for (String name : input.duplicateCheckFields) {
            if (!hasValue(input.fields.get(name)))
                throw new IllegalArgumentException("Zoho CRM duplicate-check fields must contain nonempty values");
            body.withArray("duplicate_check_fields").add(name);
        }
        return new WriteRequest(input.module, "", "POST", "/" + input.module + "/upsert", body);
    }

    private static WriteRequest updateRequest(UpdateRecordInput input) {
        CoqlQueries.requireApiName(input.module);
        if (!CoqlQueries.isRecordId(input.recordId)) throw new IllegalArgumentException("Invalid Zoho CRM record ID");
        return new WriteRequest(input.module, input.recordId, "PUT", "/" + input.module + "/" + input.recordId,
                body(input.fields, input.triggers, input.shouldSkipAutomation));
    }

    private static ObjectNode body(Map<String, JsonNode> fields, List<String> triggers, boolean skip) {
        if (fields.isEmpty() || fields.size() > 200)
            throw new IllegalArgumentException("Zoho CRM writes accept one to 200 fields");
        ObjectNode payload = RecordResults.JSON.createObjectNode();
        ObjectNode record = payload.putArray("data").addObject();
        for (Map.Entry<String, JsonNode> field : fields.entrySet()) {
            String name = field.getKey();
            if (!CoqlQueries.isApiName(name) || "id".equalsIgnoreCase(name))
                throw new IllegalArgumentException("Invalid Zoho CRM write field");
            if (field.getValue() == null || field.getValue().isMissingNode())
                throw new IllegalArgumentException("Zoho CRM write fields must contain JSON values");
            record.set(name, field.getValue());
        }
        if (skip && !triggers.isEmpty())
            throw new IllegalArgumentException("Choose explicit Zoho CRM triggers or skip automation");
        Set<String> seen = new HashSet<>();
        for (String trigger : triggers) {
            if (!TRIGGERS.contains(trigger) || !seen.add(trigger))
                throw new IllegalArgumentException("Invalid or duplicate Zoho CRM automation trigger");
            payload.withArray("trigger").add(trigger);
        }
        if (skip) payload.putArray("trigger");
        return payload;
    }

    private static boolean hasValue(JsonNode value) {
        if (value == null || value.isNull() || value.isMissingNode()) return false;
        if (value.isContainerNode()) return !value.isEmpty();
        return !value.isTextual() || value.textValue().codePoints()
                .anyMatch(point -> !Character.isWhitespace(point) && !Character.isSpaceChar(point) && point != 0x85);
    }

    private static final class WriteRequest {
        private final String module;
        private final String id;
        private final String method;
        private final String path;
        private final ObjectNode body;

        private WriteRequest(String module, String id, String method, String path, ObjectNode body) {
            this.module = module;
            this.id = id;
            this.method = method;
            this.path = path;
            this.body = body;
        }
    }

    private static final class WriteResult {
        private final String id;
        private final String action;
        private final String duplicateField;
        private final String createdAt;
        private final String modifiedAt;

        private WriteResult(String id, String action, String duplicateField, String createdAt, String modifiedAt) {
            this.id = id;
            this.action = action;
            this.duplicateField = duplicateField;
            this.createdAt = createdAt;
            this.modifiedAt = modifiedAt;
        }

        private static WriteResult read(byte[] body) throws IOException {
            JsonNode document = RecordResults.JSON.readTree(body);
            JsonNode data = document == null ? null : document.path("data");
            if (data == null || !data.isArray() || data.size() != 1) throw new IOException("Invalid CRM write result");
            JsonNode entry = data.get(0);
            JsonNode details = entry.path("details");
            String id = details.path("id").textValue();
            if (!"SUCCESS".equals(entry.path("code").textValue()) || !CoqlQueries.isRecordId(id))
                throw new IOException("Invalid CRM write result");
            String action = text(entry.path("action"));
            String duplicate = entry.path("duplicate_field").textValue();
            return new WriteResult(id, action, CoqlQueries.isApiName(duplicate) ? duplicate : "",
                    timestamp(details.path("Created_Time")), timestamp(details.path("Modified_Time")));
        }

        private static String timestamp(JsonNode value) throws IOException {
            String timestamp = text(value);
            if (timestamp.isEmpty() || timestamp.startsWith("0001-01-01T00:00:00Z")) return "";
            try {
                return DateTimeFormatter.ISO_OFFSET_DATE_TIME.format(CoqlQueries.parseRecordTime(timestamp));
            } catch (IllegalArgumentException malformed) {
                return "";
            }
        }

        private static String text(JsonNode value) throws IOException {
            if (value.isMissingNode() || value.isNull()) return "";
            if (!value.isTextual()) throw new IOException("Invalid CRM write field");
            return value.textValue();
        }
    }

    private static final class WriteMutation<I, O> implements Mutation<I, O> {
        private final ZohoCrmClient client;
        private final String operation;
        private final String successfulBranch;
        private final boolean isUpsert;
        private final Function<I, WriteRequest> prepare;
        private final BiFunction<WriteRequest, WriteResult, O> success;
        private final BiFunction<String, List<ProviderError>, O> rejection;
        private final MutationDefinition definition;

        private WriteMutation(ZohoCrmClient client, String operation, String successfulBranch, boolean isUpsert,
                Function<I, WriteRequest> prepare, BiFunction<WriteRequest, WriteResult, O> success,
                BiFunction<String, List<ProviderError>, O> rejection) {
            this.client = client;
            this.operation = operation;
            this.successfulBranch = successfulBranch;
            this.isUpsert = isUpsert;
            this.prepare = prepare;
            this.success = success;
            this.rejection = rejection;
            this.definition = ZohoCrmClient.mutationDefinition(operation);
        }

        @Override public MutationDefinition definition() {
            return definition;
        }

        @Override public String idempotencyKey(CallId callId, I input) {
            return callId.value();
        }

        @Override public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
            final WriteRequest request;
            try {
                if (input == null) throw new IllegalArgumentException("Missing Zoho CRM write input");
                request = prepare.apply(input);
            } catch (IllegalArgumentException invalid) {
                return MutationAttempt.branch("defect", rejection.apply("", null), Receipt.empty(),
                        failure(FailureKind.VALIDATION, invalid.getMessage()));
            }
            final byte[] payload;
            try {
                payload = RecordResults.JSON.writeValueAsBytes(request.body);
            } catch (IOException invalid) {
                return MutationAttempt.branch("defect", rejection.apply("", null), Receipt.empty(),
                        failure(FailureKind.LOCAL_DEFECT, "Could not encode Zoho CRM write"));
            }
            CrmResponse response = client.exchangeWrite(call, request.method, request.path, payload, isUpsert);
            if (response.failure != null) return rejected(call, request, response);
            try {
                WriteResult result = WriteResult.read(response.body);
                if (!isUpsert && !request.id.equals(result.id)) throw new IOException("CRM write ID mismatch");
                return MutationAttempt.branch(successfulBranch, success.apply(request, result), response.receipt(call, result.id));
            } catch (IOException unknown) {
                return MutationAttempt.retry(failure(FailureKind.PROTOCOL, "Zoho CRM write outcome could not be confirmed"));
            }
        }

        private MutationAttempt<O> rejected(Call call, WriteRequest request, CrmResponse response) {
            Failure problem = failure(response.failure, "Zoho CRM write did not complete");
            if (response.failureBranch.isEmpty()) return MutationAttempt.retry(problem, response.retryAfter);
            if ("invalidResponse".equals(response.failureBranch)) return MutationAttempt.retry(problem);
            if (response.status >= 300 && !REFUSAL_STATUS.contains(response.status))
                return MutationAttempt.retry(failure(FailureKind.AVAILABILITY, "Zoho CRM write outcome is unknown"), response.retryAfter);
            String branch = rejectionBranch(response);
            String module = response.status == 0 ? "" : request.module;
            return MutationAttempt.branch(branch, rejection.apply(module, response.error.providerErrors()),
                    response.receipt(call, request.id), problem);
        }

        private String rejectionBranch(CrmResponse response) {
            if (response.status == 0) return response.failureBranch;
            if ("DUPLICATE_DATA".equals(response.error.code)) return "conflict";
            if (!isUpsert && response.error.isInvalidRecordId()) return "notFound";
            if (REFUSAL_CODE.contains(response.error.code)
                    || response.status >= 300 && response.status != 400 && response.status != 422)
                return "providerRejected";
            return "recordRejected";
        }

        private Failure failure(FailureKind kind, String message) {
            return new Failure(kind, ZohoCrmClient.CONNECTOR_ID, operation, message);
        }
    }
}
