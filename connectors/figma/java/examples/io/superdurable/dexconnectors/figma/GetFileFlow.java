// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.figma.FigmaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a Figma file and its document tree. */
public final class GetFileFlow implements Flow<GetFileInput> {
    private final QueryStep<GetFileInput, GetFileInput, File, GetFileResult> query;
    private final ReturnFile complete = new ReturnFile();

    /** Bind the Figma query when the Worker registers this Flow. */
    public GetFileFlow(Query<GetFileInput, File> operation) {
        query =
                new QueryStep<GetFileInput, GetFileInput, File, GetFileResult>(
                        FigmaSteps.newGetFileStep(
                                        "GetFile",
                                        GetFileInput.class,
                                        new StepAnnotations(
                                                "files",
                                                "Files",
                                                "Read a Figma file and its document tree."),
                                        operation,
                                        new ConnectionRef("figma", "figma"),
                                        input -> input)
                                .branch("found", ReturnFile.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFigmaGetFile";
    }

    @Override
    public StepList<GetFileInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:files group-label:"Files"
    // dex:explanation text:"Return the getFile result."
    public static final class ReturnFile implements Step<GetFileResult> {
        @Override
        public Class<GetFileResult> getInputType() {
            return GetFileResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetFileResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
