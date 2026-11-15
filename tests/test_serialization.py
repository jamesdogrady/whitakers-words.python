#ORIGINAL ADA CODE
# -- WORDS, a Latin dictionary, by Colonel William Whitaker (USAF, Retired)
# --
# -- Copyright William A. Whitaker (1936-2010)
# --
# -- This is a free program, which means it is proper to copy it and pass
# -- it on to your friends. Consider it a developmental item for which
# -- there is no charge. However, just for form, it is Copyrighted
# -- (c). Permission is hereby freely given for any and all use of program
# -- and data. You can sell it as your own, but at least tell me.
# --
# -- This version is distributed without obligation, but the developer
# -- would appreciate comments and suggestions.
# --
# -- All parts of the WORDS system, source code and data files, are made freely
# -- available to anyone who wishes to use them, for whatever purpose.
# PYTHON PORT:
# Copyright (c) 2026 Jim O'Grady
# This Python codebase is a derivative work ported from the original Ada source.
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# 
# The above copyright notices and this permission notice shall be included in
# all copies or substantial portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

import pytest
import logging
logger = logging.getLogger(__name__)
from pydantic import BaseModel
from whitakers_package.inflections_package import (
    AgeType,
	DecnRecord,
	CaseType,
    FrequencyType,
	GenderType,
	NumberType,
    EndingRecord,
    InflectionRecord,
    StemType,
    StemTypeIOService,
	QualityRecord,
	PartOfSpeechType,
    TenseType,
    MoodType,
    VoiceType,
    VerbKindType,
    VerbRecord,
    NounKindType,
    NumeralSortType,
    PronounKindType,
    ComparisonType,
    NumeralSortType,
)
from whitakers_package.dictionary_package import (
        VerbEntry,
        NounEntryIOService,
        VerbEntryIOService,
        AdjectiveEntry,
        AdjectiveEntryIOService,
        AdverbEntry,
        AdverbEntryIOService,
        NumeralEntry,
        NumeralEntryIOService,
        PronounEntry,
        PronounEntryIOService,
        PrepositionEntry,
        PrepositionEntryIOService,
        ConjunctionEntry,
        ConjunctionEntryIOService,
        InterjectionEntry,
        InterjectionEntryIOService,
        PropackEntry,
        PropackEntryIOService
        
)
from whitakers_package.dictionary_package.latin_utils_dictionary_package_translation_record_io import TranslationRecord
from whitakers_package.dictionary_package.latin_utils_dictionary_package_noun_entry_io import NounEntry
from whitakers_package.inflections_package.latin_utils_inflections_package_pronoun_record_io import PronounRecord, PronounRecordIOService
from whitakers_package.inflections_package.latin_utils_inflections_package_propack_record_io import PropackRecord, PropackRecordIOService
from whitakers_package.inflections_package.latin_utils_inflections_package_adjective_record_io import AdjectiveRecord, AdjectiveRecordIOService
from whitakers_package.inflections_package.latin_utils_inflections_package_adverb_record_io import AdverbRecord, AdverbRecordIOService
from whitakers_package.inflections_package.latin_utils_inflections_package_numeral_record_io import NumeralRecord, NumeralRecordIOService
from whitakers_package.inflections_package.latin_utils_inflections_package_vpar_record_io import VparRecord, VparRecordIOService
from whitakers_package.inflections_package.latin_utils_inflections_package_supine_record_io import SupineRecord, SupineRecordIOService
from whitakers_package.inflections_package.latin_utils_inflections_package_preposition_record_io import PrepositionRecord, PrepositionRecordIOService
from whitakers_package.inflections_package.latin_utils_inflections_package_conjunction_record_io import ConjunctionRecord, ConjunctionRecordIOService
from whitakers_package.inflections_package.latin_utils_inflections_package_interjection_record_io import InterjectionRecord, InterjectionRecordIOService
from whitakers_package.inflections_package.latin_utils_inflections_package_tackon_record_io import TackonRecord, TackonRecordIOService
from whitakers_package.inflections_package.latin_utils_inflections_package_prefix_record_io import PrefixRecord, PrefixRecordIOService
from whitakers_package.inflections_package.latin_utils_inflections_package_suffix_record_io import SuffixRecord, SuffixRecordIOService
from whitakers_package.words_engine.words_engine_english_support_package import EwdsRecord, EwdsRecordIOService

MIXED_SERIALIZATION_CASES = [
    # Approach A: Pass a fixture name (string)
    pytest.param(VerbEntryIOService, "sample_verb_entry", id="standard_VerbEntry"),
    
    # Approach B: Pass a direct object instance
    pytest.param(
        NounEntryIOService, 
        NounEntry(declension=DecnRecord(which=1, var=1),gender=GenderType.M,kind=NounKindType.M), 
        id="standard NounEntry"
    ),
    pytest.param(
        AdjectiveEntryIOService, 
        AdjectiveEntry(declension=DecnRecord(which=1, var=1),case=CaseType.Nom,number = NumberType.S,Gender=GenderType.M,comparison=ComparisonType.Pos), 
        id="standard AdjectiveEnty"
    ),
    pytest.param(
        AdverbEntryIOService, 
        AdverbEntry(comparison = ComparisonType.Pos),
        id="standard AdverbEntry"
    ),
    pytest.param(
        NumeralEntryIOService, 
        NumeralEntry(declension=DecnRecord(which=1, var=1),sort=NumeralSortType.Card), 
        id="standard NumeralEntry"
    ),
    pytest.param(
        PrepositionEntryIOService, 
        PrepositionEntry(of_case = CaseType.Nom),
        id="standard PrepositionEntry"
    ),
    pytest.param(
        PronounEntryIOService, 
        PronounEntry(declension=DecnRecord(which=1, var=1),kind=PronounKindType.Pers), 
        id="standard PronounEntry"
    ),
    pytest.param(
        PronounRecordIOService, 
        PronounRecord(declension=DecnRecord(which=1, var=1),case=CaseType.Nom,number=NumberType.S,gender=GenderType.M), 
        id="standard PronounRecord"
    ),
    pytest.param(
        ConjunctionEntryIOService, 
        ConjunctionEntry(),
        id="standard ConjunctionEntry"
    ),
    pytest.param(
        InterjectionEntryIOService, 
        InterjectionEntry(),
        id="standard InterjectionEntry"
    ),
    pytest.param(
        PropackEntryIOService, 
        PropackEntry(declension=DecnRecord(which=1, var=1),case=CaseType.Nom,number = NumberType.S,Gender=GenderType.M), 
        id="standard PropackEntry"
    ),
    pytest.param(PropackRecordIOService, PropackRecord(), id="standard PropackRecord"),
    pytest.param(AdjectiveRecordIOService, AdjectiveRecord(), id="standard AdjectiveRecord"),
    pytest.param(AdverbRecordIOService, AdverbRecord(), id="standard AdverbRecord"),
    pytest.param(NumeralRecordIOService, NumeralRecord(declension=DecnRecord(which=1,var=1),case=CaseType.Nom,number=NumberType.S,Gender=GenderType.M,sort=NumeralSortType.Card), id="standard NumeralRecord"),
    pytest.param(NumeralEntryIOService, NumeralEntry(declension=DecnRecord(which=1,var=1),case=CaseType.Nom,number=NumberType.S,Gender=GenderType.M,sort=NumeralSortType.Card), id="standard NumeralRecord"),
    pytest.param(SupineRecordIOService, SupineRecord(), id="standard SupineRecord"),
    pytest.param(PrepositionRecordIOService, PrepositionRecord(), id="standard PrepositionRecord"),
    pytest.param(ConjunctionRecordIOService, ConjunctionRecord(), id="standard ConjunctionRecord"),
    pytest.param(InterjectionRecordIOService, InterjectionRecord(), id="standard InterjectionRecord"),
    pytest.param(TackonRecordIOService, TackonRecord(), id="standard TackonRecord"),
    pytest.param(PrefixRecordIOService, PrefixRecord(), id="standard PrefixRecord"),
    pytest.param(SuffixRecordIOService, SuffixRecord(), id="standard SuffixRecord"),
    pytest.param(VparRecordIOService, VparRecord(con=DecnRecord(which=3,var=0),of_case=CaseType.Nom), id="standard VparRecord"),
    pytest.param(
        EwdsRecordIOService,
        EwdsRecord(w="love", aux="noun", n=42, pofs=PartOfSpeechType.N, freq=FrequencyType.A, semi=1, kind=15, rank=75),
        id="standard EwdsRecord",
    ),
]

@pytest.mark.parametrize("io_service, sample_data", MIXED_SERIALIZATION_CASES)
def test_string_conversion(io_service, sample_data, request):
    # 1. Resolve the object intelligently
    if isinstance(sample_data, str):
        # It's a string, so load the fixture dynamically
        sample_obj = request.getfixturevalue(sample_data)
    elif isinstance(sample_data, BaseModel):
        # It's already a Pydantic model, use it directly
        sample_obj = sample_data
    else:
        pytest.fail(f"Unknown sample data type: {type(sample_data)}")

    # 2. Run the common test logic
    serialized_str = io_service.put_to_string(sample_obj)
    print("test:Generated String",type(sample_data),serialized_str);
    deserialized_obj, _ = io_service.get_from_string(serialized_str)
    print("test:",type(sample_data),">",serialized_str,"< >",deserialized_obj,"<>",sample_obj,"<")
    
    # 3. Assert
    assert deserialized_obj == sample_obj

@pytest.mark.parametrize("io_service, sample_data", MIXED_SERIALIZATION_CASES)
def test_binary_conversion(io_service, sample_data, request):
    # 1. Resolve the object intelligently
    if isinstance(sample_data, str):
        # It's a string, so load the fixture dynamically
        sample_obj = request.getfixturevalue(sample_data)
    elif isinstance(sample_data, BaseModel):
        # It's already a Pydantic model, use it directly
        sample_obj = sample_data
    else:
        pytest.fail(f"Unknown sample data type: {type(sample_data)}")

    logger.debug("HELLO")
    # 2. Run the common test logic
    serialized_obj = io_service.to_bytes(sample_obj)
    deserialized_obj, _ = io_service.from_bytes(serialized_obj)
    print("test:",type(sample_data),deserialized_obj,sample_obj)
    
    # 3. Assert
    assert deserialized_obj == sample_obj
