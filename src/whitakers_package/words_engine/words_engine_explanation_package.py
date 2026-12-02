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

from __future__ import annotations
from pydantic import BaseModel, Field, ConfigDict
from ..inflections_package import MeaningType, NullMeaningType

# --- Core Data Models ---

class Explanations(BaseModel):
    """
    Expert migration of the Words_Engine.Explanation_Package record.
    Captures additional explanatory metadata generated during specific morphological 'tricks' 
    and specialized parsing paths (Syncope, Roman Numerals, etc.).
    """
    model_config = ConfigDict(validate_assignment=True)

    # Meaning text for orthographic 'tricks' (e.g., spelling variations)
    # --  For TRICKS
    xxx_meaning: MeaningType = Field(default=NullMeaningType, alias="Xxx_Meaning")
    
    # Meaning text for syncopated perfect forms (contracted vowels)
    # --  For SYNCOPE
    yyy_meaning: MeaningType = Field(default=NullMeaningType, alias="Yyy_Meaning")
    
    # Meaning text for unidentified or variant proper names
    # --  For Names
    nnn_meaning: MeaningType = Field(default=NullMeaningType, alias="Nnn_Meaning")
    
    # Meaning text for Roman numerals found in text
    # --  For Roman Numerals
    rrr_meaning: MeaningType = Field(default=NullMeaningType, alias="Rrr_Meaning")
    
    # Meaning text for compounded words (e.g., prepositions joined to nouns)
    # --  For COMPOUNDED
    ppp_meaning: MeaningType = Field(default=NullMeaningType, alias="Ppp_Meaning")


# --- Public API Stub (.pyi equivalent) ---

"""
from pydantic import BaseModel
from ..inflections_package import MeaningType

class Explanations(BaseModel):
    xxx_meaning: MeaningType
    yyy_meaning: MeaningType
    nnn_meaning: MeaningType
    rrr_meaning: MeaningType
    ppp_meaning: MeaningType
"""
