from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum


class SentimentPolarity(Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


@dataclass
class SentimentResult:
    polarity: SentimentPolarity
    score: float
    description: str
    raw_data: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        if not (0.0 <= self.score <= 1.0):
            raise ValueError(f"情绪评分必须在0.0到1.0之间，当前值: {self.score}")
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'polarity': self.polarity.value,
            'score': self.score,
            'description': self.description,
            'raw_data': self.raw_data
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SentimentResult':
        return cls(
            polarity=SentimentPolarity(data['polarity']),
            score=data['score'],
            description=data['description'],
            raw_data=data.get('raw_data')
        )


@dataclass
class MoodRecord:
    text: str
    sentiment: SentimentResult
    timestamp: datetime = field(default_factory=datetime.now)
    id: Optional[int] = None
    
    def __post_init__(self):
        if not self.text or not self.text.strip():
            raise ValueError("情绪记录文本不能为空")
    
    @property
    def date(self) -> str:
        return self.timestamp.strftime('%Y-%m-%d')
    
    @property
    def polarity(self) -> SentimentPolarity:
        return self.sentiment.polarity
    
    @property
    def score(self) -> float:
        return self.sentiment.score
    
    def is_positive(self) -> bool:
        return self.polarity == SentimentPolarity.POSITIVE
    
    def is_negative(self) -> bool:
        return self.polarity == SentimentPolarity.NEGATIVE
    
    def is_neutral(self) -> bool:
        return self.polarity == SentimentPolarity.NEUTRAL
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'text': self.text,
            'sentiment': self.sentiment.to_dict(),
            'timestamp': self.timestamp.isoformat(),
            'date': self.date
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MoodRecord':
        return cls(
            id=data.get('id'),
            text=data['text'],
            sentiment=SentimentResult.from_dict(data['sentiment']),
            timestamp=datetime.fromisoformat(data['timestamp'])
        )
    
    def __str__(self) -> str:
        emoji = "😊" if self.is_positive() else "😢" if self.is_negative() else "😐"
        return f"[{self.date}] {emoji} {self.sentiment.description} (评分: {self.score:.3f})"
