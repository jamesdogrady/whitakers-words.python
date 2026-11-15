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

from .support_utils_addons_package import  AddonsPackage
from .support_utils_addons_package import  PrefixEntry
from .support_utils_addons_package import  PrefixItem
from .support_utils_addons_package import  SuffixEntry
from .support_utils_addons_package import  SuffixItem
from .support_utils_addons_package import  TackonEntry
from .support_utils_addons_package import  TackonItem
from .support_utils_addons_package import  TargetEntry
from .support_utils_char_utils import  CharUtils
from .support_utils_dictionary_form import  get_dictionary_form
from .support_utils_line_stuff_prefix_line_io import  PrefixLine
from .support_utils_line_stuff_prefix_line_io import  PrefixLineIOService
from .support_utils_line_stuff_suffix_line_io import  DictionaryFormError
from .support_utils_line_stuff_suffix_line_io import  NotFoundError
from .support_utils_line_stuff_suffix_line_io import  dictionary_form
from .support_utils_line_stuff_tackon_line_io import  TackonLine
from .support_utils_line_stuff_tackon_line_io import  TackonLineIOService
from .support_utils_line_stuff_unique_entry_io import  QualityRecord
from .support_utils_line_stuff_unique_entry_io import  UniqueEntry
from .support_utils_line_stuff_unique_entry_io import  UniqueEntryError
from .support_utils_line_stuff import  DictionaryItem
from .support_utils_line_stuff import  DictionaryItem
from .support_utils_line_stuff import  LineStuffService
from .support_utils_line_stuff import  PrefixLine
from .support_utils_line_stuff import  SuffixLine
from .support_utils_line_stuff import  TackonLine
from .support_utils_line_stuff import  UniqueEntry
from .support_utils_uniques_package import  UniqueItem
from .support_utils_uniques_package import  UniqueItem
from .support_utils_uniques_package import  UniquesPackage
from .support_utils_word_support_package import  DictionaryStem
from .support_utils_word_support_package import  WordSupportPackage
from .support_utils_word_support_package import  DictionaryStemIOService
from .support_utils import  SupportUtils
from .support_utils_char_utils import StemType
