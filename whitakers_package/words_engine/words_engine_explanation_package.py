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
    xxx_meaning: MeaningType = Field(default=NullMeaningType, alias="Xxx_Meaning")
    
    # Meaning text for syncopated perfect forms (contracted vowels)
    yyy_meaning: MeaningType = Field(default=NullMeaningType, alias="Yyy_Meaning")
    
    # Meaning text for unidentified or variant proper names
    nnn_meaning: MeaningType = Field(default=NullMeaningType, alias="Nnn_Meaning")
    
    # Meaning text for Roman numerals found in text
    rrr_meaning: MeaningType = Field(default=NullMeaningType, alias="Rrr_Meaning")
    
    # Meaning text for compounded words (e.g., prepositions joined to nouns)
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
