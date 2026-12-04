// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lingxing;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import org.junit.jupiter.api.Test;

class StoreListingTest {
  private static final String ID = "REDACTED-APP-ID1";
  private static final Call CALL =
      Call.create(
          CallId.of("3754e615-5037-5d2e-b581-c97c5a6ef2f7"),
          new ConnectionRef("lingxing", "lingxing"),
          new OperationRef("lingxing", "listStores"),
          null,
          1);

  @Test
  void concurrentQueriesShareTokenUntilExpiryOrCredentialRotation() throws Exception {
    AtomicInteger tokenRequests = new AtomicInteger();
    MutableClock clock = new MutableClock();
    AtomicReference<String> secret = new AtomicReference<>("secret-one");
    LingxingClient client =
        client(
            secret,
            clock,
            request -> {
              if (request.getMethod().equals("POST")) {
                int issued = tokenRequests.incrementAndGet();
                assertTrue(
                    new String(request.getBody(), StandardCharsets.UTF_8).contains(secret.get()));
                return response(
                    "{\"code\":200,\"data\":{\"access_token\":\"token-"
                        + issued
                        + "\",\"expires_in\":60}}");
              }
              assertEquals(
                  "Bearer token-" + tokenRequests.get(), request.getHeaders().get("Authorization"));
              return response("{\"code\":0,\"data\":[]}");
            });
    ExecutorService pool = Executors.newFixedThreadPool(8);
    CountDownLatch start = new CountDownLatch(1);
    try {
      List<Future<String>> results = new ArrayList<>();
      for (int i = 0; i < 8; i++)
        results.add(
            pool.submit(
                () -> {
                  start.await();
                  return read(client).getBranch();
                }));
      start.countDown();
      for (Future<String> result : results)
        assertEquals("listed", result.get(10, TimeUnit.SECONDS));
    } finally {
      pool.shutdownNow();
    }
    assertEquals(1, tokenRequests.get());
    clock.now = Instant.EPOCH.plusSeconds(29);
    assertEquals("listed", read(client).getBranch());
    assertEquals(1, tokenRequests.get());
    clock.now = Instant.EPOCH.plusSeconds(30);
    assertEquals("listed", read(client).getBranch());
    assertEquals(2, tokenRequests.get());
    secret.set("secret-two");
    assertEquals("listed", read(client).getBranch());
    assertEquals(3, tokenRequests.get());
  }

  @Test
  void truncationStillValidatesTheOmittedStores() throws Exception {
    ObjectNode list = LingxingClient.JSON.createObjectNode().put("code", 0);
    ArrayNode rows = list.putArray("data");
    for (int i = 1; i <= 201; i++)
      rows.addObject().put("sid", i).put("name", "Store " + i).put("status", 0);
    LingxingClient client =
        client(
            new AtomicReference<>("secret-one"),
            new MutableClock(),
            r ->
                response(
                    r.getMethod().equals("GET")
                        ? list.toString()
                        : "{\"code\":200,\"data\":{\"access_token\":\"token-one\",\"expires_in\":300}}"));
    StoreList result = read(client).getValue();
    assertTrue(result.truncated);
    assertEquals(200, result.stores.size());
    assertEquals(200, result.stores.get(199).storeID);
    ((ObjectNode) rows.get(200)).put("status", 5);
    assertEquals("invalidResponse", read(client).getBranch());
  }

  private static QueryAttempt<StoreList> read(LingxingClient client) throws Exception {
    return client.listStores().invoke(CALL, new ListStoresInput());
  }

  private static LingxingClient client(
      AtomicReference<String> secret, Clock clock, ProviderHttpTransport http) {
    return new LingxingClient(
        "",
        c -> new LingxingCredentials(new SecretString(ID), new SecretString(secret.get())),
        http,
        1 << 20,
        clock);
  }

  private static ProviderHttpResponse response(String body) {
    return ProviderHttpResponse.buffered(200, null, body.getBytes(StandardCharsets.UTF_8));
  }

  private static final class MutableClock extends Clock {
    volatile Instant now = Instant.EPOCH;

    public ZoneId getZone() {
      return ZoneOffset.UTC;
    }

    public Clock withZone(ZoneId zone) {
      return Clock.fixed(now, zone);
    }

    public Instant instant() {
      return now;
    }
  }
}
