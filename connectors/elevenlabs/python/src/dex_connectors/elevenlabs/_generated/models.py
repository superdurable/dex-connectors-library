# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListVoicesInput selects one page of account voices.
@dataclass(frozen=True, slots=True)
class ListVoicesInput:
    # PageSize is the requested page size; zero uses the provider default.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # NextPageToken is a token returned by the preceding page; blank starts at page one.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})


setattr(ListVoicesInput, '__module__', 'dex_connectors.elevenlabs.models')


# Voice identifies an ElevenLabs voice.
@dataclass(frozen=True, slots=True)
class Voice:
    # VoiceID is the stable provider voice identifier.
    voice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'voiceId'})
    # Name is the display name.
    name: str = ''


setattr(Voice, '__module__', 'dex_connectors.elevenlabs.models')


# ListVoicesOutput holds one voice page.
@dataclass(frozen=True, slots=True)
class ListVoicesOutput:
    # Voices is the page of available voices.
    voices: tuple[Voice, ...] = ()
    # HasMore reports whether another page is available.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})
    # NextPageToken selects the next page when HasMore is true.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'voices', _replace_nil_slices(self.voices, 1))


ListVoicesOutput.__annotations__['voices'] = tuple[Voice, ...] | None
ListVoicesOutput.__dataclass_fields__['voices'].type = tuple[Voice, ...] | None
setattr(ListVoicesOutput, '__module__', 'dex_connectors.elevenlabs.models')


# CreateSpeechInput selects a voice and the text to synthesize.
@dataclass(frozen=True, slots=True)
class CreateSpeechInput:
    # VoiceID is returned by listVoices or shown in the ElevenLabs voice library.
    voice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'voiceId'})
    # Text is the text to speak.
    text: str = ''
    # ModelID selects a text-to-speech model; blank uses eleven_multilingual_v2.
    model_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'modelId', 'dex_json_omit_default': True})


setattr(CreateSpeechInput, '__module__', 'dex_connectors.elevenlabs.models')


# CreateSpeechOutput holds bounded MP3 audio as base64.
@dataclass(frozen=True, slots=True)
class CreateSpeechOutput:
    # AudioBase64 is the MP3 payload encoded for Dex persistence.
    audio_base64: str = _dataclass_field(default='', metadata={'dex_json_name': 'audioBase64'})
    # ContentType identifies the MP3 format.
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType'})


setattr(CreateSpeechOutput, '__module__', 'dex_connectors.elevenlabs.models')


# ListModelsInput selects the account's available model catalog.
@dataclass(frozen=True, slots=True)
class ListModelsInput:
    pass


setattr(ListModelsInput, '__module__', 'dex_connectors.elevenlabs.models')


# ModelMetadata describes a model's speech support and input limit.
@dataclass(frozen=True, slots=True)
class ModelMetadata:
    # ModelID is the stable provider model identifier.
    model_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'modelId'})
    # Name is the optional provider display name.
    name: str = ''
    # CanDoTextToSpeech reports whether speech synthesis is supported.
    can_do_text_to_speech: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'canDoTextToSpeech'})
    # MaximumTextLengthPerRequest is the character limit for one request, or zero when unspecified.
    maximum_text_length_per_request: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maximumTextLengthPerRequest'})


setattr(ModelMetadata, '__module__', 'dex_connectors.elevenlabs.models')


# ModelsList contains models available to the connection.
@dataclass(frozen=True, slots=True)
class ModelsList:
    # Models contains provider model metadata.
    models: tuple[ModelMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'models', _replace_nil_slices(self.models, 1))


ModelsList.__annotations__['models'] = tuple[ModelMetadata, ...] | None
ModelsList.__dataclass_fields__['models'].type = tuple[ModelMetadata, ...] | None
setattr(ModelsList, '__module__', 'dex_connectors.elevenlabs.models')


# ListHistoryItemsInput selects a bounded page of generated items.
@dataclass(frozen=True, slots=True)
class ListHistoryItemsInput:
    # PageSize is from 1 to 1000; zero uses ElevenLabs' default.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # StartAfterHistoryItemID resumes after an ID from the preceding page.
    start_after_history_item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'startAfterHistoryItemId', 'dex_json_omit_default': True})
    # VoiceID optionally filters history to one voice.
    voice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'voiceId', 'dex_json_omit_default': True})
    # ModelID optionally filters to one model and requires Source.
    model_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'modelId', 'dex_json_omit_default': True})
    # Source is TTS, STS, or Flows; blank includes all sources.
    source: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListHistoryItemsInput, '__module__', 'dex_connectors.elevenlabs.models')


# HistoryItemMetadata excludes generated text, audio, and request contents.
@dataclass(frozen=True, slots=True)
class HistoryItemMetadata:
    # HistoryItemID is the stable generated item ID.
    history_item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'historyItemId'})
    # DateUnix is the creation time in Unix seconds.
    date_unix: int = _dataclass_field(default=0, metadata={'dex_json_name': 'dateUnix'})
    # VoiceID identifies the voice when one was used.
    voice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'voiceId', 'dex_json_omit_default': True})
    # ModelID identifies the model when one was used.
    model_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'modelId', 'dex_json_omit_default': True})
    # ContentType is the generated media MIME type.
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType'})
    # Source identifies the generation family.
    source: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(HistoryItemMetadata, '__module__', 'dex_connectors.elevenlabs.models')


# HistoryItemsPage contains one page of generated item metadata.
@dataclass(frozen=True, slots=True)
class HistoryItemsPage:
    # Items contains operational metadata without generated content.
    items: tuple[HistoryItemMetadata, ...] = ()
    # HasMore reports whether another page is available.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})
    # LastHistoryItemID selects the next page when HasMore is true.
    last_history_item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastHistoryItemId', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


HistoryItemsPage.__annotations__['items'] = tuple[HistoryItemMetadata, ...] | None
HistoryItemsPage.__dataclass_fields__['items'].type = tuple[HistoryItemMetadata, ...] | None
setattr(HistoryItemsPage, '__module__', 'dex_connectors.elevenlabs.models')


# HistoryItemIdentityInput selects one generated item by provider ID.
@dataclass(frozen=True, slots=True)
class HistoryItemIdentityInput:
    # HistoryItemID is returned by ListHistoryItems.
    history_item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'historyItemId'})


setattr(HistoryItemIdentityInput, '__module__', 'dex_connectors.elevenlabs.models')


# DeletedHistoryItem confirms one generated item is absent.
@dataclass(frozen=True, slots=True)
class DeletedHistoryItem:
    # HistoryItemID is the selected provider ID.
    history_item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'historyItemId'})
    # Deleted is true after deletion or confirmed absence.
    deleted: bool = False


setattr(DeletedHistoryItem, '__module__', 'dex_connectors.elevenlabs.models')


# GetVoiceInput identifies one provider voice.
@dataclass(frozen=True, slots=True)
class GetVoiceInput:
    # VoiceID is returned by listVoices or shown in the ElevenLabs voice library.
    voice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'voiceId'})


setattr(GetVoiceInput, '__module__', 'dex_connectors.elevenlabs.models')


# EditVoiceMetadataInput replaces a voice name and optionally its description.
@dataclass(frozen=True, slots=True)
class EditVoiceMetadataInput:
    # VoiceID is the owned voice returned by ListVoices.
    voice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'voiceId'})
    # Name is the replacement display name.
    name: str = ''
    # Description replaces the description when nonempty; blank leaves it unchanged.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(EditVoiceMetadataInput, '__module__', 'dex_connectors.elevenlabs.models')


# EditedVoiceMetadata confirms the accepted voice name.
@dataclass(frozen=True, slots=True)
class EditedVoiceMetadata:
    # VoiceID is the edited provider voice ID.
    voice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'voiceId'})
    # Name is the requested replacement display name.
    name: str = ''


setattr(EditedVoiceMetadata, '__module__', 'dex_connectors.elevenlabs.models')


# DeletedVoice confirms a voice is absent.
@dataclass(frozen=True, slots=True)
class DeletedVoice:
    # VoiceID is the selected provider voice ID.
    voice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'voiceId'})
    # Deleted is true after deletion or confirmed absence.
    deleted: bool = False


setattr(DeletedVoice, '__module__', 'dex_connectors.elevenlabs.models')


# UpdateVoiceSettingsInput absolutely replaces five generation settings.
@dataclass(frozen=True, slots=True)
class UpdateVoiceSettingsInput:
    # VoiceID identifies the voice owned by the connection.
    voice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'voiceId'})
    # Stability is a value from zero to one.
    stability: float = 0.0
    # SimilarityBoost is a value from zero to one.
    similarity_boost: float = _dataclass_field(default=0.0, metadata={'dex_json_name': 'similarityBoost'})
    # Style is a value from zero to one.
    style: float = 0.0
    # Speed is a positive playback speed multiplier.
    speed: float = 0.0
    # UseSpeakerBoost enables extra speaker similarity processing.
    use_speaker_boost: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'useSpeakerBoost'})


setattr(UpdateVoiceSettingsInput, '__module__', 'dex_connectors.elevenlabs.models')


# UpdatedVoiceSettings confirms the target voice ID.
@dataclass(frozen=True, slots=True)
class UpdatedVoiceSettings:
    # VoiceID identifies the voice whose settings were replaced.
    voice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'voiceId'})


setattr(UpdatedVoiceSettings, '__module__', 'dex_connectors.elevenlabs.models')
