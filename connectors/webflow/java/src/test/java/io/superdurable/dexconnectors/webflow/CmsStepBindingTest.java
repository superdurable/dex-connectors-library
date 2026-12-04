// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;

import org.junit.jupiter.api.Test;

class CmsStepBindingTest {
    @Test
    void liveAndStagedReadsCannotBeInterchanged() {
        WebflowClient client = new WebflowClient(call -> new SecretString("test-token"));
        ConnectionRef connection = new ConnectionRef("webflow", "webflow");
        StepAnnotations annotations =
                new StepAnnotations("webflow", "Webflow", "Read published items.");
        assertThrows(
                IllegalArgumentException.class,
                () ->
                        WebflowSteps.newListLiveCollectionItemsStep(
                                "ListPublished",
                                ListCollectionItemsInput.class,
                                annotations,
                                client.listCollectionItems(),
                                connection,
                                page -> page));
        assertThrows(
                IllegalArgumentException.class,
                () ->
                        WebflowSteps.newGetCollectionItemStep(
                                "GetStaged",
                                GetCollectionItemInput.class,
                                annotations,
                                client.getLiveCollectionItem(),
                                connection,
                                item -> item));
    }

    @Test
    void restoringDataWithTheApplicationMapperPreservesDecimalPrecision() throws Exception {
        com.fasterxml.jackson.databind.ObjectMapper application =
                new com.fasterxml.jackson.databind.ObjectMapper();
        String decimal = "0.123456789012345678901234567890123456789";
        GetCollectionItemOutput item =
                application.readValue(
                        "{\"data\":{\"id\":\"item\",\"fieldData\":{\"score\":" + decimal + "}}}",
                        GetCollectionItemOutput.class);
        assertEquals(
                new java.math.BigDecimal(decimal), item.data.at("/fieldData/score").decimalValue());
        assertTrue(application.writeValueAsString(item).contains(decimal));
    }
}
