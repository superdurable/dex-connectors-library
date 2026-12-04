// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaishou;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.kuaishou.KuaishouSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the authorized video metadata. */
public final class ListUserVideosFlow implements Flow<ListUserVideosInput> {
    private final QueryStep<
                    ListUserVideosInput, ListUserVideosInput, UserVideosPage, VideoPageResult>
            query;
    private final ReturnUserVideos complete = new ReturnUserVideos();

    /** Bind the Kuaishou query when the Worker registers this Flow. */
    public ListUserVideosFlow(Query<ListUserVideosInput, UserVideosPage> operation) {
        query =
                new QueryStep<
                        ListUserVideosInput, ListUserVideosInput, UserVideosPage, VideoPageResult>(
                        KuaishouSteps.newListUserVideosStep(
                                        "ListUserVideos",
                                        ListUserVideosInput.class,
                                        new StepAnnotations(
                                                "kuaishou",
                                                "Kuaishou",
                                                "Read the authorized video metadata."),
                                        operation,
                                        new ConnectionRef("kuaishou", "kuaishou"),
                                        input -> input)
                                .branch("listed", ReturnUserVideos.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaKuaishouListUserVideos";
    }

    @Override
    public StepList<ListUserVideosInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:kuaishou group-label:"Kuaishou"
    // dex:explanation text:"Return the authorized video metadata."
    public static final class ReturnUserVideos implements Step<VideoPageResult> {
        @Override
        public Class<VideoPageResult> getInputType() {
            return VideoPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, VideoPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
