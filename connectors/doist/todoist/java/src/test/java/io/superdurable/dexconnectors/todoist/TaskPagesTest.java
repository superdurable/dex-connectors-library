// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.node.*;
import org.junit.jupiter.api.Test;

class TaskPagesTest {
  @Test
  void requiresUniqueTasksFromTheSelectedProject() {
    ListTasksInput input = new ListTasksInput("inbox", "previous.page", 2);
    ObjectNode task =
        TodoistClient.JSON
            .createObjectNode()
            .put("id", "one")
            .put("project_id", "inbox")
            .put("checked", false)
            .put("content", "Title")
            .put("description", "");
    ObjectNode page = TodoistClient.JSON.createObjectNode().putNull("next_cursor");
    ArrayNode rows = page.putArray("results");
    rows.add(task);
    assertEquals(1, TaskPages.page(input, page).tasks.size());
    rows.add(task);
    assertThrows(IllegalArgumentException.class, () -> TaskPages.page(input, page));
    rows.remove(1);
    task.put("project_id", "other");
    assertThrows(IllegalArgumentException.class, () -> TaskPages.page(input, page));
  }

  @Test
  void requiresAnExplicitContinuationAndRejectsRepeatedCursors() {
    ListTasksInput input = new ListTasksInput("", "previous.page", 2);
    ObjectNode page = TodoistClient.JSON.createObjectNode();
    page.putArray("results");
    assertThrows(IllegalArgumentException.class, () -> TaskPages.page(input, page));
    page.put("next_cursor", input.cursor);
    assertThrows(IllegalArgumentException.class, () -> TaskPages.page(input, page));
    page.putNull("next_cursor");
    assertEquals("", TaskPages.page(input, page).nextCursor);
  }
}
