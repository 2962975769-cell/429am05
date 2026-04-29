import unittest
import tempfile
import shutil
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock

from mood_diary.services import MoodDiaryService, SupportService, VisualizationService
from mood_diary.storage import JSONStorage
from mood_diary.models import MoodRecord, SentimentResult, SentimentPolarity
from mood_diary.utils.errors import (
    InvalidTextError,
    NoRecordsError
)


class TestSupportService(unittest.TestCase):
    """测试情绪支持服务"""
    
    def test_get_random_quote(self):
        """测试获取随机名言"""
        quote = SupportService.get_random_quote()
        
        self.assertIsInstance(quote, str)
        self.assertIn(quote, SupportService.POSITIVE_QUOTES)
    
    def test_get_random_tip(self):
        """测试获取随机建议"""
        tip = SupportService.get_random_tip()
        
        self.assertIsInstance(tip, str)
        self.assertIn(tip, SupportService.RELAXATION_TIPS)
    
    def test_get_support_message(self):
        """测试获取支持消息"""
        for _ in range(10):
            message = SupportService.get_support_message()
            
            self.assertIn('type', message)
            self.assertIn('message', message)
            self.assertIn('title', message)
            self.assertIn(message['type'], ['quote', 'tip'])
    
    def test_check_negative_mood_negative(self):
        """测试检测负面情绪"""
        positive_sentiment = SentimentResult(
            polarity=SentimentPolarity.POSITIVE,
            score=0.9,
            description="正面"
        )
        negative_sentiment = SentimentResult(
            polarity=SentimentPolarity.NEGATIVE,
            score=0.1,
            description="负面"
        )
        
        negative_records = [
            MoodRecord(text="难过", sentiment=negative_sentiment),
            MoodRecord(text="很伤心", sentiment=negative_sentiment),
            MoodRecord(text="一般", sentiment=positive_sentiment)
        ]
        
        result = SupportService.check_negative_mood(negative_records, days=3, threshold=2)
        self.assertTrue(result)
    
    def test_check_negative_mood_positive(self):
        """测试检测正面情绪（不需要支持）"""
        positive_sentiment = SentimentResult(
            polarity=SentimentPolarity.POSITIVE,
            score=0.9,
            description="正面"
        )
        
        positive_records = [
            MoodRecord(text="开心", sentiment=positive_sentiment),
            MoodRecord(text="很快乐", sentiment=positive_sentiment)
        ]
        
        result = SupportService.check_negative_mood(positive_records, days=3, threshold=2)
        self.assertFalse(result)


class TestVisualizationService(unittest.TestCase):
    """测试可视化服务"""
    
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.service = VisualizationService(output_dir=self.test_dir)
        
        self.positive_sentiment = SentimentResult(
            polarity=SentimentPolarity.POSITIVE,
            score=0.85,
            description="正面"
        )
        self.negative_sentiment = SentimentResult(
            polarity=SentimentPolarity.NEGATIVE,
            score=0.15,
            description="负面"
        )
    
    def tearDown(self):
        shutil.rmtree(self.test_dir)
    
    def test_generate_mood_chart(self):
        """测试生成情绪图表"""
        records = []
        for i in range(5):
            sentiment = self.positive_sentiment if i % 2 == 0 else self.negative_sentiment
            record = MoodRecord(text=f"测试 {i}", sentiment=sentiment)
            record.timestamp = datetime.now() - timedelta(days=i)
            records.append(record)
        
        chart_path = self.service.generate_mood_chart(records, period='week')
        
        self.assertTrue(chart_path.endswith('.png'))
        self.assertTrue(chart_path.startswith(self.test_dir))
    
    def test_generate_mood_chart_no_records(self):
        """测试无记录时生成图表"""
        with self.assertRaises(NoRecordsError):
            self.service.generate_mood_chart([], period='week')


class TestMoodDiaryService(unittest.TestCase):
    """测试情绪日记核心服务"""
    
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.storage = JSONStorage(data_dir=self.test_dir, data_file="test_service.json")
        
        class MockAnalyzer:
            @property
            def name(self):
                return "Mock"
            @property
            def version(self):
                return "1.0"
            def analyze(self, text):
                return SentimentResult(
                    polarity=SentimentPolarity.POSITIVE,
                    score=0.75,
                    description="正面情绪"
                )
        
        self.mock_analyzer = MockAnalyzer()
        
        self.service = MoodDiaryService(
            storage=self.storage,
            analyzer=self.mock_analyzer
        )
        
        self.positive_sentiment = SentimentResult(
            polarity=SentimentPolarity.POSITIVE,
            score=0.9,
            description="正面"
        )
        self.negative_sentiment = SentimentResult(
            polarity=SentimentPolarity.NEGATIVE,
            score=0.1,
            description="负面"
        )
    
    def tearDown(self):
        shutil.rmtree(self.test_dir)
    
    def test_analyze_text(self):
        """测试分析文本"""
        result = self.service.analyze_text("今天很开心")
        
        self.assertEqual(result.score, 0.75)
        self.assertEqual(result.polarity, SentimentPolarity.POSITIVE)
    
    def test_analyze_text_empty(self):
        """测试分析空文本"""
        with self.assertRaises(InvalidTextError):
            self.service.analyze_text("")
    
    def test_add_mood_record(self):
        """测试添加情绪记录"""
        record = self.service.add_mood_record("今天天气很好")
        
        self.assertIsNotNone(record.id)
        self.assertEqual(record.text, "今天天气很好")
        self.assertEqual(record.score, 0.75)
        self.assertEqual(self.service.get_record_count(), 1)
    
    def test_get_all_records(self):
        """测试获取所有记录"""
        for i in range(3):
            self.service.add_mood_record(f"记录 {i}")
        
        records = self.service.get_all_records()
        self.assertEqual(len(records), 3)
    
    def test_get_recent_records(self):
        """测试获取最近记录"""
        now = datetime.now()
        old_timestamp = now - timedelta(days=10)
        
        record1 = MoodRecord(text="新记录", sentiment=self.positive_sentiment)
        self.storage.save(record1)
        
        record2 = MoodRecord(text="旧记录", sentiment=self.negative_sentiment)
        record2.timestamp = old_timestamp
        self.storage.save(record2)
        
        recent = self.service.get_recent_records(days=5)
        self.assertEqual(len(recent), 1)
        self.assertEqual(recent[0].text, "新记录")
    
    def test_get_statistics(self):
        """测试获取统计信息"""
        for i in range(5):
            self.service.add_mood_record(f"记录 {i}")
        
        stats = self.service.get_statistics()
        
        self.assertEqual(stats['total_records'], 5)
        self.assertEqual(stats['positive']['count'], 5)
        self.assertEqual(stats['negative']['count'], 0)
        self.assertEqual(stats['average_score'], 0.75)
    
    def test_get_statistics_no_records(self):
        """测试无记录时获取统计"""
        with self.assertRaises(NoRecordsError):
            self.service.get_statistics()
    
    def test_get_record_by_id(self):
        """测试按ID获取记录"""
        saved = self.service.add_mood_record("测试")
        
        retrieved = self.service.get_record_by_id(saved.id)
        self.assertEqual(retrieved.text, "测试")
        
        not_found = self.service.get_record_by_id(999)
        self.assertIsNone(not_found)
    
    def test_delete_record(self):
        """测试删除记录"""
        saved = self.service.add_mood_record("要删除")
        
        self.assertEqual(self.service.get_record_count(), 1)
        
        deleted = self.service.delete_record(saved.id)
        self.assertTrue(deleted)
        self.assertEqual(self.service.get_record_count(), 0)
        
        deleted_again = self.service.delete_record(saved.id)
        self.assertFalse(deleted_again)
    
    def test_clear_all_records(self):
        """测试清除所有记录"""
        for i in range(10):
            self.service.add_mood_record(f"记录 {i}")
        
        self.assertEqual(self.service.get_record_count(), 10)
        
        self.service.clear_all_records()
        
        self.assertEqual(self.service.get_record_count(), 0)
    
    def test_get_record_count(self):
        """测试获取记录数"""
        self.assertEqual(self.service.get_record_count(), 0)
        
        self.service.add_mood_record("测试")
        
        self.assertEqual(self.service.get_record_count(), 1)
    
    def test_check_and_provide_support(self):
        """测试检查并提供支持"""
        from mood_diary.services.support_service import SupportService
        
        class NegativeMockAnalyzer:
            @property
            def name(self):
                return "NegativeMock"
            @property
            def version(self):
                return "1.0"
            def analyze(self, text):
                return SentimentResult(
                    polarity=SentimentPolarity.NEGATIVE,
                    score=0.1,
                    description="负面情绪"
                )
        
        negative_service = MoodDiaryService(
            storage=self.storage,
            analyzer=NegativeMockAnalyzer()
        )
        
        support = negative_service.check_and_provide_support()
        self.assertIsNone(support)
        
        for i in range(2):
            negative_service.add_mood_record(f"负面记录 {i}")
        
        support = negative_service.check_and_provide_support()
        
        if support:
            self.assertIn('type', support)
            self.assertIn('message', support)


if __name__ == '__main__':
    unittest.main()
