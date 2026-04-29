from typing import Dict, Any

from mood_diary.models import SentimentResult
from mood_diary.analyzers.base_analyzer import BaseSentimentAnalyzer
from mood_diary.utils.errors import (
    SentimentAnalysisError,
    AnalyzerInitializationError
)


class TextBlobAnalyzer(BaseSentimentAnalyzer):
    """TextBlob情感分析器实现"""
    
    def __init__(self):
        self._name = "TextBlob"
        self._version = "0.17.1"
        self._textblob = None
        self._initialize()
    
    def _initialize(self) -> None:
        """初始化TextBlob"""
        try:
            from textblob import TextBlob
            self._textblob = TextBlob
        except ImportError:
            raise AnalyzerInitializationError(
                f"{self._name} 库未安装。请运行: pip install textblob"
            )
    
    @property
    def name(self) -> str:
        return self._name
    
    @property
    def version(self) -> str:
        return self._version
    
    def analyze(self, text: str) -> SentimentResult:
        """使用TextBlob分析文本情感"""
        self._validate_text(text)
        
        try:
            blob = self._textblob(text)
            
            polarity = blob.sentiment.polarity
            
            sentiment_score = (polarity + 1) / 2
            
            sentiment_score = max(0.0, min(1.0, sentiment_score))
            
            polarity_enum = self._classify_polarity(sentiment_score)
            description = self._get_description(polarity_enum)
            
            raw_data = {
                'polarity': polarity,
                'subjectivity': blob.sentiment.subjectivity,
                'noun_phrases': list(blob.noun_phrases)[:10]
            }
            
            return SentimentResult(
                polarity=polarity_enum,
                score=round(sentiment_score, 3),
                description=description,
                raw_data=raw_data
            )
            
        except Exception as e:
            raise SentimentAnalysisError(f"TextBlob情感分析失败: {str(e)}")
