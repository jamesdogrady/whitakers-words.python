from __future__ import annotations
from enum import Enum
from typing import Final, Optional, Tuple, TextIO, Any
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (External Package Context) ---
from ..inflections_package import (
    PartOfSpeechType,
    StemType,
    NullStemType,
    StemKeyType,
    QualityRecord
)
from ..inflections_package import StemTypeIOService
from ..inflections_package import QualityRecordIOService

# --- Addons Data Models ---
# whats defined here is defined elsewhere.

# --- Public API Stubs ---

"""
class AddonsIOService:
    @staticmethod
    def get_prefix_entry(source: str) -> Tuple[PrefixEntry, int]: ...
    @staticmethod
    def get_suffix_entry(source: str) -> Tuple[SuffixEntry, int]: ...
    @staticmethod
    def get_target_entry(source: str) -> Tuple[TargetEntry, int]: ...

"""
