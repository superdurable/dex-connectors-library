// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import java.util.Collections;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class CreatePageBodyTest {
    @Test
    void rendersPlainTextParagraphsAndPreservesSingleLineBreaks() {
        JsonNode blocks = CreatePageOperation.bodyParagraphs(" \r\nFirst line\r\nsecond line\r\n \t\r\n  *literal*\n\nthird ");
        assertEquals(3, blocks.size());
        assertEquals("First line\nsecond line", blocks.get(0).at("/paragraph/rich_text/0/text/content").asText());
        assertEquals("*literal*", blocks.get(1).at("/paragraph/rich_text/0/text/content").asText());
        assertEquals("third", blocks.get(2).at("/paragraph/rich_text/0/text/content").asText());
        assertTrue(CreatePageOperation.bodyParagraphs("\r\n \t").isEmpty());
    }

    @Test
    void boundsParagraphsAndUnicodeCharactersBeforeDispatch() {
        String paragraphs = String.join("\n\n", Collections.nCopies(101, "paragraph"));
        assertThrows(IllegalArgumentException.class, () -> CreatePageOperation.bodyParagraphs(paragraphs));
        String tooLong = String.join("", Collections.nCopies(50_001, "🪶"));
        assertThrows(IllegalArgumentException.class, () -> CreatePageOperation.bodyParagraphs(tooLong));
    }
}
