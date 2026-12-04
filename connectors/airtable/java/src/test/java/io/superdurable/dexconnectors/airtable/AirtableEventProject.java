// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import java.io.IOException;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;

final class AirtableEventProject implements AutoCloseable {
  static final String CONNECTION = "airtable";
  static final String BINDING = "intake-record-changed";
  final InMemoryObjectStore objects = new InMemoryObjectStore();
  final Scope scope = new Scope("airtable-watcher", "preview");
  final SnapshotRef snapshot;
  private final HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
  final BlockingQueue<HttpExchange> requests = new LinkedBlockingQueue<>();

  AirtableEventProject() throws IOException {
    server.createContext("/", requests::add);
    server.start();
    try {
      ObjectNode credential =
          AirtableClient.JSON
              .createObjectNode()
              .put("personal_access_token", "private-fixture-token");
      new ConnectionStore(objects, scope)
          .replaceCredential(
              new ConnectionKey("airtable", CONNECTION),
              0,
              new CredentialMaterial(credential, null, "api_key"));
      Configuration.Builder configuration =
          Configuration.newBuilder(scope, 1)
              .addConnection(
                  new ConnectionConfiguration(
                      "airtable",
                      CONNECTION,
                      "github.com/superdurable/dex-connectors-library/connectors/airtable/go",
                      "airtable",
                      AirtableClient.JSON
                          .createObjectNode()
                          .put("endpoint", "http://127.0.0.1:" + server.getAddress().getPort())
                          .put("pollInterval", 1000000000L)));
      {
        ObjectNode binding =
            AirtableClient.JSON
                .createObjectNode()
                .put("connectorId", "airtable")
                .put("connectionName", CONNECTION)
                .put("triggerName", "recordChanged")
                .put("bindingName", BINDING);
        binding
            .putObject("configuration")
            .put("baseId", "appRefundBase0001")
            .put("tableId", "tblPolicies000001")
            .put("fieldId", "fldModified000001");
        configuration.addTriggerBinding(binding);
      }
      ConfigurationStore configs = new ConfigurationStore(objects, scope);
      snapshot =
          configs.freezeConfiguration(
              configs
                  .writeConfiguration(0, configuration.build())
                  .getConfiguration()
                  .getRevision());
    } catch (IOException | RuntimeException error) {
      close();
      throw error;
    }
  }

  LoadedProject open() throws IOException {
    return ProjectConfigurationLoader.loadProjectFromObjectStore(objects, scope, snapshot, null);
  }

  HttpExchange take(String method, String path) throws InterruptedException {
    HttpExchange exchange = requests.poll(20, TimeUnit.SECONDS);
    assertNotNull(exchange, "Waiting for Airtable request");
    assertEquals(method, exchange.getRequestMethod());
    assertEquals(path, exchange.getRequestURI().getPath());
    assertEquals(
        "Bearer private-fixture-token", exchange.getRequestHeaders().getFirst("Authorization"));
    return exchange;
  }

  static void respond(HttpExchange exchange, int status, String raw) throws IOException {
    try {
      byte[] bytes = raw.getBytes(StandardCharsets.UTF_8);
      exchange.sendResponseHeaders(status, bytes.length);
      exchange.getResponseBody().write(bytes);
    } finally {
      exchange.close();
    }
  }

  void schema(String fieldName) throws Exception {
    respond(
        take("GET", "/v0/meta/bases/appRefundBase0001/tables"),
        200,
        "{\"tables\":[{\"id\":\"tblPolicies000001\",\"fields\":[{\"id\":\"fldModified000001\",\"type\":\"lastModifiedTime\",\"name\":\""
            + fieldName
            + "\"}]}]}");
  }

  void page(String direction, String expectedOffset, int status, String response) throws Exception {
    HttpExchange exchange = take("POST", "/v0/appRefundBase0001/tblPolicies000001/listRecords");
    com.fasterxml.jackson.databind.JsonNode body =
        AirtableClient.JSON.readTree(exchange.getRequestBody());
    assertEquals(100, body.path("pageSize").asInt());
    assertEquals("fldModified000001", body.at("/sort/0/field").asText());
    assertEquals(direction, body.at("/sort/0/direction").asText());
    assertEquals(expectedOffset, body.path("offset").asText());
    assertTrue(
        body.path("filterByFormula")
            .asText()
            .startsWith("IS_AFTER({fldModified000001}, DATETIME_PARSE("));
    respond(exchange, status, response);
  }

  static PollCursorState committed(LoadedProject project, String binding, String after)
      throws Exception {
    PollCursorStore cursor =
        project.pollCursorStore(
            new PollCursorKey("airtable", CONNECTION, "recordChanged", binding));
    long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(12);
    do {
      PollCursorState state = cursor.readPollCursor().getState();
      if (state != null
          && after.equals(
              AirtableClient.JSON.readTree(state.getToken()).required("after").textValue()))
        return state;
      TimeUnit.MILLISECONDS.sleep(15);
    } while (System.nanoTime() < deadline);
    throw new AssertionError("Cursor did not advance");
  }

  @Override
  public void close() {
    server.stop(0);
  }
}
