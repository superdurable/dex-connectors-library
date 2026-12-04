// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCreatePlaylistStep,
  newDeletePlaylistItemStep,
  newDeletePlaylistStep,
  newDeleteVideoStep,
  newGetPlaylistItemStep,
  newGetPlaylistStep,
  newListChannelsStep,
  newListPlaylistsStep,
  newListVideoCategoriesStep,
  newListVideosStep,
  newRateVideoStep,
  newUpdateChannelStep,
  newUpdatePlaylistStep,
  newUpdateVideoStep,
  type ChannelsPage,
  type Connection,
  type CreatePlaylistInput,
  type DeletedPlaylist,
  type DeletedPlaylistItem,
  type DeletedVideo,
  type GetPlaylistInput,
  type GetVideoInput,
  type ListChannelsInput,
  type ListPlaylistsInput,
  type ListVideoCategoriesInput,
  type ListVideosInput,
  type Playlist,
  type PlaylistItem,
  type PlaylistItemIDInput,
  type PlaylistsPage,
  type RateVideoInput,
  type RatedVideo,
  type UpdateChannelInput,
  type UpdatePlaylistInput,
  type UpdateVideoInput,
  type UpdatedChannelDescription,
  type UpdatedVideo,
  type VideoCategoriesPage,
  type VideosPage,
} from '@superdurable/connector-google-youtube';

/** Static Dex Web connection for the YouTube management Flows. */
export const ConnectionName = 'youtube-management';


/** List channels owned by the connected account. */
export class ListChannelsFlow implements Flow<ListChannelsInput> {
  private readonly completed = new ListChannelsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeListChannelsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListChannelsInput> {
    const operation = newListChannelsStep<ListChannelsInput>({
      stepType: 'YouTubeListChannels',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "List channels owned by the connected account." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the listed result."
class ListChannelsCompleted implements Step<QueryResult<ChannelsPage>> {
  getStepType(): string { return 'YouTubeListChannelsCompleted'; }
  execute(_context: Context, result: QueryResult<ChannelsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a channel description and preserve the other branding settings. */
export class UpdateChannelFlow implements Flow<UpdateChannelInput> {
  private readonly completed = new UpdateChannelCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeUpdateChannelTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateChannelInput> {
    const operation = newUpdateChannelStep<UpdateChannelInput>({
      stepType: 'YouTubeUpdateChannel',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "Replace a channel description and preserve the other branding settings." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the updated result."
class UpdateChannelCompleted implements Step<MutationResult<UpdatedChannelDescription>> {
  getStepType(): string { return 'YouTubeUpdateChannelCompleted'; }
  execute(_context: Context, result: MutationResult<UpdatedChannelDescription>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a page of popular videos for one region. */
export class ListVideosFlow implements Flow<ListVideosInput> {
  private readonly completed = new ListVideosCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeListVideosTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListVideosInput> {
    const operation = newListVideosStep<ListVideosInput>({
      stepType: 'YouTubeListVideos',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "Read a page of popular videos for one region." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the listed result."
class ListVideosCompleted implements Step<QueryResult<VideosPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<VideosPage>>();
  getStepType(): string { return 'YouTubeListVideosCompleted'; }
  execute(_context: Context, result: QueryResult<VideosPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List video categories available in one region. */
export class ListVideoCategoriesFlow implements Flow<ListVideoCategoriesInput> {
  private readonly completed = new ListVideoCategoriesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeListVideoCategoriesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListVideoCategoriesInput> {
    const operation = newListVideoCategoriesStep<ListVideoCategoriesInput>({
      stepType: 'YouTubeListVideoCategories',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "List video categories available in one region." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the listed result."
class ListVideoCategoriesCompleted implements Step<QueryResult<VideoCategoriesPage>> {
  getStepType(): string { return 'YouTubeListVideoCategoriesCompleted'; }
  execute(_context: Context, result: QueryResult<VideoCategoriesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set or clear the connected account rating for one video. */
export class RateVideoFlow implements Flow<RateVideoInput> {
  private readonly completed = new RateVideoCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeRateVideoTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<RateVideoInput> {
    const operation = newRateVideoStep<RateVideoInput>({
      stepType: 'YouTubeRateVideo',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "Set or clear the connected account rating for one video." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      rated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the rated result."
class RateVideoCompleted implements Step<MutationResult<RatedVideo>> {
  getStepType(): string { return 'YouTubeRateVideoCompleted'; }
  execute(_context: Context, result: MutationResult<RatedVideo>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one video owned by the connected channel. */
export class DeleteVideoFlow implements Flow<GetVideoInput> {
  private readonly completed = new DeleteVideoCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeDeleteVideoTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetVideoInput> {
    const operation = newDeleteVideoStep<GetVideoInput>({
      stepType: 'YouTubeDeleteVideo',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "Delete one video owned by the connected channel." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the deleted result."
class DeleteVideoCompleted implements Step<MutationResult<DeletedVideo>> {
  getStepType(): string { return 'YouTubeDeleteVideoCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedVideo>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editable snippet fields and privacy setting of one video. */
export class UpdateVideoFlow implements Flow<UpdateVideoInput> {
  private readonly completed = new UpdateVideoCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeUpdateVideoTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateVideoInput> {
    const operation = newUpdateVideoStep<UpdateVideoInput>({
      stepType: 'YouTubeUpdateVideo',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "Replace the editable snippet fields and privacy setting of one video." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the updated result."
class UpdateVideoCompleted implements Step<MutationResult<UpdatedVideo>> {
  getStepType(): string { return 'YouTubeUpdateVideoCompleted'; }
  execute(_context: Context, result: MutationResult<UpdatedVideo>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an owned playlist and reconcile ambiguous responses before resending. */
export class CreatePlaylistFlow implements Flow<CreatePlaylistInput> {
  private readonly completed = new CreatePlaylistCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeCreatePlaylistTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreatePlaylistInput> {
    const operation = newCreatePlaylistStep<CreatePlaylistInput>({
      stepType: 'YouTubeCreatePlaylist',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "Create an owned playlist and reconcile ambiguous responses before resending." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the created result."
class CreatePlaylistCompleted implements Step<MutationResult<Playlist>> {
  getStepType(): string { return 'YouTubeCreatePlaylistCompleted'; }
  execute(_context: Context, result: MutationResult<Playlist>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one playlist item by ID. */
export class GetPlaylistItemFlow implements Flow<PlaylistItemIDInput> {
  private readonly completed = new GetPlaylistItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeGetPlaylistItemTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PlaylistItemIDInput> {
    const operation = newGetPlaylistItemStep<PlaylistItemIDInput>({
      stepType: 'YouTubeGetPlaylistItem',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "Read one playlist item by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the found result."
class GetPlaylistItemCompleted implements Step<QueryResult<PlaylistItem>> {
  getStepType(): string { return 'YouTubeGetPlaylistItemCompleted'; }
  execute(_context: Context, result: QueryResult<PlaylistItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one playlist item by ID. */
export class DeletePlaylistItemFlow implements Flow<PlaylistItemIDInput> {
  private readonly completed = new DeletePlaylistItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeDeletePlaylistItemTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PlaylistItemIDInput> {
    const operation = newDeletePlaylistItemStep<PlaylistItemIDInput>({
      stepType: 'YouTubeDeletePlaylistItem',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "Delete one playlist item by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the deleted result."
class DeletePlaylistItemCompleted implements Step<MutationResult<DeletedPlaylistItem>> {
  getStepType(): string { return 'YouTubeDeletePlaylistItemCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedPlaylistItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one playlist by ID. */
export class GetPlaylistFlow implements Flow<GetPlaylistInput> {
  private readonly completed = new GetPlaylistCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeGetPlaylistTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetPlaylistInput> {
    const operation = newGetPlaylistStep<GetPlaylistInput>({
      stepType: 'YouTubeGetPlaylist',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "Read one playlist by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the found result."
class GetPlaylistCompleted implements Step<QueryResult<Playlist>> {
  getStepType(): string { return 'YouTubeGetPlaylistCompleted'; }
  execute(_context: Context, result: QueryResult<Playlist>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List playlists for the connected account or a selected channel. */
export class ListPlaylistsFlow implements Flow<ListPlaylistsInput> {
  private readonly completed = new ListPlaylistsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeListPlaylistsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListPlaylistsInput> {
    const operation = newListPlaylistsStep<ListPlaylistsInput>({
      stepType: 'YouTubeListPlaylists',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "List playlists for the connected account or a selected channel." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the listed result."
class ListPlaylistsCompleted implements Step<QueryResult<PlaylistsPage>> {
  getStepType(): string { return 'YouTubeListPlaylistsCompleted'; }
  execute(_context: Context, result: QueryResult<PlaylistsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace an owned playlist title, description, and privacy setting. */
export class UpdatePlaylistFlow implements Flow<UpdatePlaylistInput> {
  private readonly completed = new UpdatePlaylistCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeUpdatePlaylistTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdatePlaylistInput> {
    const operation = newUpdatePlaylistStep<UpdatePlaylistInput>({
      stepType: 'YouTubeUpdatePlaylist',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "Replace an owned playlist title, description, and privacy setting." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the updated result."
class UpdatePlaylistCompleted implements Step<MutationResult<Playlist>> {
  getStepType(): string { return 'YouTubeUpdatePlaylistCompleted'; }
  execute(_context: Context, result: MutationResult<Playlist>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one playlist owned by the connected account. */
export class DeletePlaylistFlow implements Flow<GetPlaylistInput> {
  private readonly completed = new DeletePlaylistCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'YouTubeDeletePlaylistTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetPlaylistInput> {
    const operation = newDeletePlaylistStep<GetPlaylistInput>({
      stepType: 'YouTubeDeletePlaylist',
      annotations: { groupId: 'youtube-management', groupLabel: 'YouTube',
        explanation: "Delete one playlist owned by the connected account." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:youtube-management group-label:"YouTube"
// dex:explanation text:"Return the deleted result."
class DeletePlaylistCompleted implements Step<MutationResult<DeletedPlaylist>> {
  getStepType(): string { return 'YouTubeDeletePlaylistCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedPlaylist>): StepDecision {
    return gracefulComplete(result.value);
  }
}
