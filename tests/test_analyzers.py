import unittest
from unittest.mock import Mock, patch

from mood_diary.analyzers import (
    BaseSentimentAnalyzer,
    SentimentAnalyzerFactory,
    SnowNLPAnalyzer,
    TextBlobAnalyzer
)
from mood_diary.models import SentimentPolarity
from mood_diary.utils.errors import (
    InvalidTextError,
    ConfigurationError,
    AnalyzerInitializationError
)


class TestBaseSentimentAnalyzer(unittest.TestCase):
    """测试基础分析器抽象类"""
    
    class TestAnalyzer(BaseSentimentAnalyzer):
        """测试用的具体实现"""
        
        @property
        def name(self):
            return "TestAnalyzer"
        
        @property
        def version(self):
            return "1.0.0"
        
        def analyze(self, text):
            from mood_diary.models import SentimentResult
            return SentimentResult(
                polarity=SentimentPolarity.NEUTRAL,
                score=0.5,
                description="测试"
            )
    
    def setUp(self):
        self.analyzer = self.TestAnalyzer()
    
    def test_validate_text_valid(self):
        """测试验证有效文本"""
        self.analyzer._validate_text("有效的文本")
    
    def test_validate_text_empty(self):
        """测试验证空文本"""
        with self.assertRaises(InvalidTextError):
            self.analyzer._validate_text("")
        
        with self.assertRaises(InvalidTextError):
            self.analyzer._validate_text("   ")
    
    def test_classify_polarity(self):
        """测试极性分类"""
        self.assertEqual(
            self.analyzer._classify_polarity(0.9),
            SentimentPolarity.POSITIVE
        )
        self.assertEqual(
            self.analyzer._classify_polarity(0.5),
            SentimentPolarity.NEUTRAL
        )
        self.assertEqual(
            self.analyzer._classify_polarity(0.1),
            SentimentPolarity.NEGATIVE
        )
    
    def test_get_description(self):
        """测试获取描述"""
        self.assertEqual(
            self.analyzer._get_description(SentimentPolarity.POSITIVE),
            "正面情绪"
        )
        self.assertEqual(
            self.analyzer._get_description(SentimentPolarity.NEUTRAL),
            "中性情绪"
        )
        self.assertEqual(
            self.analyzer._get_description(SentimentPolarity.NEGATIVE),
            "负面情绪"
        )


class TestSentimentAnalyzerFactory(unittest.TestCase):
    """测试分析器工厂"""
    
    class MockAnalyzer(BaseSentimentAnalyzer):
        @property
        def name(self):
            return "MockAnalyzer"
        @property
        def version(self):
            return "0.0.1"
        def analyze(self, text):
            from mood_diary.models import SentimentResult
            return SentimentResult(SentimentPolarity.NEUTRAL, 0.5, "测试")
    
    def test_register_analyzer(self):
        """测试注册分析器"""
        factory = SentimentAnalyzerFactory
        original_count = len(factory._analyzers)
        
        factory.register_analyzer('mock', self.MockAnalyzer)
        
        self.assertIn('mock', factory._analyzers)
    
    def test_create_analyzer(self):
        """测试创建分析器"""
        SentimentAnalyzerFactory.register_analyzer('test_mock', self.MockAnalyzer)
        
        analyzer = SentimentAnalyzerFactory.create_analyzer('test_mock')
        
        self.assertIsInstance(analyzer, self.MockAnalyzer)
    
    def test_create_analyzer_invalid(self):
        """测试创建无效分析器"""
        with self.assertRaises(ConfigurationError):
            SentimentAnalyzerFactory.create_analyzer('non_existent_analyzer')
    
    def test_get_available_analyzers(self):
        """测试获取可用分析器"""
        available = SentimentAnalyzerFactory.get_available_analyzers()
        
        self.assertIsInstance(available, dict)


class TestSnowNLPAnalyzer(unittest.TestCase):
    """测试SnowNLP分析器"""
    
    def setUp(self):
        try:
            self.analyzer = SnowNLPAnalyzer()
        except AnalyzerInitializationError:
            self.skipTest("SnowNLP 未安装")
    
    def test_name_and_version(self):
        """测试名称和版本"""
        self.assertEqual(self.analyzer.name, "SnowNLP")
        self.assertIsInstance(self.analyzer.version, str)
    
    def test_analyze_positive(self):
        """测试分析正面文本"""
        result = self.analyzer.analyze("今天天气真好，心情特别愉快！")
        
        self.assertIsNotNone(result)
        self.assertTrue(0.0 <= result.score <= 1.0)
    
    def test_analyze_negative(self):
        """测试分析负面文本"""
        result = self.analyzer.analyze("今天天气真差，心情特别糟糕！")
        
        self.assertIsNotNone(result)
        self.assertTrue(0.0 <= result.score <= 1.0)
    
    def test_analyze_empty(self):
        """测试分析空文本"""
        with self.assertRaises(InvalidTextError):
            self.analyzer.analyze("")


class TestTextBlobAnalyzer(unittest.TestCase):
    """测试TextBlob分析器"""
    
    def setUp(self):
        try:
            self.analyzer = TextBlobAnalyzer()
        except AnalyzerInitializationError:
            self.skipTest("TextBlob 未安装")
    
    def test_name_and_version(self):
        """测试名称和版本"""
        self.assertEqual(self.analyzer.name, "TextBlob")
        self.assertIsInstance(self.analyzer.version, str)
    
    def test_analyze_positive(self):
        """测试分析正面文本"""
        result = self.analyzer.analyze("I feel happy and great today!")
        
        self.assertIsNotNone(result)
        self.assertTrue(0.0 <= result.score <= 1.0)
    
    def test_analyze_negative(self):
        """测试分析负面文本"""
        result = self.analyzer.analyze("I feel sad and terrible today.")
        
        self.assertIsNotNone(result)
        self.assertTrue(0.0 <= result.score <= 1.0)
    
    def test_analyze_empty(self):
        """测试分析空文本"""
        with self.assertRaises(InvalidTextError):
            self.analyzer.analyze("")


if __name__ == '__main__':
    unittest.main()
