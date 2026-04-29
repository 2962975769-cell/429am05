from abc import ABC, abstractmethod
from typing import Optional, Dict, Any

from mood_diary.models import SentimentResult, SentimentPolarity
from mood_diary.utils.errors import (
    SentimentAnalysisError,
    AnalyzerInitializationError,
    InvalidTextError
)


class BaseSentimentAnalyzer(ABC):
    """情感分析器抽象基类"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """分析器名称"""
        pass
    
    @property
    @abstractmethod
    def version(self) -> str:
        """分析器版本"""
        pass
    
    @abstractmethod
    def analyze(self, text: str) -> SentimentResult:
        """分析文本情感"""
        pass
    
    def _validate_text(self, text: str) -> None:
        """验证输入文本"""
        if not text or not text.strip():
            raise InvalidTextError("文本输入不能为空或仅包含空白字符")
    
    def _classify_polarity(self, score: float) -> SentimentPolarity:
        """根据分数分类情感极性"""
        if score > 0.6:
            return SentimentPolarity.POSITIVE
        elif score < 0.4:
            return SentimentPolarity.NEGATIVE
        else:
            return SentimentPolarity.NEUTRAL
    
    def _get_description(self, polarity: SentimentPolarity) -> str:
        """获取情感描述"""
        descriptions = {
            SentimentPolarity.POSITIVE: "正面情绪",
            SentimentPolarity.NEUTRAL: "中性情绪",
            SentimentPolarity.NEGATIVE: "负面情绪"
        }
        return descriptions.get(polarity, "未知情绪")
