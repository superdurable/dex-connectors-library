// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.figma.FigmaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List comments on a Figma file. */
public final class GetFileCommentsFlow implements Flow<GetFileCommentsInput> {
    private final QueryStep<
                    GetFileCommentsInput, GetFileCommentsInput, FileComments, GetFileCommentsResult>
            query;
    private final ReturnFileComments complete = new ReturnFileComments();

    /** Bind the Figma query when the Worker registers this Flow. */
    public GetFileCommentsFlow(Query<GetFileCommentsInput, FileComments> operation) {
        query =
                new QueryStep<
                        GetFileCommentsInput,
                        GetFileCommentsInput,
                        FileComments,
                        GetFileCommentsResult>(
                        FigmaSteps.newGetFileCommentsStep(
                                        "GetFileComments",
                                        GetFileCommentsInput.class,
                                        new StepAnnotations(
                                                "files",
                                                "Files",
                                                "List comments on a Figma file."),
                                        operation,
                                        new ConnectionRef("figma", "figma"),
                                        input -> input)
                                .branch("listed", ReturnFileComments.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFigmaGetFileComments";
    }

    @Override
    public StepList<GetFileCommentsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:files group-label:"Files"
    // dex:explanation text:"Return the getFileComments result."
    public static final class ReturnFileComments implements Step<GetFileCommentsResult> {
        @Override
        public Class<GetFileCommentsResult> getInputType() {
            return GetFileCommentsResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetFileCommentsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
