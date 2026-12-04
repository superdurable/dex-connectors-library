// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.airtable.RecordSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create one Airtable record with bounded retries. */
public final class CreateRecordFlow implements Flow<CreateRecordInput> {
  private final MutationStep<CreateRecordInput, CreateRecordInput, Record, CreateRecordResult>
      mutation;
  private final ReturnRecord complete = new ReturnRecord();

  /** Bind the Airtable mutation when the Worker registers this Flow. */
  public CreateRecordFlow(Mutation<CreateRecordInput, Record> operation) {
    mutation =
        new MutationStep<CreateRecordInput, CreateRecordInput, Record, CreateRecordResult>(
            RecordSteps.newCreateRecordStep(
                    "CreateRecord",
                    CreateRecordInput.class,
                    new StepAnnotations(
                        "records",
                        "Airtable record metadata",
                        "Create one Airtable record with bounded retries."),
                    operation,
                    new ConnectionRef("airtable", "airtable"),
                    input -> input)
                .branch("created", ReturnRecord.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaAirtableCreateRecord";
  }

  @Override
  public StepList<CreateRecordInput> getSteps() {
    return StepList.startStep(mutation).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:records group-label:"Airtable record metadata"
  // dex:explanation text:"Return the Airtable result."
  public static final class ReturnRecord implements Step<CreateRecordResult> {
    @Override
    public Class<CreateRecordResult> getInputType() {
      return CreateRecordResult.class;
    }

    @Override
    public StepDecision execute(Context context, CreateRecordResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
