// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import static org.junit.jupiter.api.Assertions.*;

import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import org.junit.jupiter.api.Test;

class TaskPayloadTest {
  @Test
  void distinguishesAnEmptyDescriptionFromAnOmittedTitle() {
    assertEquals(
        "{\"description\":\"\"}",
        new String(
            UpdateTaskContentOperation.encode(new UpdateTaskContentInput("task", null, "")),
            StandardCharsets.UTF_8));
  }

  @Test
  void countsEscapedBytesAtTheOneMiBWriteLimit() {
    char[] characters = new char[174760];
    Arrays.fill(characters, '<');
    String title = new String(characters);
    assertNotNull(CreateTaskOperation.encode(new CreateTaskInput(title, null, null)));
    assertNull(CreateTaskOperation.encode(new CreateTaskInput(title + "<", null, null)));
    assertNotNull(
        UpdateTaskContentOperation.encode(new UpdateTaskContentInput("one", title, null)));
    assertNull(
        UpdateTaskContentOperation.encode(new UpdateTaskContentInput("one", title + "<", null)));
  }
}
