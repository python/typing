"""
Test NamedTuple and namedtuple can have soft keywords as field names as they are valid Python identifiers.
"""

from collections import namedtuple
from typing import NamedTuple

SoftKeywordMatch = namedtuple("SoftKeywordMatch", ["match"])  # OK
skmatch = SoftKeywordMatch(match=1)  # OK
_ = skmatch.match  # OK

SoftKeywordCase = namedtuple("SoftKeywordCase", ["case"])  # OK
skcase = SoftKeywordCase(case=1)  # OK
_ = skcase.case  # OK

SoftKeywordType = namedtuple("SoftKeywordType", ["type"])  # OK
sktype = SoftKeywordType(type=1)  # OK
_ = sktype.type  # OK

SoftKeywordLazy = namedtuple("SoftKeywordLazy", ["lazy"])  # OK
sklazy = SoftKeywordLazy(lazy=1)  # OK
_ = sklazy.lazy  # OK


class SoftKeywordsClass(NamedTuple):
    match: int  # OK
    case: int  # OK
    type: int  # OK
    lazy: int  # OK


skc = SoftKeywordsClass(match=1, case=2, type=3, lazy=4)
_ = skc.match  # OK
_ = skc.case  # OK
_ = skc.type  # OK
_ = skc.lazy  # OK


SoftKeywordFuncFormMatch = NamedTuple("SoftKeywordFuncFormMatch", [("match", int)])  # OK
skffmatch = SoftKeywordFuncFormMatch(match=1)  # OK
_ = skffmatch.match  # OK

SoftKeywordFuncFormCase = NamedTuple("SoftKeywordFuncFormCase", [("case", int)])  # OK
skffcase = SoftKeywordFuncFormCase(case=1)  # OK
_ = skffcase.case  # OK

SoftKeywordFuncFormType = NamedTuple("SoftKeywordFuncFormType", [("type", int)])  # OK
skfftype = SoftKeywordFuncFormType(type=1)  # OK
_ = skfftype.type  # OK

SoftKeywordFuncFormLazy = NamedTuple("SoftKeywordFuncFormLazy", [("lazy", int)])  # OK
skfflazy = SoftKeywordFuncFormLazy(lazy=1)  # OK
_ = skfflazy.lazy  # OK
