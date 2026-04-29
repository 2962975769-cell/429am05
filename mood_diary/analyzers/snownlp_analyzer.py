from typing import Dict, Any

from mood_diary.models import SentimentResult
from mood_diary.analyzers.base_analyzer import BaseSentimentAnalyzer
from mood_diary.utils.errors import (
    SentimentAnalysisError,
    AnalyzerInitializationError
)


class SnowNLPAnalyzer(BaseSentimentAnalyzer):
    """SnowNLP情感分析器实现"""
    
    def __init__(self):
        self._name = "SnowNLP"
        self._version = "0.12.3"
        self._snownlp = None
        self._initialize()
    
    def _initialize(self) -> None:
        """初始化SnowNLP"""
        try:
            import snownlp
            self._snownlp = snownlp
        except ImportError:
            raise AnalyzerInitializationError(
                f"{self._name} 库未安装。请运行: pip install snownlp"
            )
    
    @property
    def name(self) -> str:
        return self._name
    
    @property
    def version(self) -> str:
        return self._version
    
    def analyze(self, text: str) -> SentimentResult:
        """使用SnowNLP分析文本情感"""
        self._validate_text(text)
        
        try:
            s = self._snownlp.SnowNLP(text)
            sentiment_score = s.sentiments
            
            sentiment_score = max(0.0, min(1.0, sentiment_score))
            
            polarity = self._classify_polarity(sentiment_score)
            description = self._get_description(polarity)
            
            raw_data = {
                'words': s.words,
                'sentences': s.sentences,
                'keywords': s.keywords(5) if hasattr(s, 'keywords') else []
            }
            
            return SentimentResult(
                polarity=polarity,
                score=round(sentiment_score, 3),
                description=description,
                raw_data=raw_data
            )
            
        except Exception as e:
            raise SentimentAnalysisError(f"SnowNLP情感分析失败: {str(e)}")
