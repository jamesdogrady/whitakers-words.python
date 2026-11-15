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

from .latin_utils_dictionary_package_adjective_entry_io import  AdjectiveEntry
from .latin_utils_dictionary_package_adjective_entry_io import  AdjectiveEntryIOService
from .latin_utils_dictionary_package_adverb_entry_io import  AdverbEntry
from .latin_utils_dictionary_package_adverb_entry_io import  AdverbEntryIOService
from .latin_utils_dictionary_package_conjunction_entry_io import  ConjunctionEntry
from .latin_utils_dictionary_package_conjunction_entry_io import  ConjunctionEntryIOService
from .latin_utils_dictionary_package_dictionary_entry_io import  ParseRecord
from .latin_utils_dictionary_package_dictionary_entry_io import  NullInflectionRecord
from .latin_utils_dictionary_package_interjection_entry_io import  InterjectionEntry
from .latin_utils_dictionary_package_interjection_entry_io import  InterjectionEntryIOService
from .latin_utils_dictionary_package_kind_entry_io import  KindEntry
from .latin_utils_dictionary_package_kind_entry_io import  NullKindEntry
from .latin_utils_dictionary_package_kind_entry_io import  KindEntryIOService
from .latin_utils_dictionary_package_noun_entry_io import  NounEntry
from .latin_utils_dictionary_package_noun_entry_io import  NounEntryIOService
from .latin_utils_dictionary_package_numeral_entry_io import  NumeralEntry
from .latin_utils_dictionary_package_numeral_entry_io import  NumeralEntryIOService
from .latin_utils_dictionary_package_part_entry_io import  PartEntryIOService
from .latin_utils_dictionary_package_part_entry_io import  PartEntry
from .latin_utils_dictionary_package_preposition_entry_io import  PrepositionEntry
from .latin_utils_dictionary_package_preposition_entry_io import  PrepositionEntryIOService
from .latin_utils_dictionary_package_pronoun_entry_io import  PronounEntry
from .latin_utils_dictionary_package_pronoun_entry_io import  PronounEntryIOService
from .latin_utils_dictionary_package_propack_entry_io import  PropackEntry
from .latin_utils_dictionary_package_part_entry_io import  PartEntryIOService
from .latin_utils_dictionary_package_part_entry_io import  PartEntry
from .latin_utils_dictionary_package_preposition_entry_io import  PrepositionEntry
from .latin_utils_dictionary_package_preposition_entry_io import  PrepositionEntryIOService
from .latin_utils_dictionary_package_pronoun_entry_io import  PronounEntry
from .latin_utils_dictionary_package_pronoun_entry_io import  PronounEntryIOService
from .latin_utils_dictionary_package_propack_entry_io import  PropackEntry
from .latin_utils_dictionary_package_propack_entry_io import  PropackEntryIOService
from .latin_utils_dictionary_package_verb_entry_io import  VerbEntry
from .latin_utils_dictionary_package_verb_entry_io import  VerbEntryIOService
from .latin_utils_dictionary_package import  AreaType
from .latin_utils_dictionary_package import  DictionaryKind
from .latin_utils_dictionary_package import  DictionaryPackageService
from .latin_utils_dictionary_package import  GeoType
from .latin_utils_dictionary_package import  SourceType
from .latin_utils_dictionary_package import  number_of_stems
from .latin_utils_dictionary_package_dictionary_entry_io import NullParseRecord,Null_MNPC
