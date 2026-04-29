import os
import random
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple
from collections import defaultdict

from mood_diary.models import MoodRecord, SentimentPolarity
from mood_diary.storage import BaseStorage
from mood_diary.analyzers import BaseSentimentAnalyzer
from mood_diary.utils.errors import NoRecordsError


class SupportService:
    """情绪支持服务 - 提供励志名言和放松建议"""
    
    POSITIVE_QUOTES = [
        "每一天都是新的开始，相信自己，你能行！",
        "困难只是暂时的，坚持下去，彩虹就在前方。",
        "你的潜力是无限的，不要轻易放弃。",
        "每一次挫折都是成长的机会，勇敢面对吧！",
        "你比想象中更强大，相信自己的能力。",
        "今天的努力是明天成功的基石。",
        "保持积极的心态，一切都会好起来的。",
        "你值得拥有美好的一切，继续加油！",
        "失败是成功之母，从错误中学习，不断进步。",
        "你的笑容能照亮整个世界，保持微笑吧！"
    ]
    
    RELAXATION_TIPS = [
        "深呼吸几次，慢慢吸气，然后缓缓呼出。",
        "闭上眼睛，想象一个让你感到平静的地方。",
        "站起来活动一下身体，伸展四肢。",
        "喝一杯温水，让自己放松下来。",
        "听一些舒缓的音乐，让心情平静下来。",
        "出去散散步，呼吸新鲜空气。",
        "写下来让你感到焦虑的事情，然后把它们放在一边。",
        "做一些简单的瑜伽动作，放松身体。",
        "和朋友或家人聊聊天，分享你的感受。",
        "给自己一些时间，什么都不做，只是休息。"
    ]
    
    @classmethod
    def get_random_quote(cls) -> str:
        """获取随机励志名言"""
        return random.choice(cls.POSITIVE_QUOTES)
    
    @classmethod
    def get_random_tip(cls) -> str:
        """获取随机放松建议"""
        return random.choice(cls.RELAXATION_TIPS)
    
    @classmethod
    def get_support_message(cls) -> Dict[str, str]:
        """获取支持消息（名言或建议）"""
        choice = random.choice(['quote', 'tip'])
        if choice == 'quote':
            return {
                'type': 'quote',
                'message': cls.get_random_quote(),
                'title': '励志名言'
            }
        else:
            return {
                'type': 'tip',
                'message': cls.get_random_tip(),
                'title': '放松建议'
            }
    
    @classmethod
    def check_negative_mood(cls, records: List[MoodRecord], 
                            days: int = 3, threshold: int = 2) -> bool:
        """检查是否存在连续负面情绪"""
        negative_count = sum(1 for r in records if r.is_negative())
        return negative_count >= threshold
