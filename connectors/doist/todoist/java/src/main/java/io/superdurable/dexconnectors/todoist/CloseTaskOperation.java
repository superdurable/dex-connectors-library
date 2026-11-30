// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.core.*;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.Collections;

final class CloseTaskOperation extends TaskStatusOperation<CloseTaskInput, ClosedTask> {
  CloseTaskOperation(TodoistClient client) {
    super(client, "closeTask", input -> input.taskId, ClosedTask::new);
  }

  @Override
  ProviderHttpResponse send(Call call, String id, String token, long deadline) throws IOException {
    ObjectNode command =
        TodoistClient.JSON
            .createObjectNode()
            .put("type", "item_close")
            .put("uuid", call.getId().value());
    command.putObject("args").put("id", id);
    String form =
        "commands="
            + URLEncoder.encode(
                TodoistClient.JSON.createArrayNode().add(command).toString(), "UTF-8");
    return client.send(
        "POST",
        "/sync",
        token,
        deadline,
        "application/x-www-form-urlencoded",
        form.getBytes(StandardCharsets.UTF_8));
  }

  @Override
  MutationAttempt<ClosedTask> acknowledge(Call call, String id, String body) throws IOException {
    JsonNode wire = TodoistClient.JSON.readTree(body);
    JsonNode statuses = field(wire, "sync_status");
    String uuid = call.getId().value();
    JsonNode status = statuses == null ? null : statuses.get(uuid);
    if (status != null
        && status.isTextual()
        && "ok".equals(status.textValue())
        && literalAcknowledgment(body, uuid)) {
      return success(
          "closed",
          id,
          new Receipt(
              call.getId(),
              "todoist",
              Rfc3339NanoTimestamp.now(),
              call.getIdempotencyKey(),
              id,
              "",
              Collections.emptyMap()));
    }
    JsonNode httpCode = field(status, "http_code");
    long http = 0;
    if (httpCode != null && !httpCode.isNull()) {
      if (!httpCode.isIntegralNumber() || !httpCode.canConvertToLong())
        return retry(FailureKind.PROTOCOL, Duration.ZERO);
      http = httpCode.longValue();
    }
    String error = text(status, "error"), code = text(status, "error_code");
    if (http == 404
        || "ITEM_NOT_FOUND".equalsIgnoreCase(error)
        || "ITEM_NOT_FOUND".equalsIgnoreCase(code))
      return reject("notFound", FailureKind.NOT_FOUND);
    if ((http == 400 || http == 401 || http == 403) && (!error.isEmpty() || !code.isEmpty()))
      return reject("providerRejected", FailureKind.PROVIDER_REJECTION);
    return retry(FailureKind.PROTOCOL, Duration.ZERO);
  }

  // Sync confirms only the literal JSON string "ok", scoped to this command's UUID.
  private static boolean literalAcknowledgment(String body, String uuid) throws IOException {
    boolean matched = false;
    try (JsonParser parser = TodoistClient.JSON.getFactory().createParser(body)) {
      parser.nextToken();
      while (parser.nextToken() == JsonToken.FIELD_NAME) {
        String field = parser.currentName();
        JsonToken token = parser.nextToken();
        if (!"sync_status".equalsIgnoreCase(field) || token != JsonToken.START_OBJECT) {
          parser.skipChildren();
          continue;
        }
        matched = false;
        while (parser.nextToken() == JsonToken.FIELD_NAME) {
          String command = parser.currentName();
          token = parser.nextToken();
          if (uuid.equals(command))
            matched =
                token == JsonToken.VALUE_STRING
                    && body.startsWith(
                        "\"ok\"", Math.toIntExact(parser.currentTokenLocation().getCharOffset()));
          parser.skipChildren();
        }
      }
    }
    return matched;
  }
}
