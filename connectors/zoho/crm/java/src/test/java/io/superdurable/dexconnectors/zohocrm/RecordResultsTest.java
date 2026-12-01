// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Stream;
import org.junit.jupiter.api.DynamicTest;
import org.junit.jupiter.api.TestFactory;

class RecordResultsTest {
    private static final ObjectMapper JSON = RecordResults.JSON;

    @TestFactory
    Stream<DynamicTest> outcomesMatchGoProviderBodies() throws IOException {
        String file = System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE",
                "../../../../conformance/connectors/zoho/crm/scenarios.json");
        JsonNode scenarios = JSON.readTree(Paths.get(file).toFile()).required("scenarios");
        List<DynamicTest> tests = new ArrayList<>();
        for (JsonNode scenario : scenarios) {
            JsonNode exchange = scenario.at("/exchanges/0");
            int status = exchange.path("status").asInt();
            if (status < 200 || status >= 300) continue;
            String operation = scenario.required("operation").asText();
            switch (operation) {
                case "findRecords":
                case "listModifiedRecords":
                case "getRecord":
                case "listModuleFields":
                    tests.add(DynamicTest.dynamicTest(scenario.required("name").asText(),
                            () -> compare(operation, scenario, exchange.path("body").asText(""))));
                    break;
                default:
                    break;
            }
        }
        if (tests.isEmpty()) throw new IllegalArgumentException("Fixture has no CRM read responses");
        return tests.stream();
    }

    private static void compare(String operation, JsonNode scenario, String wire) throws IOException {
        JsonNode input = scenario.required("input");
        byte[] body = wire.getBytes(StandardCharsets.UTF_8);
        String branch = scenario.requiredAt("/expected/branch").asText();
        if ("invalidResponse".equals(branch)) {
            assertThrows(IOException.class, () -> project(operation, input, body));
            return;
        }
        Object output = project(operation, input, body);
        if ("notFound".equals(branch) && "getRecord".equals(operation)) {
            assertNull(output);
            return;
        }
        assertEquals(scenario.requiredAt("/expected/output"),
                JSON.readTree(JSON.writeValueAsBytes(output)));
    }

    private static Object project(String operation, JsonNode input, byte[] body) throws IOException {
        switch (operation) {
            case "findRecords":
                return RecordResults.find(JSON.treeToValue(input, FindRecordsInput.class), body);
            case "listModifiedRecords":
                return RecordResults.modified(JSON.treeToValue(input, ListModifiedRecordsInput.class), body);
            case "getRecord":
                return RecordResults.get(JSON.treeToValue(input, GetRecordInput.class), body);
            case "listModuleFields":
                return RecordResults.moduleFields(JSON.treeToValue(input, ListModuleFieldsInput.class), body);
            default:
                throw new AssertionError("Unexpected Zoho CRM read operation");
        }
    }
}
