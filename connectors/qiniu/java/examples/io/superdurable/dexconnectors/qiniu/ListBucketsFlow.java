// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiniu;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.qiniu.QiniuSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the bucket list. */
public final class ListBucketsFlow implements Flow<ListBucketsFlow.BucketListRequest> {
    /** List buckets owned by the account bound to this connection. */
    @com.fasterxml.jackson.annotation.JsonIgnoreProperties(ignoreUnknown = true)
    public static final class BucketListRequest {}

    private final QueryStep<
                    BucketListRequest, ListBucketsInput, ListBucketsOutput, ListBucketsResult>
            query;
    private final ReturnBucketList complete = new ReturnBucketList();

    /** Bind the Qiniu query when the Worker registers this Flow. */
    public ListBucketsFlow(Query<ListBucketsInput, ListBucketsOutput> operation) {
        query =
                new QueryStep<
                        BucketListRequest, ListBucketsInput, ListBucketsOutput, ListBucketsResult>(
                        QiniuSteps.newListBucketsStep(
                                        "ListBuckets",
                                        BucketListRequest.class,
                                        new StepAnnotations(
                                                "qiniu", "Qiniu", "Read the bucket list."),
                                        operation,
                                        new ConnectionRef("qiniu", "qiniu"),
                                        input -> new ListBucketsInput())
                                .branch("listed", ReturnBucketList.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaQiniuListBuckets";
    }

    @Override
    public StepList<BucketListRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:qiniu group-label:"Qiniu"
    // dex:explanation text:"Return the bucket list."
    public static final class ReturnBucketList implements Step<ListBucketsResult> {
        @Override
        public Class<ListBucketsResult> getInputType() {
            return ListBucketsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListBucketsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
