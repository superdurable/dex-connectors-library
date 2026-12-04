// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.spotify.ListUserPlaylistsFlow.Request;
import io.superdurable.dexconnectors.spotify.SpotifySteps.ListUserPlaylistsResult;

/** Read Spotify listUserPlaylists once using the named project connection. */
public final class ListUserPlaylistsFlow implements Flow<Request> {
    /** Input for this catalog or playlist read. */
    public static final class Request {
        /** Limit is 1 through 50; zero uses 20 playlists per page. */
        public long limit;

        /** Offset is the zero-based starting playlist position. */
        public long offset;
    }

    private final QueryStep<
                    Request, ListUserPlaylistsInput, PlaylistSummaryPage, ListUserPlaylistsResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListUserPlaylistsFlow(Query<ListUserPlaylistsInput, PlaylistSummaryPage> operation) {
        read =
                new QueryStep<
                        Request,
                        ListUserPlaylistsInput,
                        PlaylistSummaryPage,
                        ListUserPlaylistsResult>(
                        SpotifySteps.newListUserPlaylistsStep(
                                        "ListUserPlaylists",
                                        Request.class,
                                        new StepAnnotations(
                                                "spotify",
                                                "Spotify",
                                                "Read Spotify listUserPlaylists."),
                                        operation,
                                        new ConnectionRef("spotify", "spotify-playlist-reader"),
                                        input ->
                                                new ListUserPlaylistsInput(
                                                        input.limit, input.offset))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSpotifyListUserPlaylists";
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
    // dex:explanation text:"Return the Spotify listUserPlaylists result."
    public static final class ReturnResult implements Step<ListUserPlaylistsResult> {
        @Override
        public Class<ListUserPlaylistsResult> getInputType() {
            return ListUserPlaylistsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListUserPlaylistsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
