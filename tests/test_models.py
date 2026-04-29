import unittest
from datetime import datetime

from mood_diary.models import MoodRecord, SentimentResult, SentimentPolarity


class TestSentimentPolarity(unittest.TestCase):
    """测试情绪极性枚举"""
    
    def test_polarity_values(self):
        """测试极性值"""
        self.assertEqual(SentimentPolarity.POSITIVE.value, "positive")
        self.assertEqual(SentimentPolarity.NEUTRAL.value, "neutral")
        self.assertEqual(SentimentPolarity.NEGATIVE.value, "negative")
    
    def test_polarity_from_string(self):
        """测试从字符串创建极性"""
        self.assertEqual(SentimentPolarity("positive"), SentimentPolarity.POSITIVE)
        self.assertEqual(SentimentPolarity("neutral"), SentimentPolarity.NEUTRAL)
        self.assertEqual(SentimentPolarity("negative"), SentimentPolarity.NEGATIVE)


class TestSentimentResult(unittest.TestCase):
    """测试情感分析结果"""
    
    def test_create_valid_result(self):
        """测试创建有效的情感结果"""
        result = SentimentResult(
            polarity=SentimentPolarity.POSITIVE,
            score=0.85,
            description="正面情绪"
        )
        self.assertEqual(result.polarity, SentimentPolarity.POSITIVE)
        self.assertEqual(result.score, 0.85)
        self.assertEqual(result.description, "正面情绪")
    
    def test_score_validation(self):
        """测试分数验证"""
        with self.assertRaises(ValueError):
            SentimentResult(
                polarity=SentimentPolarity.POSITIVE,
                score=1.5,
                description="无效分数"
            )
        
        with self.assertRaises(ValueError):
            SentimentResult(
                polarity=SentimentPolarity.POSITIVE,
                score=-0.1,
                description="无效分数"
            )
    
    def test_to_dict(self):
        """测试转换为字典"""
        result = SentimentResult(
            polarity=SentimentPolarity.NEUTRAL,
            score=0.5,
            description="中性情绪",
            raw_data={'test': 'value'}
        )
        data = result.to_dict()
        self.assertEqual(data['polarity'], 'neutral')
        self.assertEqual(data['score'], 0.5)
        self.assertEqual(data['description'], '中性情绪')
        self.assertEqual(data['raw_data'], {'test': 'value'})
    
    def test_from_dict(self):
        """测试从字典创建"""
        data = {
            'polarity': 'negative',
            'score': 0.25,
            'description': '负面情绪',
            'raw_data': {'words': ['sad']}
        }
        result = SentimentResult.from_dict(data)
        self.assertEqual(result.polarity, SentimentPolarity.NEGATIVE)
        self.assertEqual(result.score, 0.25)
        self.assertEqual(result.description, '负面情绪')


class TestMoodRecord(unittest.TestCase):
    """测试情绪记录"""
    
    def setUp(self):
        """设置测试环境"""
        self.sentiment = SentimentResult(
            polarity=SentimentPolarity.POSITIVE,
            score=0.9,
            description="正面情绪"
        )
    
    def test_create_valid_record(self):
        """测试创建有效的情绪记录"""
        record = MoodRecord(
            text="今天天气很好，心情也很好！",
            sentiment=self.sentiment
        )
        self.assertEqual(record.text, "今天天气很好，心情也很好！")
        self.assertEqual(record.sentiment, self.sentiment)
        self.assertIsNone(record.id)
        self.assertIsInstance(record.timestamp, datetime)
    
    def test_empty_text_validation(self):
        """测试空文本验证"""
        with self.assertRaises(ValueError):
            MoodRecord(text="", sentiment=self.sentiment)
        
        with self.assertRaises(ValueError):
            MoodRecord(text="   ", sentiment=self.sentiment)
    
    def test_date_property(self):
        """测试日期属性"""
        record = MoodRecord(text="测试", sentiment=self.sentiment)
        expected_date = record.timestamp.strftime('%Y-%m-%d')
        self.assertEqual(record.date, expected_date)
    
    def test_polarity_property(self):
        """测试极性属性"""
        record = MoodRecord(text="测试", sentiment=self.sentiment)
        self.assertEqual(record.polarity, SentimentPolarity.POSITIVE)
    
    def test_score_property(self):
        """测试分数属性"""
        record = MoodRecord(text="测试", sentiment=self.sentiment)
        self.assertEqual(record.score, 0.9)
    
    def test_is_positive(self):
        """测试is_positive方法"""
        positive = MoodRecord(
            text="开心",
            sentiment=SentimentResult(SentimentPolarity.POSITIVE, 0.8, "正面")
        )
        neutral = MoodRecord(
            text="一般",
            sentiment=SentimentResult(SentimentPolarity.NEUTRAL, 0.5, "中性")
        )
        negative = MoodRecord(
            text="难过",
            sentiment=SentimentResult(SentimentPolarity.NEGATIVE, 0.2, "负面")
        )
        
        self.assertTrue(positive.is_positive())
        self.assertFalse(neutral.is_positive())
        self.assertFalse(negative.is_positive())
    
    def test_is_negative(self):
        """测试is_negative方法"""
        positive = MoodRecord(
            text="开心",
            sentiment=SentimentResult(SentimentPolarity.POSITIVE, 0.8, "正面")
        )
        negative = MoodRecord(
            text="难过",
            sentiment=SentimentResult(SentimentPolarity.NEGATIVE, 0.2, "负面")
        )
        
        self.assertFalse(positive.is_negative())
        self.assertTrue(negative.is_negative())
    
    def test_is_neutral(self):
        """测试is_neutral方法"""
        neutral = MoodRecord(
            text="一般",
            sentiment=SentimentResult(SentimentPolarity.NEUTRAL, 0.5, "中性")
        )
        
        self.assertTrue(neutral.is_neutral())
    
    def test_to_dict(self):
        """测试转换为字典"""
        record = MoodRecord(
            id=1,
            text="测试记录",
            sentiment=self.sentiment
        )
        data = record.to_dict()
        self.assertEqual(data['id'], 1)
        self.assertEqual(data['text'], "测试记录")
        self.assertEqual(data['sentiment']['polarity'], 'positive')
        self.assertEqual(data['date'], record.date)
    
    def test_from_dict(self):
        """测试从字典创建"""
        timestamp = datetime.now()
        data = {
            'id': 5,
            'text': '从字典创建',
            'sentiment': {
                'polarity': 'neutral',
                'score': 0.55,
                'description': '中性情绪'
            },
            'timestamp': timestamp.isoformat(),
            'date': timestamp.strftime('%Y-%m-%d')
        }
        
        record = MoodRecord.from_dict(data)
        self.assertEqual(record.id, 5)
        self.assertEqual(record.text, '从字典创建')
        self.assertEqual(record.polarity, SentimentPolarity.NEUTRAL)
        self.assertEqual(record.score, 0.55)
    
    def test_str(self):
        """测试字符串表示"""
        record = MoodRecord(text="测试", sentiment=self.sentiment)
        str_repr = str(record)
        self.assertIn('正面情绪', str_repr)
        self.assertIn(record.date, str_repr)


if __name__ == '__main__':
    unittest.main()
