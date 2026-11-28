// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dedao;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.dedao.GetNoteTaskStatusFlow.NoteTaskStatusRequest;
import io.superdurable.dexconnectors.dedao.NoteTaskStatusSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the status of an existing note-save task. */
public final class GetNoteTaskStatusFlow implements Flow<NoteTaskStatusRequest> {
    /** Form input for this Dedao Flow. */
    public static final class NoteTaskStatusRequest {
        /** Task ID returned by an asynchronous note-save request. */
        public String taskID;

        /** Create a request for Dex Web. */
        public NoteTaskStatusRequest() {}

        /** Select the task status to read. */
        public NoteTaskStatusRequest(String taskID) {
            this.taskID = taskID;
        }
    }

    private final QueryStep<
                    NoteTaskStatusRequest,
                    GetNoteTaskStatusInput,
                    GetNoteTaskStatusOutput,
                    GetNoteTaskStatusResult>
            query;
    private final ReturnGetNoteTaskStatusOutput complete = new ReturnGetNoteTaskStatusOutput();

    /** Bind the Dedao query when the Worker registers this Flow. */
    public GetNoteTaskStatusFlow(Query<GetNoteTaskStatusInput, GetNoteTaskStatusOutput> operation) {
        query =
                new QueryStep<
                        NoteTaskStatusRequest,
                        GetNoteTaskStatusInput,
                        GetNoteTaskStatusOutput,
                        GetNoteTaskStatusResult>(
                        NoteTaskStatusSteps.newGetNoteTaskStatusStep(
                                        "GetNoteTaskStatus",
                                        NoteTaskStatusRequest.class,
                                        new StepAnnotations(
                                                "tasks",
                                                "Dedao task status",
                                                "Read the status of an existing note-save task."),
                                        operation,
                                        new ConnectionRef("dedao", "dedao"),
                                        input -> new GetNoteTaskStatusInput(input.taskID))
                                .branch("found", ReturnGetNoteTaskStatusOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaDedaoGetNoteTaskStatus";
    }

    @Override
    public StepList<NoteTaskStatusRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:tasks group-label:"Dedao task status"
    // dex:explanation text:"Return the Dedao result."
    public static final class ReturnGetNoteTaskStatusOutput
            implements Step<GetNoteTaskStatusResult> {
        @Override
        public Class<GetNoteTaskStatusResult> getInputType() {
            return GetNoteTaskStatusResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetNoteTaskStatusResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
