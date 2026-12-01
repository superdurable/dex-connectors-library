// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;
import io.superdurable.dexconnectors.conformance.MultipartForm;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Paths;
import java.util.*;
import org.junit.jupiter.api.Test;

class DriveCreateRequestTest {
  private static final ObjectMapper JSON = new ObjectMapper();

  private JsonNode createScenario() throws Exception {
    JsonNode cases =
        JSON.readTree(
                Paths.get("../../../../conformance/connectors/google/docs/scenarios.json").toFile())
            .required("scenarios");
    for (JsonNode scenario : cases)
      if ("create_created".equals(scenario.path("name").asText())) return scenario;
    throw new AssertionError("missing Go create fixture");
  }

  @Test
  void matchesDriveLookupUploadAndResponseRecordedByGo() throws Exception {
    JsonNode scenario = createScenario();
    CreateDocumentInput input =
        JSON.treeToValue(scenario.required("input"), CreateDocumentInput.class);
    input.validate(1024);
    String key = scenario.required("idempotencyKey").asText();
    JsonNode read = scenario.requiredAt("/exchanges/0"),
        upload = scenario.requiredAt("/exchanges/1");
    assertPath(read, DriveCreateRequest.lookupPath(key));
    DriveCreateRequest request = DriveCreateRequest.encode(input, key);
    assertPath(upload, request.path);
    MultipartForm.assertParts(
        "multipart/related",
        request.contentType,
        request.body,
        upload.requiredAt("/requestBody/$multipart"));
    assertThrows(
        AssertionError.class,
        () ->
            MultipartForm.assertParts(
                "multipart/form-data",
                request.contentType,
                request.body,
                upload.requiredAt("/requestBody/$multipart")));
    CreatedDocument doc =
        DriveDocumentLookup.document(
            upload.required("body").asText().getBytes(StandardCharsets.UTF_8));
    assertEquals(
        scenario.requiredAt("/expected/output/document"),
        JSON.readTree(JSON.writeValueAsBytes(doc)));
  }

  @Test
  void distinguishesMetadataOnlyAndMarkdownImports() throws Exception {
    DriveCreateRequest empty =
        DriveCreateRequest.encode(new CreateDocumentInput("A & B", null, "", ""), "key");
    assertEquals("/drive/v3/files", empty.path.split("\\?", 2)[0]);
    assertEquals("application/json; charset=UTF-8", empty.contentType);
    JsonNode metadata = JSON.readTree(empty.body);
    assertFalse(metadata.has("parents"));
    assertEquals("A & B", metadata.path("name").asText());
    assertEquals("key", metadata.at("/appProperties/dexIdempotencyKey").asText());
    DriveCreateRequest markdown =
        DriveCreateRequest.encode(
            new CreateDocumentInput("Heading", "root", "# 文档", "markdown"), "key");
    assertTrue(
        new String(markdown.body, StandardCharsets.UTF_8)
            .contains("Content-Type: text/markdown; charset=UTF-8\r\n\r\n# 文档\r\n"));
    assertTrue(
        URLDecoder.decode(DriveCreateRequest.lookupPath("a'b\\c"), "UTF-8")
            .contains("value='a\\'b\\\\c'"));
  }

  @Test
  void selectsEarliestAtNanosecondPrecisionIncludingTrashedFiles() throws Exception {
    ObjectNode page = JSON.createObjectNode().put("incompleteSearch", true);
    ArrayNode files = page.putArray("files");
    for (int i = 9; i >= 1; i--) {
      files
          .addObject()
          .put("id", "doc" + i)
          .put("mimeType", DriveCreateRequest.DOC_TYPE)
          .put("createdTime", "2026-11-01T00:00:00.00000000" + i + "Z")
          .put("trashed", i == 1);
    }
    DriveDocumentLookup found = DriveDocumentLookup.decode(JSON.writeValueAsBytes(page));
    assertTrue(found.incomplete);
    assertTrue(found.earliest.isTrashed);
    assertEquals("doc1", found.earliest.documentId);
    ((ObjectNode) files.get(0)).put("mimeType", "text/plain");
    assertThrows(
        java.io.IOException.class, () -> DriveDocumentLookup.decode(JSON.writeValueAsBytes(page)));
    assertEquals("doc9", DriveDocumentLookup.acceptedId(JSON.writeValueAsBytes(files.get(0))));
    assertEquals("", DriveDocumentLookup.acceptedId("{}".getBytes(StandardCharsets.UTF_8)));
  }

  @Test
  void rejectsMalformedLookupWithoutTreatingItAsAnEmptySearch() throws Exception {
    for (String wire :
        Arrays.asList(
            "{", "[]", "{\"incompleteSearch\":\"false\"}", "{\"files\":{}}", "{\"files\":[null]}"))
      assertThrows(
          java.io.IOException.class,
          () -> DriveDocumentLookup.decode(wire.getBytes(StandardCharsets.UTF_8)));
    DriveDocumentLookup empty =
        DriveDocumentLookup.decode("{\"files\":[]}".getBytes(StandardCharsets.UTF_8));
    assertNull(empty.earliest);
    assertFalse(empty.incomplete);
    ObjectNode file =
        JSON.createObjectNode().put("id", "doc").put("mimeType", DriveCreateRequest.DOC_TYPE);
    assertNull(DriveDocumentLookup.document(JSON.writeValueAsBytes(file)).createdTime);
    file.put("createdTime", "yesterday");
    assertThrows(
        java.io.IOException.class,
        () -> DriveDocumentLookup.document(JSON.writeValueAsBytes(file)));
  }

  @Test
  void validatesTitleFolderAndEncodedTextBeforeSending() {
    for (CreateDocumentInput input :
        Arrays.asList(
            new CreateDocumentInput("x\ny", "", "", ""),
            new CreateDocumentInput(" ", "", "", ""),
            new CreateDocumentInput("x", "bad/folder", "", ""),
            new CreateDocumentInput("x", "", "", "html"),
            new CreateDocumentInput("x", "", "😀", "markdown")))
      assertThrows(IllegalArgumentException.class, () -> input.validate(3));
    new CreateDocumentInput("x", "root", "😀", "").validate(4);
  }

  private static void assertPath(JsonNode exchange, String path) throws Exception {
    String[] parts = path.split("\\?", 2);
    assertEquals(exchange.required("path").textValue(), parts[0]);
    ObjectNode query = JSON.createObjectNode();
    for (String pair : parts[1].split("&")) {
      String[] keyValue = pair.split("=", 2);
      query
          .withArray(URLDecoder.decode(keyValue[0], "UTF-8"))
          .add(URLDecoder.decode(keyValue[1], "UTF-8"));
    }
    assertEquals(exchange.required("query"), query);
  }
}
