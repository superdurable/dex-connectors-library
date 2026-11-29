// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.figma.FigmaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read selected document nodes in a Figma file. */
public final class GetFileNodesFlow implements Flow<GetFileNodesInput> {
    private final QueryStep<GetFileNodesInput, GetFileNodesInput, FileNodes, GetFileNodesResult>
            query;
    private final ReturnFileNodes complete = new ReturnFileNodes();

    /** Bind the Figma query when the Worker registers this Flow. */
    public GetFileNodesFlow(Query<GetFileNodesInput, FileNodes> operation) {
        query =
                new QueryStep<GetFileNodesInput, GetFileNodesInput, FileNodes, GetFileNodesResult>(
                        FigmaSteps.newGetFileNodesStep(
                                        "GetFileNodes",
                                        GetFileNodesInput.class,
                                        new StepAnnotations(
                                                "files",
                                                "Files",
                                                "Read selected document nodes in a Figma file."),
                                        operation,
                                        new ConnectionRef("figma", "figma"),
                                        input -> input)
                                .branch("found", ReturnFileNodes.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFigmaGetFileNodes";
    }

    @Override
    public StepList<GetFileNodesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:files group-label:"Files"
    // dex:explanation text:"Return the getFileNodes result."
    public static final class ReturnFileNodes implements Step<GetFileNodesResult> {
        @Override
        public Class<GetFileNodesResult> getInputType() {
            return GetFileNodesResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetFileNodesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
