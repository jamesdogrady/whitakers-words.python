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
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..support_utils.developer_parameters import DeveloperParametersService

class PutStatService:
    """
    Expert migration of the Words_Engine.Put_Stat procedure to Python 3.12+.
    Provides a centralized logging utility for internal engine statistics 
    and diagnostic traces #[cite: 3566-3568].
    """

    @staticmethod
    def put_stat(developer_params: DeveloperParametersService, s: str) -> None:
        """
        Implementation of procedure Put_Stat .
        
        Writes a diagnostic string to the statistics file if the engine has 
        initialized the logging stream.
        
        Logic Parity:
        1. Checks if the 'Stats' file handle is active (replicates 'Ada.Text_IO.Is_Open') .
        2. Appends the string followed by a newline (replicates 'Ada.Text_IO.Put_Line') .
        """
        # Logic: Verify that the stats stream managed by DeveloperParameters is available 
        if developer_params.stats_file and not developer_params.stats_file.closed:
            # Replicates: Ada.Text_IO.Put_Line (Stats, S) 
            developer_params.stats_file.write(f"{s}\n")
            # Ensure immediate visibility for diagnostics
            developer_params.stats_file.flush()

# --- Public API Stub (.pyi equivalent) ---

"""
from ..support_utils.developer_parameters import DeveloperParametersService

class PutStatService:
    @staticmethod
    def put_stat(developer_params: DeveloperParametersService, s: str) -> None: ...
"""
