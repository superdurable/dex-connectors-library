// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import org.junit.jupiter.api.*;

class DocumentEditBatchTest {
  private final ObjectMapper json = new ObjectMapper();

  @TestFactory
  Iterable<DynamicTest> matchesGoRecordedBatches() throws Exception {
    Path fixture =
        Paths.get(
            System.getenv()
                .getOrDefault(
                    "CONNECTOR_CONFORMANCE_FIXTURE",
                    "../../../../conformance/connectors/google/docs/scenarios.json"));
    List<DynamicTest> tests = new ArrayList<>();
    Set<String> cases =
        new HashSet<>(Arrays.asList("append_appended", "replace_replaced", "replace_placeholders"));
    for (JsonNode scenario : json.readTree(fixture.toFile()).path("scenarios")) {
      String name = scenario.path("name").asText();
      if (!cases.remove(name)) continue;
      tests.add(
          DynamicTest.dynamicTest(
              name,
              () -> {
                JsonNode exchanges = scenario.path("exchanges");
                DocsDocument document =
                    DocsDocument.decode(
                        exchanges.path(0).path("body").asText().getBytes(StandardCharsets.UTF_8));
                ObjectNode batch;
                if (scenario.path("operation").asText().equals("appendText")) {
                  AppendTextInput input =
                      json.treeToValue(scenario.path("input"), AppendTextInput.class);
                  input.validate(1024);
                  batch = DocumentEditBatch.appendAtRevision(document, document.bodyText(), input);
                } else {
                  ReplaceDocumentTextInput input =
                      json.treeToValue(scenario.path("input"), ReplaceDocumentTextInput.class);
                  input.validate(1024);
                  batch = input.batchAtRevision(document, document.bodyText());
                }
                assertEquals(
                    exchanges.path(1).path("requestBody"),
                    json.readTree(json.writeValueAsBytes(batch)));
              }));
    }
    assertTrue(cases.isEmpty());
    return tests;
  }

  @Test
  void preservesUtf16PositionsAndRequiresMatchingRevision() throws Exception {
    ObjectNode doc = (ObjectNode) json.readTree(getClass().getResource("/policy.json"));
    ArrayNode content = (ArrayNode) doc.at("/tabs/0/documentTab/body/content");
    content.removeAll();
    content
        .addObject()
        .put("endIndex", 2)
        .putObject("paragraph")
        .putArray("elements")
        .addObject()
        .putObject("textRun")
        .put("content", "\n");
    DocsDocument document = DocsDocument.decode(json.writeValueAsBytes(doc));
    AppendTextInput input = new AppendTextInput(document.documentId, document.revisionId, "😀");
    ObjectNode batch = DocumentEditBatch.appendAtRevision(document, document.bodyText(), input);
    assertEquals("😀", batch.at("/requests/0/insertText/text").textValue());
    assertEquals(3, batch.at("/requests/1/deleteParagraphBullets/range/endIndex").asInt());
    assertThrows(
        IllegalArgumentException.class,
        () ->
            DocumentEditBatch.appendAtRevision(
                document, "\n", new AppendTextInput(document.documentId, "stale", "x")));
    assertTrue(input.isAlreadyApplied("first\n😀\n"));
    assertFalse(input.isAlreadyApplied("first😀\n"));
  }

  @Test
  void rejectsUnrepresentableTextAndCountsUtf8Bytes() {
    for (String invalid : Arrays.asList("", "\u0085", "\r", "x\ue020", "\udc00", "x\0"))
      assertThrows(
          IllegalArgumentException.class,
          () -> new AppendTextInput("doc", "revision", invalid).validate(100));
    AppendTextInput input = new AppendTextInput("doc", "revision", "😀");
    assertThrows(IllegalArgumentException.class, () -> input.validate(3));
    input.validate(4);
    for (String revision : Arrays.asList("", "a b", "r\u200b"))
      assertThrows(
          IllegalArgumentException.class,
          () -> new AppendTextInput("doc", revision, "text").validate(10));
  }

  @Test
  void neverBuildsPartialPlaceholderBatch() throws Exception {
    DocsDocument document =
        DocsDocument.decode(
            Files.readAllBytes(Paths.get(getClass().getResource("/policy.json").toURI())));
    ReplaceDocumentTextInput input =
        new ReplaceDocumentTextInput(
            document.documentId,
            document.revisionId,
            "placeholders",
            "",
            Arrays.asList(
                new ReplaceDocumentTextInput.Placeholder("{{effectiveDate}}", "today"),
                new ReplaceDocumentTextInput.Placeholder("{{owner}}", "Alice")));
    input.validate(100);
    String text = document.bodyText();
    assertTrue(text.contains("\ue907"));
    assertEquals(Collections.singletonList("{{owner}}"), input.missingPlaceholders(text));
    assertThrows(IllegalArgumentException.class, () -> input.batchAtRevision(document, text));
    assertFalse(input.isAlreadyApplied("today\n"));
    assertTrue(input.isAlreadyApplied("today Alice\n"));
  }
}
