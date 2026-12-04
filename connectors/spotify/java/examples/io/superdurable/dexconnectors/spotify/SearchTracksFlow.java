// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.spotify.SearchTracksFlow.Request;
import io.superdurable.dexconnectors.spotify.SpotifySteps.SearchTracksResult;

/** Read Spotify searchTracks once using the named project connection. */
public final class SearchTracksFlow implements Flow<Request> {
    /** Input for this catalog or playlist read. */
    public static final class Request {
        /** Query is nonempty search text, with no secrets. */
        public String query;

        /** Market is an optional two-letter ISO country code. */
        public String market;

        /** Limit is 1 through 10 in current Spotify development mode; zero uses 10. */
        public long limit;

        /** Offset is the zero-based page start. */
        public long offset;
    }

    private final QueryStep<Request, SearchTracksInput, TrackSummaryPage, SearchTracksResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public SearchTracksFlow(Query<SearchTracksInput, TrackSummaryPage> operation) {
        read =
                new QueryStep<Request, SearchTracksInput, TrackSummaryPage, SearchTracksResult>(
                        SpotifySteps.newSearchTracksStep(
                                        "SearchTracks",
                                        Request.class,
                                        new StepAnnotations(
                                                "spotify", "Spotify", "Read Spotify searchTracks."),
                                        operation,
                                        new ConnectionRef("spotify", "spotify-playlist-reader"),
                                        input ->
                                                new SearchTracksInput(
                                                        input.query,
                                                        input.market,
                                                        input.limit,
                                                        input.offset))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSpotifySearchTracks";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:spotify group-label:"Spotify"
    // dex:explanation text:"Return the Spotify searchTracks result."
    public static final class ReturnResult implements Step<SearchTracksResult> {
        @Override
        public Class<SearchTracksResult> getInputType() {
            return SearchTracksResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchTracksResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
