// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.airtable.RecordSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one filtered Airtable page. */
public final class ListRecordsFlow implements Flow<ListRecordsInput> {
  private final QueryStep<ListRecordsInput, ListRecordsInput, RecordPage, ListRecordsResult> query;
  private final ReturnPage complete = new ReturnPage();

  /** Bind the Airtable query when the Worker registers this Flow. */
  public ListRecordsFlow(Query<ListRecordsInput, RecordPage> operation) {
    query =
        new QueryStep<ListRecordsInput, ListRecordsInput, RecordPage, ListRecordsResult>(
            RecordSteps.newListRecordsStep(
                    "ListRecords",
                    ListRecordsInput.class,
                    new StepAnnotations(
                        "records", "Airtable record metadata", "Read one filtered Airtable page."),
                    operation,
                    new ConnectionRef("airtable", "airtable"),
                    input -> input)
                .branch("listed", ReturnPage.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaAirtableListRecords";
  }

  @Override
  public StepList<ListRecordsInput> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:records group-label:"Airtable record metadata"
  // dex:explanation text:"Return the Airtable result."
  public static final class ReturnPage implements Step<ListRecordsResult> {
    @Override
    public Class<ListRecordsResult> getInputType() {
      return ListRecordsResult.class;
    }

    @Override
    public StepDecision execute(Context context, ListRecordsResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
