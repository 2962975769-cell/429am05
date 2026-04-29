from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict

from mood_diary.models import MoodRecord, SentimentResult, SentimentPolarity
from mood_diary.storage import BaseStorage, JSONStorage
from mood_diary.analyzers import (
    BaseSentimentAnalyzer,
    SentimentAnalyzerFactory
)
from mood_diary.services.support_service import SupportService
from mood_diary.services.visualization_service import VisualizationService
from mood_diary.utils.errors import (
    InvalidTextError,
    NoRecordsError,
    ConfigurationError
)


class MoodDiaryService:
    """情绪日记核心服务类"""
    
    def __init__(self, 
                 storage: Optional[BaseStorage] = None,
                 analyzer: Optional[BaseSentimentAnalyzer] = None,
                 visualization_service: Optional[VisualizationService] = None):
        
        self.storage = storage or JSONStorage()
        self.analyzer = analyzer or SentimentAnalyzerFactory.get_default_analyzer()
        self.visualization_service = visualization_service or VisualizationService()
        self.support_service = SupportService()
    
    def analyze_text(self, text: str) -> SentimentResult:
        """
        分析文本情感
        
        Args:
            text: 待分析的文本
        
        Returns:
            情感分析结果
        """
        if not text or not text.strip():
            raise InvalidTextError("情绪记录文本不能为空")
        
        return self.analyzer.analyze(text)
    
    def add_mood_record(self, text: str) -> MoodRecord:
        """
        添加情绪记录
        
        Args:
            text: 情绪记录文本
        
        Returns:
            创建的情绪记录
        """
        sentiment = self.analyze_text(text)
        record = MoodRecord(text=text, sentiment=sentiment)
        saved_record = self.storage.save(record)
        return saved_record
    
    def check_and_provide_support(self) -> Optional[Dict[str, str]]:
        """
        检查是否需要提供情绪支持
        
        Returns:
            如果需要支持，返回支持消息字典；否则返回None
        """
        recent_records = self.storage.get_recent(days=3)
        
        if self.support_service.check_negative_mood(recent_records, days=3, threshold=2):
            return self.support_service.get_support_message()
        
        return None
    
    def get_all_records(self) -> List[MoodRecord]:
        """获取所有情绪记录"""
        return self.storage.get_all()
    
    def get_recent_records(self, days: int = 7) -> List[MoodRecord]:
        """获取最近N天的记录"""
        return self.storage.get_recent(days=days)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取情绪统计信息
        
        Returns:
            包含统计信息的字典
        """
        records = self.storage.get_all()
        
        if not records:
            raise NoRecordsError("没有情绪记录可用于统计")
        
        total = len(records)
        positive_count = sum(1 for r in records if r.is_positive())
        negative_count = sum(1 for r in records if r.is_negative())
        neutral_count = sum(1 for r in records if r.is_neutral())
        
        avg_score = sum(r.score for r in records) / total
        
        recent_7 = self.storage.get_recent(days=7)
        recent_avg = None
        if recent_7:
            recent_avg = sum(r.score for r in recent_7) / len(recent_7)
        
        return {
            'total_records': total,
            'positive': {
                'count': positive_count,
                'percentage': positive_count / total * 100
            },
            'negative': {
                'count': negative_count,
                'percentage': negative_count / total * 100
            },
            'neutral': {
                'count': neutral_count,
                'percentage': neutral_count / total * 100
            },
            'average_score': round(avg_score, 3),
            'recent_7_days_avg': round(recent_avg, 3) if recent_avg else None
        }
    
    def generate_weekly_chart(self) -> str:
        """生成每周情绪趋势图"""
        records = self.storage.get_recent(days=7)
        return self.visualization_service.generate_mood_chart(records, period='week')
    
    def generate_monthly_chart(self) -> str:
        """生成每月情绪趋势图"""
        records = self.storage.get_recent(days=30)
        return self.visualization_service.generate_mood_chart(records, period='month')
    
    def get_record_by_id(self, record_id: int) -> Optional[MoodRecord]:
        """根据ID获取记录"""
        return self.storage.get_by_id(record_id)
    
    def delete_record(self, record_id: int) -> bool:
        """删除指定记录"""
        return self.storage.delete(record_id)
    
    def clear_all_records(self) -> None:
        """清除所有记录"""
        self.storage.clear_all()
    
    def get_record_count(self) -> int:
        """获取记录总数"""
        return self.storage.count()
