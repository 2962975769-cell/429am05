from typing import Optional, Dict, Any, List

from mood_diary.models import MoodRecord, SentimentPolarity


class UIMessageHandler:
    """统一的UI消息处理器"""
    
    @staticmethod
    def success(message: str) -> None:
        """显示成功消息"""
        print(f"\n✅ {message}")
    
    @staticmethod
    def error(message: str, error_code: Optional[str] = None) -> None:
        """显示错误消息"""
        if error_code:
            print(f"\n❌ [{error_code}] {message}")
        else:
            print(f"\n❌ {message}")
    
    @staticmethod
    def info(message: str) -> None:
        """显示信息消息"""
        print(f"\nℹ️ {message}")
    
    @staticmethod
    def warning(message: str) -> None:
        """显示警告消息"""
        print(f"\n⚠️ {message}")
    
    @staticmethod
    def section(title: str) -> None:
        """显示标题分隔线"""
        print("\n" + "=" * 50)
        print(f"        {title}")
        print("=" * 50)
    
    @staticmethod
    def mood_record(record: MoodRecord, index: Optional[int] = None) -> None:
        """显示单条情绪记录"""
        emoji = UIMessageHandler.get_emoji(record.polarity)
        date_str = record.timestamp.strftime('%Y-%m-%d %H:%M')
        
        if index is not None:
            prefix = f"\n   {index}. "
        else:
            prefix = "\n   "
        
        print(f"{prefix}[{date_str}] {emoji} {record.sentiment.description}")
        print(f"      评分: {record.score:.3f}")
        print(f"      记录: {record.text[:50]}{'...' if len(record.text) > 50 else ''}")
    
    @staticmethod
    def statistics(stats: Dict[str, Any]) -> None:
        """显示统计信息"""
        print(f"\n📊 情绪统计信息:")
        print(f"   总记录数: {stats['total_records']}")
        print(f"   正面情绪: {stats['positive']['count']} ({stats['positive']['percentage']:.1f}%)")
        print(f"   中性情绪: {stats['neutral']['count']} ({stats['neutral']['percentage']:.1f}%)")
        print(f"   负面情绪: {stats['negative']['count']} ({stats['negative']['percentage']:.1f}%)")
        print(f"   平均情绪评分: {stats['average_score']:.3f}")
        
        if stats.get('recent_7_days_avg') is not None:
            print(f"   近7天平均评分: {stats['recent_7_days_avg']:.3f}")
    
    @staticmethod
    def support_message(support: Dict[str, str]) -> None:
        """显示支持消息"""
        print(f"\n🔴 检测到连续负面情绪，为您提供一些建议：")
        print(f"\n💬 {support['title']}:")
        print(f"   \"{support['message']}\"")
        print("\n💡 如果您感到情绪持续低落，请考虑寻求专业帮助。")
    
    @staticmethod
    def chart_saved(file_path: str) -> None:
        """显示图表已保存消息"""
        print(f"\n📊 图表已保存: {file_path}")
    
    @staticmethod
    def sentiment_result(result: Dict[str, Any]) -> None:
        """显示情感分析结果"""
        print(f"\n📊 情绪分析结果: {result['description']}")
        print(f"⭐ 情绪评分: {result['score']} (0.0-1.0)")
    
    @staticmethod
    def get_emoji(polarity: SentimentPolarity) -> str:
        """根据情绪极性获取emoji"""
        emojis = {
            SentimentPolarity.POSITIVE: "😊",
            SentimentPolarity.NEUTRAL: "😐",
            SentimentPolarity.NEGATIVE: "😢"
        }
        return emojis.get(polarity, "🤔")
    
    @staticmethod
    def recent_records(records: List[MoodRecord], limit: int = 10) -> None:
        """显示最近的情绪记录"""
        if not records:
            print("\n❌ 没有情绪记录。")
            return
        
        print(f"\n📝 最近的情绪记录:")
        display_records = records[-min(limit, len(records)):]
        
        for i, record in enumerate(reversed(display_records), 1):
            UIMessageHandler.mood_record(record, index=i)
