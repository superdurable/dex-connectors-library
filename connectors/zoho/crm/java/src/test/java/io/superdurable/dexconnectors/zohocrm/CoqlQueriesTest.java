// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Stream;
import org.junit.jupiter.api.DynamicTest;
import org.junit.jupiter.api.TestFactory;

class CoqlQueriesTest {
    private static final ObjectMapper JSON = new ObjectMapper();

    @TestFactory
    Stream<DynamicTest> queriesMatchGoRecordings() throws IOException {
        String file = System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE",
                "../../../../conformance/connectors/zoho/crm/scenarios.json");
        JsonNode scenarios = JSON.readTree(Paths.get(file).toFile()).required("scenarios");
        List<DynamicTest> tests = new ArrayList<>();
        for (JsonNode scenario : scenarios) {
            String operation = scenario.required("operation").asText();
            String name = scenario.required("name").asText();
            switch (operation) {
                case "findRecords":
                    tests.add(DynamicTest.dynamicTest(name, () -> compareFindRecords(scenario)));
                    break;
                case "listModifiedRecords":
                    tests.add(DynamicTest.dynamicTest(name, () -> compareModifiedRecords(scenario)));
                    break;
                default:
                    break;
            }
        }
        if (tests.isEmpty()) throw new IllegalArgumentException("Fixture has no COQL scenarios");
        return tests.stream();
    }

    private static void compareFindRecords(JsonNode scenario) throws IOException {
        FindRecordsInput input = JSON.treeToValue(scenario.required("input"), FindRecordsInput.class);
        if (isInvalidInput(scenario)) {
            assertThrows(IllegalArgumentException.class, () -> CoqlQueries.findRecords(input));
        } else {
            assertEquals(recordedStatement(scenario), CoqlQueries.findRecords(input));
        }
    }

    private static void compareModifiedRecords(JsonNode scenario) throws IOException {
        ListModifiedRecordsInput input = JSON.treeToValue(
                scenario.required("input"), ListModifiedRecordsInput.class);
        if (isInvalidInput(scenario)) {
            assertThrows(IllegalArgumentException.class, () -> CoqlQueries.listModifiedRecords(input));
            return;
        }
        assertEquals(recordedStatement(scenario), CoqlQueries.listModifiedRecords(input));
    }

    private static boolean isInvalidInput(JsonNode scenario) {
        return "defect".equals(scenario.requiredAt("/expected/branch").asText())
                && "VALIDATION".equals(scenario.requiredAt("/expected/failureKind").asText());
    }

    private static String recordedStatement(JsonNode scenario) {
        return scenario.requiredAt("/exchanges/0/requestBody/select_query").asText();
    }
}
