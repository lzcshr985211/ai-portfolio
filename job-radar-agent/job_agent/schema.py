# -*- coding: utf-8 -*-
"""结构化输出模型：JD 解析 / 匹配打分 / 改写建议。"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class JDRequirement(BaseModel):
    text: str
    kind: Literal["must", "nice"] = "must"
    weight: int = Field(default=3, ge=1, le=5, description="重要程度 1-5")


class ParsedJD(BaseModel):
    company: str = ""
    title: str = ""
    location: str = ""
    education: str = ""
    summary: str = ""
    must: list[JDRequirement] = Field(default_factory=list)
    nice: list[JDRequirement] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)


class MatchDimension(BaseModel):
    name: str
    score: int = Field(ge=0, le=100)
    evidence: list[str] = Field(default_factory=list, description="简历里的原句，找不到就留空")
    gap: str = ""


class MatchResult(BaseModel):
    overall: int = Field(ge=0, le=100)
    verdict: Literal["强烈建议投", "建议投", "可以试试", "不建议"]
    dimensions: list[MatchDimension] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
    summary: str = ""


class TailorResult(BaseModel):
    bullets: list[str] = Field(default_factory=list, description="改写后的要点，只能基于简历已有事实")
    intro: str = ""
    do_not_claim: list[str] = Field(default_factory=list, description="简历里没有、面试前别乱说的东西")
