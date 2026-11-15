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

from .latin_utils_inflections_package_decn_record_io import   DecnRecord
from .latin_utils_inflections_package_decn_record_io import  DecnRecordIOService
from .latin_utils_inflections_package_ending_record_io import  EndingRecord
from .latin_utils_inflections_package_ending_record_io import  EndingRecordIOService
from .latin_utils_inflections_package_ending_record_io import  NullEndingRecord
from .latin_utils_inflections_package_inflection_record_io import  InflectionRecordIOService
from .latin_utils_inflections_package_inflection_record_io import  InflectionRecord
from .latin_utils_inflections_package_inflection_record_io import  NullInflectionRecord
from .latin_utils_inflections_package_stem_type_io import  StemTypeIOService
from .latin_utils_inflections_package_ending_record_io import  NullEndingRecord
from .latin_utils_inflections_package_inflection_record_io import  InflectionRecordIOService
from .latin_utils_inflections_package_inflection_record_io import  InflectionRecord
from .latin_utils_inflections_package_inflection_record_io import  NullInflectionRecord
from .latin_utils_inflections_package_stem_type_io import  StemTypeIOService
from .latin_utils_inflections_package_quality_record_io import  QualityRecord
from .latin_utils_inflections_package_quality_record_io import  QualityRecordIOService
from .latin_utils_inflections_package_quality_record_io import  NullQualityRecord
from .latin_utils_inflections_package_vpar_record_io import  DictionaryPackageService,VparRecord
from .latin_utils_inflections_package_verb_record_io import VerbRecord 
from .latin_utils_inflections_package_supine_record_io import SupineRecord
from .latin_utils_inflections_package import  AgeType
from .latin_utils_inflections_package import  CaseType
from .latin_utils_inflections_package import  ComparisonType
from .latin_utils_inflections_package import  FrequencyType
from .latin_utils_inflections_package import  GenderType
from .latin_utils_inflections_package import  GiveUp
from .latin_utils_inflections_package import  MoodType
from .latin_utils_inflections_package import  NumberType
from .latin_utils_inflections_package import  NumeralSortType
from .latin_utils_inflections_package import  PartOfSpeechType
from .latin_utils_inflections_package import  PersonType
from .latin_utils_inflections_package import  TenseType
from .latin_utils_inflections_package import  VoiceType
from .latin_utils_inflections_package  import  VariantType
from  .latin_utils_inflections_package import NounKindType

from  .latin_utils_inflections_package import PronounKindType
from .latin_utils_inflections_package import StemKeyType
from .latin_utils_inflections_package_stem_type_io import MAX_STEM_SIZE
from .latin_utils_inflections_package import NullStemType
from .latin_utils_inflections_package import NumeralValueType
from .latin_utils_inflections_package import VerbKindType
from .latin_utils_inflections_package import MeaningType
from .latin_utils_inflections_package import NullMeaningType
from .latin_utils_inflections_package import StemType
from .latin_utils_inflections_package import FixType
from .latin_utils_inflections_package import NullFixType
from .latin_utils_inflections_package import MAX_MEANING_SIZE
from .latin_utils_inflections_package import MAX_ENDING_SIZE
from .latin_utils_inflections_package import SIZE_OF_INFLECTIONS_SECTION
from .latin_utils_inflections_package import InflectionsPackage
