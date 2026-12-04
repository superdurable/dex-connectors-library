// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.variflight;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class FlightStatusQuery implements Query<GetFlightStatusInput, GetFlightStatusOutput> {
  private final VariFlightClient client;
  private final QueryDefinition definition;

  FlightStatusQuery(VariFlightClient client) {
    this.client = client;
    definition = VariFlightClient.definition("getFlightStatus", QueryDefinition.class);
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<GetFlightStatusOutput> invoke(Call call, GetFlightStatusInput input)
      throws InterruptedException {
    if (input == null
        || input.flightNumber == null
        || !input.flightNumber.matches("[A-Z0-9]{3,8}")
        || !validDate(input.departureDate))
      return failed("defect", FailureKind.VALIDATION, "Invalid flight number or departure date");
    try {
      VariFlightCredentials keys = client.signingCredentials(call);
      try (ProviderHttpResponse response = client.lookup(input, keys)) {
        int status = response.getStatusCode();
        Duration delay =
            ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
        if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
        if (status != 200) return rejected();
        byte[] body;
        try {
          body = response.readBoundedBody(client.byteLimit());
        } catch (BodyTooLargeException oversized) {
          return failed(
              "invalidResponse",
              FailureKind.RESPONSE_TOO_LARGE,
              "Response exceeded configured limit");
        }
        try {
          JsonNode wire = VariFlightClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
          if (wire == null) return invalidResponse();
          if (wire.isObject()) {
            long code = integer(wire, "error_code");
            if (code == 10)
              return QueryAttempt.branch(
                  "noData",
                  new GetFlightStatusOutput(0, Collections.emptyList()),
                  Receipt.empty(),
                  null);
            if (code == 500) return retry(FailureKind.AVAILABILITY, Duration.ZERO);
            return rejected();
          }
          if (!wire.isArray()) return invalidResponse();
          List<FlightStatus> flights = new ArrayList<>(Math.min(wire.size(), 20));
          for (JsonNode record : wire) {
            String number = text(record, "FlightNo"), state = text(record, "FlightState");
            long code = integer(record, "FlightStateNum");
            String scheduled = text(record, "FlightDeptimePlanDate"),
                actual = text(record, "FlightDeptimeDate");
            if (number.isEmpty()
                || state.isEmpty()
                || state.indexOf(0) >= 0
                || state.indexOf('\r') >= 0
                || state.indexOf('\n') >= 0
                || bytes(scheduled) > 64
                || bytes(actual) > 64) return invalidResponse();
            if (flights.size() < 20)
              flights.add(new FlightStatus(number, state, code, scheduled, actual));
          }
          return QueryAttempt.branch(
              "found", new GetFlightStatusOutput(wire.size(), flights), Receipt.empty(), null);
        } catch (IOException | IllegalArgumentException malformed) {
          return invalidResponse();
        }
      }
    } catch (VariFlightClient.CredentialFailure invalid) {
      return failed("defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
    } catch (IOException unavailable) {
      return retry(FailureKind.AVAILABILITY, Duration.ZERO);
    }
  }

  private QueryAttempt<GetFlightStatusOutput> failed(
      String branch, FailureKind kind, String message) {
    return QueryAttempt.branch(
        branch,
        new GetFlightStatusOutput(0, Collections.emptyList()),
        Receipt.empty(),
        new Failure(kind, "variflight", "getFlightStatus", message));
  }

  private QueryAttempt<GetFlightStatusOutput> retry(FailureKind kind, Duration delay) {
    return QueryAttempt.retry(
        new Failure(kind, "variflight", "getFlightStatus", "VariFlight request failed"), delay);
  }

  private static boolean validDate(String input) {
    if (input == null || !input.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) return false;
    try {
      return LocalDate.parse(input).toString().equals(input);
    } catch (java.time.format.DateTimeParseException invalid) {
      return false;
    }
  }

  private static long integer(JsonNode wire, String key) {
    JsonNode field = field(wire, key);
    if (!field.isIntegralNumber() || !field.canConvertToLong())
      throw new IllegalArgumentException();
    return field.longValue();
  }

  private static int bytes(String value) {
    return value.getBytes(StandardCharsets.UTF_8).length;
  }

  private QueryAttempt<GetFlightStatusOutput> invalidResponse() {
    return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid VariFlight flight record");
  }

  private QueryAttempt<GetFlightStatusOutput> rejected() {
    return failed(
        "providerRejected",
        FailureKind.PROVIDER_REJECTION,
        "VariFlight rejected the flight lookup");
  }

  private static JsonNode field(JsonNode wire, String key) {
    JsonNode result = com.fasterxml.jackson.databind.node.MissingNode.getInstance();
    if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
    Iterator<Map.Entry<String, JsonNode>> fields = wire.fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> entry = fields.next();
      if (entry.getKey().equalsIgnoreCase(key)) result = entry.getValue();
    }
    return result;
  }

  private static String text(JsonNode wire, String key) {
    JsonNode value = field(wire, key);
    if (value.isMissingNode() || value.isNull()) return "";
    if (!value.isTextual()) throw new IllegalArgumentException();
    return value.textValue();
  }
}
