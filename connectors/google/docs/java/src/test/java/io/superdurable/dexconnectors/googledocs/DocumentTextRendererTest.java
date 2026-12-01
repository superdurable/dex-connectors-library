// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import org.junit.jupiter.api.Test;

class DocumentTextRendererTest {
  private static final ObjectMapper JSON = new ObjectMapper();

  @Test
  void rendersGoPolicyDocumentInBothFormats() throws Exception {
    JsonNode tab =
        JSON.readTree(getClass().getResource("/policy.json"))
            .path("tabs")
            .path(0)
            .path("documentTab");
    for (boolean markdown : new boolean[] {false, true}) {
      String expected =
          new String(
              Files.readAllBytes(
                  Paths.get(
                      getClass().getResource("/policy." + (markdown ? "md" : "txt")).toURI())),
              StandardCharsets.UTF_8);
      assertEquals(expected, DocumentTextRenderer.render(tab, markdown));
    }
  }

  @Test
  void enforcesNestedTableLimit() {
    ObjectNode tab = JSON.createObjectNode();
    ObjectNode element = tab.putObject("body").putArray("content").addObject();
    for (int depth = 0; depth < 16; depth++)
      element =
          element
              .putObject("table")
              .putArray("tableRows")
              .addObject()
              .putArray("tableCells")
              .addObject()
              .putArray("content")
              .addObject();
    assertDoesNotThrow(() -> DocumentTextRenderer.render(tab, true));
    element.putObject("table").putArray("tableRows").addObject().putArray("tableCells").addObject();
    assertThrows(IllegalArgumentException.class, () -> DocumentTextRenderer.render(tab, true));
  }
}
