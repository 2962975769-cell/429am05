from typing import Dict, Type, Optional, Any

from mood_diary.analyzers.base_analyzer import BaseSentimentAnalyzer
from mood_diary.utils.errors import ConfigurationError


class SentimentAnalyzerFactory:
    """情感分析器工厂类"""
    
    _analyzers: Dict[str, Type[BaseSentimentAnalyzer]] = {}
    
    @classmethod
    def register_analyzer(cls, name: str, analyzer_class: Type[BaseSentimentAnalyzer]) -> None:
        """注册分析器"""
        cls._analyzers[name.lower()] = analyzer_class
    
    @classmethod
    def create_analyzer(cls, name: str, **kwargs: Any) -> BaseSentimentAnalyzer:
        """创建分析器实例"""
        name_lower = name.lower()
        
        if name_lower not in cls._analyzers:
            available = ", ".join(cls._analyzers.keys())
            raise ConfigurationError(
                f"未知的分析器: {name}。可用的分析器: {available}"
            )
        
        analyzer_class = cls._analyzers[name_lower]
        return analyzer_class(**kwargs)
    
    @classmethod
    def get_available_analyzers(cls) -> Dict[str, Type[BaseSentimentAnalyzer]]:
        """获取所有可用的分析器"""
        return dict(cls._analyzers)
    
    @classmethod
    def get_default_analyzer(cls) -> BaseSentimentAnalyzer:
        """获取默认分析器（优先使用SnowNLP）"""
        if 'snownlp' in cls._analyzers:
            return cls.create_analyzer('snownlp')
        elif 'textblob' in cls._analyzers:
            return cls.create_analyzer('textblob')
        else:
            raise ConfigurationError("没有可用的情感分析器")


try:
    from mood_diary.analyzers.snownlp_analyzer import SnowNLPAnalyzer
    SentimentAnalyzerFactory.register_analyzer('snownlp', SnowNLPAnalyzer)
except ImportError:
    pass

try:
    from mood_diary.analyzers.textblob_analyzer import TextBlobAnalyzer
    SentimentAnalyzerFactory.register_analyzer('textblob', TextBlobAnalyzer)
except ImportError:
    pass
