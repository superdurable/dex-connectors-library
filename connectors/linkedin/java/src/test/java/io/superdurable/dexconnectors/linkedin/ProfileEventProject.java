// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import java.io.IOException;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;

final class ProfileEventProject implements AutoCloseable {
  static final String CONNECTION = "linkedin-profile-watcher";
  static final String BINDING = "own-profile-changes";
  final InMemoryObjectStore objects = new InMemoryObjectStore();
  final Scope scope = new Scope("linkedin-watcher", "preview");
  final SnapshotRef snapshot;
  private final HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
  final BlockingQueue<HttpExchange> requests = new LinkedBlockingQueue<>();

  ProfileEventProject() throws IOException {
    server.createContext("/userinfo", requests::add);
    server.start();
    try {
      ObjectNode credential =
          LinkedInClient.JSON.createObjectNode().put("access_token", "private-fixture-token");
      new ConnectionStore(objects, scope)
          .replaceCredential(
              new ConnectionKey("linkedin", CONNECTION),
              0,
              new CredentialMaterial(credential, null, "oauth2"));
      Configuration.Builder configuration =
          Configuration.newBuilder(scope, 1)
              .addConnection(
                  new ConnectionConfiguration(
                      "linkedin",
                      CONNECTION,
                      "github.com/superdurable/dex-connectors-library/connectors/linkedin/go",
                      "linkedin",
                      LinkedInClient.JSON
                          .createObjectNode()
                          .put(
                              "userInfoUrl",
                              "http://127.0.0.1:" + server.getAddress().getPort() + "/userinfo")
                          .put("pollInterval", 60000000000L)));
      {
        ObjectNode binding =
            LinkedInClient.JSON
                .createObjectNode()
                .put("connectorId", "linkedin")
                .put("connectionName", CONNECTION)
                .put("triggerName", "profileChanged")
                .put("bindingName", BINDING);
        binding.putObject("configuration");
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

  HttpExchange take() throws InterruptedException {
    HttpExchange exchange = requests.poll(20, TimeUnit.SECONDS);
    assertNotNull(exchange, "Waiting for GET /events");
    assertEquals("GET", exchange.getRequestMethod());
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

  void reply(byte[] body) throws Exception {
    respond(take(), 200, new String(body, StandardCharsets.UTF_8));
  }

  static PollCursorState committed(LoadedProject project, long count) throws Exception {
    PollCursorStore cursor =
        project.pollCursorStore(
            new PollCursorKey("linkedin", CONNECTION, "profileChanged", BINDING));
    long start = System.nanoTime();
    while (System.nanoTime() - start < TimeUnit.SECONDS.toNanos(20)) {
      PollCursorState state = cursor.readPollCursor().getState();
      if (state != null && state.getCommitCount() == count) return state;
      TimeUnit.MILLISECONDS.sleep(10);
    }
    throw new AssertionError("Timed out waiting for LinkedIn poll commit");
  }

  @Override
  public void close() {
    server.stop(0);
  }
}
