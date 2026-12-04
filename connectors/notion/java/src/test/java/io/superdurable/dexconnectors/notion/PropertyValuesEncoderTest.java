// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.Arrays;
import java.util.Collections;
import java.util.Map;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class PropertyValuesEncoderTest {
    @Test
    void encodesWritablePropertyTypesUsingNotionWireNamesAndExplicitClears() throws Exception {
        String id = "1f3c9a2e-5b7d-4e8a-9c01-23456789abcd";
        Map<String, PropertyValue> values = NotionClient.JSON.readValue("{"
                + "\"Name\":{\"type\":\"title\",\"text\":\"Ada\"},"
                + "\"Notes\":{\"type\":\"rich_text\"},"
                + "\"Points\":{\"type\":\"number\",\"number\":0},"
                + "\"Done\":{\"type\":\"checkbox\",\"checkbox\":false},"
                + "\"Choice\":{\"type\":\"select\",\"option\":\" First \"},"
                + "\"State\":{\"type\":\"status\",\"option\":\"Ready\"},"
                + "\"Tags\":{\"type\":\"multi_select\",\"options\":[\"One\",\"Two\"]},"
                + "\"Due\":{\"type\":\"date\",\"date\":{\"start\":\"2028-02-29\",\"end\":\"2028-03-01\",\"timeZone\":\"UTC\"}},"
                + "\"Link\":{\"type\":\"url\",\"url\":\" https://example.com/ \"},"
                + "\"Email\":{\"type\":\"email\",\"email\":\"ada@maïl.example\"},"
                + "\"Phone\":{\"type\":\"phone_number\",\"phoneNumber\":\"+1 206 555 0100\"},"
                + "\"Owners\":{\"type\":\"people\",\"userIds\":[\"" + id + "\",\"1F3C9A2E5B7D4E8A9C0123456789ABCD\"]},"
                + "\"Tasks\":{\"type\":\"relation\",\"pageIds\":[\"" + id + "\"]},"
                + "\"Cleared\":{\"type\":\"select\"}}", new TypeReference<Map<String, PropertyValue>>() {});
        JsonNode expected = NotionClient.JSON.readTree("{"
                + "\"Name\":{\"title\":[{\"type\":\"text\",\"text\":{\"content\":\"Ada\"}}]},"
                + "\"Notes\":{\"rich_text\":[]},\"Points\":{\"number\":0.0},\"Done\":{\"checkbox\":false},"
                + "\"Choice\":{\"select\":{\"name\":\"First\"}},\"State\":{\"status\":{\"name\":\"Ready\"}},"
                + "\"Tags\":{\"multi_select\":[{\"name\":\"One\"},{\"name\":\"Two\"}]},"
                + "\"Due\":{\"date\":{\"start\":\"2028-02-29\",\"end\":\"2028-03-01\",\"time_zone\":\"UTC\"}},"
                + "\"Link\":{\"url\":\"https://example.com/\"},\"Email\":{\"email\":\"ada@maïl.example\"},"
                + "\"Phone\":{\"phone_number\":\"+1 206 555 0100\"},"
                + "\"Owners\":{\"people\":[{\"object\":\"user\",\"id\":\"" + id + "\"}]},"
                + "\"Tasks\":{\"relation\":[{\"id\":\"" + id + "\"}]},\"Cleared\":{\"select\":null}}");
        assertEquals(expected, PropertyValuesEncoder.properties(values));
    }

    @Test
    void rejectsIncompatibleAndInvalidValues() throws Exception {
        for (String json : Arrays.asList(
                "{\"type\":\"checkbox\"}", "{\"type\":\"status\"}", "{\"type\":\"files\"}",
                "{\"type\":\"number\",\"number\":0,\"checkbox\":false}",
                "{\"type\":\"multi_select\",\"options\":[\"Same\",\"Same \"]}",
                "{\"type\":\"select\",\"option\":\"one,two\"}",
                "{\"type\":\"email\",\"email\":\"Ada <ada@example.com>\"}",
                "{\"type\":\"date\",\"date\":{\"start\":\"2028-02-29\",\"timeZone\":\"Invalid zone\"}}",
                "{\"type\":\"url\",\"url\":\"https:///example.com\"}")) {
            PropertyValue value = NotionClient.JSON.readValue(json, PropertyValue.class);
            assertThrows(IllegalArgumentException.class,
                    () -> PropertyValuesEncoder.properties(Collections.singletonMap("Property", value)));
        }
    }

    @Test
    void splitsAtUtf16BoundaryWithoutSplittingTheSurrogatePair() {
        char[] ascii = new char[1999];
        Arrays.fill(ascii, 'a');
        String first = new String(ascii);
        String text = first + "🐈b";
        JsonNode chunks = PropertyValuesEncoder.richText(text, 2001);
        assertEquals(2, chunks.size());
        assertEquals(first, chunks.get(0).at("/text/content").asText());
        assertEquals("🐈b", chunks.get(1).at("/text/content").asText());
        assertThrows(IllegalArgumentException.class, () -> PropertyValuesEncoder.richText(text, 2000));
    }
}
