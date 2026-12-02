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

from typing import Final, Set
from enum import Enum
from  ..inflections_package import PartOfSpeechType
# --- Dependencies (Imported from previously migrated inflections_package) ---

class WeedService:
    """
    Expert migration of Ada WEED to Python 3.12+.
    Filters common English "noise" words according to exact Ada logic,
    maintaining fixed-width character parity via backslash replacement.
    """

    # --  Conjunctions
    _CONJUNCTIONS: Final[Set[str]] = {
        "and", "or", "but", "if"
    }

    # --  Prepositions
    _PREPOSITIONS: Final[Set[str]] = {
        "of", "to", "in", "into", "with", "w", "without", "for", "per",
        "on", "upon", "by", "from", "between", "at", "towards", "under",
        "before", "against", "around", "through", "after", "like",
        "similar", "than", "as"
    }

    # --  General nouns
    _NOUNS_1: Final[Set[str]] = {
        "person", "man", "men", "woman", "member", "species", "instrument",
        "word", "words", "parts", "title", "office", "thing", "day", "land",
        "plant", "plants", "tree", "fish", "stone", "stones", "gem",
        "vessel", "pieces", "animal", "bird", "measure", "inhabitant",
        "place", "tribe", "group", "official", "things", "something", "law"
    }

    # --  Common nouns (Note: No Pofs check in original Ada logic)
    _NOUNS_2: Final[Set[str]] = {
        "something", "quality", "heap", "amount", "money", "part", "front",
        "preparation", "purpose", "bit", "way", "maker", "material",
        "action", "act", "form", "point", "right", "order", "area", "rest",
        "cover", "Rome", "rome", "praenomen", "gens", "offering", "note",
        "water", "ear", "end", "ritual", "rite", "hair", "time",
        "charactistic", "building", "sea", "ship"
    }

    # -- Adjectives
    _ADJECTIVES_1: Final[Set[str]] = {
        "some", "several", "another", "male", "legal", "female", "official",
        "no", "wild", "dark", "sacred", "Roman", "roman", "precious",
        "short", "long", "low", "young", "old", "large", "light", "round",
        "high", "near", "little", "small"
    }

    # -- More Adjectives (includes: --  great-great uncle)
    _ADJECTIVES_2: Final[Set[str]] = {
        "more", "military", "many", "suitable", "hot", "used", "joint",
        "proper", "great", "full", "sexual", "public", "white", "secret",
        "hard", "good", "fine", "common"
    }

    # -- Adverbs (pure)
    _ADVERBS: Final[Set[str]] = {
        "up", "out", "over", "down", "back", "forth", "foward", "about",
        "together", "off", "much", "throughly", "closly", "well", "very",
        "not", "too", "also", "when", "where", "then", "there", "so"
    }

    # --  Pronouns and indefinites
    _PRONOUNS: Final[Set[str]] = {
        "one", "ones", "he", "any", "anyone", "anything", "each", "every",
        "other", "you", "who", "whatever", "oneself", "self", "all", "it",
        "this", "she", "such", "what", "which", "that", "same"
    }

    # --  Posessives (Note: No Pofs check in original Ada logic)
    _POSSESSIVES: Final[Set[str]] = {
        "kind", "manner", "variety", "its", "own", "his", "ones", "one's",
        "pertaining", "belonging", "containing", "consisting", "relating",
        "resembling", "abounding", "concerned", "producing", "connected",
        "made", "used", "having"
    }

    # --  Verbs (includes: --      !!)
    _VERBS: Final[Set[str]] = {
        "take", "make", "go", "bring", "cut", "Put", "set", "grow", "give",
        "cause", "turn", "fall", "hold", "keep", "construct", "throw",
        "lay", "remove", "produce", "use", "order", "provide", "being",
        "making", "lacking"
    }

    # --  Compounding verbs / Supporting verbs
    _AUX_VERBS: Final[Set[str]] = {
        "have", "has", "had", "was", "be", "become", "can", "do", "may",
        "must", "let", "is", "been", "begin"
    }

    @staticmethod
    def weed(word: str, pofs: PartOfSpeechType) -> str:
        # --  In contrast to the Latin phase where the prioritization takes
        # --  is at runtime for the English most of the work is done
        # --  beforehand both the setting of a priority class for each
        # --  entry in the scan of DICTLINE and the WEEDing/TRIMming done
        # --  herein
        
        # --  There may not be much reason to WEED
        # --  If there are a hundred "the", does it matter. No one should
        # --  Input "the". But it is a matter of logic and secondary effects
        # --  (special on "the")
        kill = False

        if pofs != PartOfSpeechType.CONJ and \
           word in WeedService._CONJUNCTIONS:
            kill = True

        if pofs != PartOfSpeechType.PREP and \
           word in WeedService._PREPOSITIONS:
            kill = True

        if pofs != PartOfSpeechType.N and word in WeedService._NOUNS_1:
            kill = True

        if word in WeedService._NOUNS_2:
            kill = True

        if pofs != PartOfSpeechType.ADJ and \
           word in WeedService._ADJECTIVES_1:
            kill = True

        if pofs != PartOfSpeechType.ADJ and \
           word in WeedService._ADJECTIVES_2:
            kill = True

        if pofs != PartOfSpeechType.ADV and word in WeedService._ADVERBS:
            kill = True

        if pofs not in (PartOfSpeechType.PRON, PartOfSpeechType.PACK) and \
           word in WeedService._PRONOUNS:
            kill = True

        if word in WeedService._POSSESSIVES:
            kill = True

        if pofs != PartOfSpeechType.V and word in WeedService._VERBS:
            kill = True

        if word in WeedService._AUX_VERBS:
            kill = True

        if kill:
            return "\\" * len(word)

        return word