// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

final class RecordResults {
    static final ObjectMapper JSON = new ObjectMapper()
            .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
            .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);

    private RecordResults() {}

    static FindRecordsOutput find(FindRecordsInput input, byte[] body) throws IOException {
        RecordPage page = records(input.module, body);
        validateRecordCount(page.records, CoqlQueries.pageSize(input.limit, 10));
        int following = input.offset + page.records.size();
        int nextOffset = page.hasMore && !page.records.isEmpty() && following < 100_000 ? following : 0;
        return new FindRecordsOutput(input.module, page.records, nextOffset);
    }

    static ListModifiedRecordsOutput modified(ListModifiedRecordsInput input, byte[] body) throws IOException {
        RecordPage page = records(input.module, body);
        validateRecordCount(page.records, CoqlQueries.pageSize(input.limit, 100));
        RecordWatermark watermark = RecordWatermark.start(input);
        for (ZohoRecord record : page.records) {
            JsonNode time = record.fields.get(CoqlQueries.MODIFIED_TIME);
            if (time == null || !time.isTextual()) throw invalidResponse();
            try {
                watermark = watermark.advance(time.textValue(), record.id);
            } catch (IllegalArgumentException malformed) {
                throw invalidResponse();
            }
        }
        return new ListModifiedRecordsOutput(input.module, page.records,
                page.hasMore && !page.records.isEmpty(), watermark.cursor());
    }

    static ZohoRecord get(GetRecordInput input, byte[] body) throws IOException {
        List<ZohoRecord> records = records(input.module, body).records;
        if (records.isEmpty()) return null;
        if (records.size() != 1 || !input.recordId.equals(records.get(0).id)) throw invalidResponse();
        return records.get(0);
    }

    static ListModuleFieldsOutput moduleFields(ListModuleFieldsInput input, byte[] body) throws IOException {
        JsonNode document = JSON.readTree(body);
        if (document == null || !document.isObject() || !document.path("fields").isArray())
            throw invalidResponse();
        List<ModuleField> fields = new ArrayList<>();
        for (JsonNode entry : document.path("fields")) fields.add(moduleField(entry));
        return new ListModuleFieldsOutput(input.module, fields);
    }

    private static RecordPage records(String module, byte[] body) throws IOException {
        JsonNode document = JSON.readTree(body);
        if (document == null || document.isNull() || document.isMissingNode()) {
            return new RecordPage(Collections.emptyList(), false);
        }
        if (!document.isObject()) throw invalidResponse();
        JsonNode data = document.path("data");
        List<ZohoRecord> records = new ArrayList<>();
        if (data.isArray()) {
            for (JsonNode row : data) records.add(record(module, row));
        } else if (!data.isNull() && !data.isMissingNode()) {
            throw invalidResponse();
        }
        JsonNode info = optionalObject(document.path("info"));
        return new RecordPage(records, bool(info.path("more_records")));
    }

    private static ZohoRecord record(String module, JsonNode row) throws IOException {
        JsonNode id = row.path("id");
        if (!row.isObject() || !id.isTextual() || !CoqlQueries.isRecordId(id.textValue()))
            throw invalidResponse();
        Map<String, JsonNode> fields = new LinkedHashMap<>();
        row.fields().forEachRemaining(entry -> {
            String name = entry.getKey();
            if (!"id".equals(name) && CoqlQueries.isFieldPath(name)) fields.put(name, entry.getValue());
        });
        return new ZohoRecord(module, id.textValue(), fields);
    }

    private static ModuleField moduleField(JsonNode field) throws IOException {
        JsonNode document = optionalObject(field);
        String name = text(document.path("api_name"));
        String type = text(document.path("data_type"));
        if (!CoqlQueries.isApiName(name) || type.isEmpty()) throw invalidResponse();
        JsonNode values = document.path("pick_list_values");
        List<PicklistValue> picklist = new ArrayList<>();
        if (values.isArray()) {
            for (JsonNode item : values) {
                JsonNode option = optionalObject(item);
                picklist.add(new PicklistValue(text(option.path("actual_value")),
                        text(option.path("display_value")), "unused".equals(text(option.path("type")))));
            }
        } else if (!values.isMissingNode() && !values.isNull()) {
            throw invalidResponse();
        }
        JsonNode lookup = optionalObject(optionalObject(document.path("lookup")).path("module"));
        String lookupModule = text(lookup.path("api_name"));
        JsonNode unique = document.path("unique");
        return new ModuleField(name, text(document.path("display_label")), type, bool(document.path("custom_field")),
                bool(document.path("read_only")), bool(document.path("system_mandatory")),
                unique.isObject() && !unique.isEmpty(), Math.max(0, integer(document.path("length"))),
                CoqlQueries.isApiName(lookupModule) ? lookupModule : "", picklist);
    }

    private static JsonNode optionalObject(JsonNode value) throws IOException {
        if (!value.isObject() && !value.isMissingNode() && !value.isNull()) throw invalidResponse();
        return value;
    }

    private static boolean bool(JsonNode value) throws IOException {
        if (value.isMissingNode() || value.isNull()) return false;
        if (!value.isBoolean()) throw invalidResponse();
        return value.booleanValue();
    }

    private static long integer(JsonNode value) throws IOException {
        if (value.isMissingNode() || value.isNull()) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong()) throw invalidResponse();
        return value.longValue();
    }

    private static String text(JsonNode value) throws IOException {
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual()) throw invalidResponse();
        return value.textValue();
    }

    private static void validateRecordCount(List<ZohoRecord> records, int limit) throws IOException {
        if (records.size() > limit) throw invalidResponse();
    }

    private static IOException invalidResponse() {
        return new IOException("Zoho CRM returned invalid record data");
    }

    private static final class RecordPage {
        private final List<ZohoRecord> records;
        private final boolean hasMore;

        private RecordPage(List<ZohoRecord> records, boolean hasMore) {
            this.records = records;
            this.hasMore = hasMore;
        }
    }
}
