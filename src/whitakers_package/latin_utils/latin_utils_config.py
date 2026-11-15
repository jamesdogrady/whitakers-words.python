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
from importlib import resources
import os
from typing import Final
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum
from enum import IntEnum
dict_path = str(resources.files("whitakers_package").joinpath("data"))
# Accessing the base dictionary file within the package
PACKAGE_DICTIONARY_PATH = dict_path
USER_DICTIONARY_PATH = dict_path

# --- Dependencies (Representing the PARAMETERS package referenced in the source) ---
class ConfigurationType(Enum) :
    Developer_Version=0
    User_Version=1
    Only_Meanings= 2



class MethodType(IntEnum):
    Interactive = 0
    Command_Line_Input = 1
    Command_Line_Files = 2

class LanguageType(IntEnum):
    Latin_To_English = 0
    English_To_Latin = 1

class ConfigRecord(BaseModel):
    """
    Holds global configuration state.
    Enforces types for settings originally stored in the Ada Latin_Utils.Config package.
    """
    model_config = ConfigDict(validate_assignment=True)
   
    output_screen_size: int = Field(default=20, description="Default screen size for output")
    method: MethodType = Field(default=MethodType.Interactive, description="Current input method")
    language: LanguageType = Field(default=LanguageType.Latin_To_English, description="Translation direction")
    suppress_preface: bool = Field(default=False, description="Flag to silence introductory text")

    def set_supress_prefix(self, value : bool):
        self.suppress_preface = value
    def set_method(self,value : MethodType):
        self.method = value
    def get_method_type(self) -> MethodType:
        return self.method
    def set_language(self,value : LanguageType):
        self.language = value
    def set_output_screen_size(self,value : int):
        self.output_screen_size = value

    @staticmethod
    def path( file_name: str) -> str:
        """
        Implementation of function Path (File_Name : String) return String.
        
        Constructs a full file path by prepending the dictionary directory if configured.
        """
        # Ada: if Parameters.Dictionary_Path = "" then return File_Name;
        # Ada: return Parameters.Dictionary_Path & "/" & File_Name;
        # Pythonic implementation uses os.path.join to ensure cross-platform compatibility (handling '/' vs '\')
        return os.path.join(PACKAGE_DICTIONARY_PATH,file_name)

# --- Public API Stub (.pyi equivalent) ---

"""
from pydantic import BaseModel

class ConfigParameters(BaseModel):
    dictionary_path: str
    suppress_preface: bool
    help_active: bool

class ConfigService:
    def __init__(self, parameters: ConfigParameters): ...
    def path(self, file_name: str) -> str: ...
    @property
    def suppress_preface(self) -> bool: ...
    @property
    def help(self) -> bool: ...
"""
