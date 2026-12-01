// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;
import io.superdurable.dexconnectors.sdk.*;
import org.junit.jupiter.api.Test;

class DocumentTextResponseTest {
  private final ObjectMapper json = new ObjectMapper();

  private ObjectNode document() throws Exception {
    return (ObjectNode) json.readTree(getClass().getResource("/policy.json"));
  }

  private QueryAttempt<GetDocumentTextOutput> decode(JsonNode document, long limit)
      throws Exception {
    return DocumentTextResponse.decode(
        json.writeValueAsBytes(document), "markdown", limit, Receipt.empty());
  }

  @Test
  void treatsNullOptionalProviderFieldsAsAbsent() throws Exception {
    ObjectNode doc = document();
    ArrayNode content = (ArrayNode) doc.at("/tabs/0/documentTab/body/content");
    content.removeAll();
    ArrayNode parts =
        content.addObject().put("endIndex", 2).putObject("paragraph").putArray("elements");
    parts.addObject().putObject("textRun").putNull("content");
    parts
        .addObject()
        .putObject("richLink")
        .putObject("richLinkProperties")
        .put("title", "Guide")
        .putNull("uri");
    assertEquals("Guide", decode(doc, 8).getValue().text);
  }

  @Test
  void allowsViewerAndReportsChildTabs() throws Exception {
    ObjectNode doc = document();
    doc.remove("revisionId");
    ArrayNode tabs = (ArrayNode) doc.get("tabs");
    JsonNode child = tabs.remove(1);
    ((ObjectNode) tabs.get(0)).putArray("childTabs").add(child);
    QueryAttempt<GetDocumentTextOutput> result = decode(doc, 10000);
    assertEquals("read", result.getBranch());
    JsonNode value = json.valueToTree(result.getValue());
    assertFalse(value.has("revisionId"));
    assertTrue(value.path("hasOtherTabs").booleanValue());
    assertEquals("policyDoc1", value.path("documentId").textValue());
  }

  @Test
  void boundsRenderedUtf8BytesAndRetainsIdentityOnOverflow() throws Exception {
    ObjectNode doc = document();
    ArrayNode content = (ArrayNode) doc.at("/tabs/0/documentTab/body/content");
    content.removeAll();
    ObjectNode paragraph = content.addObject().put("endIndex", 4).putObject("paragraph");
    paragraph.putArray("elements").addObject().putObject("textRun").put("content", "猫\n");
    assertEquals(3, decode(doc, 3).getValue().byteCount);
    QueryAttempt<GetDocumentTextOutput> overflow = decode(doc, 2);
    assertEquals("tooLarge", overflow.getBranch());
    JsonNode value = json.valueToTree(overflow.getValue());
    assertEquals(0, value.path("byteCount").longValue());
    assertFalse(value.has("text"));
    assertEquals("rev-policy-7", value.path("revisionId").textValue());
  }

  @Test
  void rejectsMalformedProviderDataBeforeRendering() throws Exception {
    for (String path :
        new String[] {
          "/tabs/0/documentTab/body/content/1/paragraph/elements/0/textRun",
          "/tabs/0/tabProperties",
          "/tabs/0/documentTab/body/content/2",
          "/tabs/1/documentTab/body"
        }) {
      ObjectNode doc = document();
      ObjectNode field = (ObjectNode) doc.at(path);
      if (path.endsWith("textRun")) field.put("content", 17);
      else if (path.endsWith("tabProperties")) field.put("tabId", "bad/tab");
      else if (path.endsWith("2")) field.put("endIndex", 1.5);
      else field.put("content", "secret provider detail");
      QueryAttempt<GetDocumentTextOutput> result = decode(doc, 10000);
      assertEquals("invalidResponse", result.getBranch());
      assertEquals("", result.getValue().documentId);
    }
  }
}
