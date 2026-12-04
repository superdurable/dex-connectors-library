// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.conformance.MutationScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
  private static final Set<String> OPERATIONS = new HashSet<>(Arrays.asList("listEvents", "getEvent", "createEvent", "updateEvent", "queryFreeBusy"));
  private static final String ENDPOINT = "https://www.googleapis.com/calendar/v3";
  static final String FIXTURE = "../../../../conformance/connectors/google/calendar/scenarios.json";

  ConnectorConformanceTest() {
    super(FIXTURE, ENDPOINT, "google-calendar", OPERATIONS, "calendar-token", "", "");
  }

  @Override
  protected boolean replayMutation(Call call, JsonNode scenario, CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport, java.util.function.IntSupplier attempted, java.util.function.IntSupplier sent)
      throws Exception {
    CalendarClient client = newClient(credentials, transport, 4 << 20);
    JsonNode input = scenario.required("input");
    switch (scenario.required("operation").asText()) {
      case "createEvent":
        MutationScenarios.replay(client.createEvent(), call, CalendarClient.JSON.treeToValue(input, CreateEventInput.class),
            scenario, attempted, sent);
        return true;
      case "updateEvent":
        MutationScenarios.replay(client.updateEvent(), call, CalendarClient.JSON.treeToValue(input, UpdateEventInput.class),
            scenario, attempted, sent);
        return true;
      default:
        return false;
    }
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call, JsonNode scenario, CredentialProvider<SecretString> token, ProviderHttpTransport transport, int limit)
      throws Exception {
    CalendarClient client = newClient(token, transport, limit);
    JsonNode input = scenario.required("input");
    switch (scenario.required("operation").asText()) {
      case "listEvents":
        return client.listEvents().invoke(call, CalendarClient.JSON.treeToValue(input, ListEventsInput.class));
      case "getEvent":
        return client.getEvent().invoke(call, CalendarClient.JSON.treeToValue(input, GetEventInput.class));
      case "queryFreeBusy":
        return client.queryFreeBusy().invoke(call, CalendarClient.JSON.treeToValue(input, QueryFreeBusyInput.class));
      default:
        throw new IllegalArgumentException("Unknown Google Calendar operation");
    }
  }
  private static CalendarClient newClient(CredentialProvider<SecretString> token, ProviderHttpTransport transport, int limit) {
    return new CalendarClient(ENDPOINT, limit, request -> CalendarCredentials.oauth(
        "", new SecretString(""), token.resolve(request), new SecretString("")), transport);
  }
}
