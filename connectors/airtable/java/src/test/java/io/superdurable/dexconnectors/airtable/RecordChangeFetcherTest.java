// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.airtable;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.trigger.*;
import java.io.*;
import java.util.*;
import java.util.concurrent.*;
import org.junit.jupiter.api.Test;

class RecordChangeFetcherTest {
  private static final String AT = "2026-05-01T00:00:00Z";
  private static final String FIELD = "fldModified000001";

  @Test
  void resumesExpiredOffsetAndResolvesRenamedField() throws Exception {
    try (AirtableEventProject provider = new AirtableEventProject()) {
      TriggerContext context = new TriggerContext();
      RecordChangeFetcher fetcher =
          new RecordChangeFetcher(
              AirtableClient.fromProject(provider.open(), "airtable"),
              new ConnectionRef("airtable", "airtable"),
              new RecordChangedTriggerConfiguration(
                  "appRefundBase0001", "", "tblPolicies000001", "", FIELD, ""));
      FutureTask<RecordChangeFetcher.Page> seed = fetch(fetcher, context, null);
      provider.schema("Modified");
      provider.page("desc", "", 200, page("recPolicyStandard", "Modified", AT, ""));
      RecordChangeFetcher.Page seeded = seed.get(10, TimeUnit.SECONDS);
      assertTrue(seeded.events.isEmpty());
      String at = "2026-05-01T00:00:01Z";
      FutureTask<RecordChangeFetcher.Page> change = fetch(fetcher, context, seeded.token);
      provider.page("asc", "", 200, page("recReviewCreated1", "Modified", at, "next"));
      RecordChangeFetcher.Page changed = change.get(10, TimeUnit.SECONDS);
      assertTrue(changed.hasMore);
      assertEquals(1, changed.events.size());
      change = fetch(fetcher, context, changed.token);
      provider.page(
          "asc", "next", 422, "{\"error\":{\"type\":\"LIST_RECORDS_ITERATOR_NOT_AVAILABLE\"}}");
      provider.page("asc", "", 200, page("recReviewCreated1", "Modified", at, "next2"));
      provider.page("asc", "next2", 200, page("recAnotherRecord1", "Modified", AT, ""));
      changed = change.get(10, TimeUnit.SECONDS);
      assertEquals(1, changed.events.size());
      assertFalse(changed.hasMore);
      assertEquals("recAnotherRecord1-20260501T000000000000000Z", changed.events.get(0).getId());
      change = fetch(fetcher, context, changed.token);
      provider.page("asc", "", 200, page("recReviewCreated1", "Renamed", at, ""));
      assertTrue(
          assertThrows(ExecutionException.class, change::get).getCause() instanceof IOException);
      change = fetch(fetcher, context, changed.token);
      provider.schema("Renamed");
      provider.page("asc", "", 200, page("recReviewCreated1", "Renamed", at, ""));
      assertTrue(change.get(10, TimeUnit.SECONDS).events.isEmpty());
    }
  }

  @Test
  void boundsDuplicatePageScanAndRejectsReflectedCredential() throws Exception {
    try (AirtableEventProject provider = new AirtableEventProject()) {
      TriggerContext context = new TriggerContext();
      RecordChangeFetcher fetcher =
          new RecordChangeFetcher(
              AirtableClient.fromProject(provider.open(), "airtable"),
              new ConnectionRef("airtable", "airtable"),
              new RecordChangedTriggerConfiguration(
                  "appRefundBase0001", "", "tblPolicies000001", "", FIELD, ""));
      FutureTask<RecordChangeFetcher.Page> seed = fetch(fetcher, context, null);
      provider.schema("Modified");
      provider.page("desc", "", 200, page("recPolicyStandard", "Modified", AT, "older"));
      String token = seed.get(10, TimeUnit.SECONDS).token;
      FutureTask<RecordChangeFetcher.Page> scan = fetch(fetcher, context, token);
      for (int index = 0; index < 20; index++)
        provider.page(
            "asc",
            index == 0 ? "" : "page" + index,
            200,
            page("recReviewCreated1", "Modified", AT, "page" + (index + 1)));
      RecordChangeFetcher.Page page = scan.get(10, TimeUnit.SECONDS);
      assertTrue(page.hasMore);
      assertTrue(page.events.isEmpty());
      assertEquals("page20", AirtableClient.JSON.readTree(page.token).at("/scan/offset").asText());
      scan = fetch(fetcher, context, page.token);
      provider.page("asc", "page20", 200, "{\"records\":[],\"offset\":\"private-fixture-token\"}");
      Throwable invalid = assertThrows(ExecutionException.class, scan::get).getCause();
      assertTrue(invalid instanceof IOException);
      assertFalse(invalid.getMessage().contains("private-fixture-token"));
    }
  }

  @Test
  void pickerExposesAllThreeRequiredSelections() {
    List<ConnectorUIUnit> units =
        RecordChangedFlow.recordChangedBinding().getConfigurationUI().getUnits();
    assertEquals(3, units.size());
    for (int i = 0; i < units.size(); i++) {
      assertTrue(units.get(i).getDescription().contains("It cannot be blank."));
      assertEquals(i + 2, units.get(i).getBindings().size());
    }
    assertTrue(units.get(0).getDescription().contains("https://airtable.com/"));
    assertTrue(units.get(2).getDescription().contains("Include time"));
  }

  private static FutureTask<RecordChangeFetcher.Page> fetch(
      RecordChangeFetcher fetcher, TriggerContext context, String token) {
    FutureTask<RecordChangeFetcher.Page> task =
        new FutureTask<>(() -> fetcher.fetch(context, token));
    new Thread(task, "airtable-fetch-test").start();
    return task;
  }

  private static String page(String id, String field, String timestamp, String offset) {
    return "{\"offset\":\""
        + offset
        + "\",\"records\":[{\"id\":\""
        + id
        + "\",\"createdTime\":\""
        + AT
        + "\",\"fields\":{\""
        + field
        + "\":\""
        + timestamp
        + "\"}}]}";
  }
}
