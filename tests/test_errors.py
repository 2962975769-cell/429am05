import unittest

from mood_diary.utils.errors import (
    MoodDiaryBaseError,
    InvalidTextError,
    DataStorageError,
    DataLoadError,
    DataSaveError,
    SentimentAnalysisError,
    AnalyzerInitializationError,
    VisualizationError,
    ConfigurationError,
    NoRecordsError
)


class TestMoodDiaryBaseError(unittest.TestCase):
    """测试基础异常类"""
    
    def test_initialization(self):
        """测试初始化"""
        error = MoodDiaryBaseError("测试错误消息", "TEST_ERROR")
        
        self.assertEqual(error.message, "测试错误消息")
        self.assertEqual(error.error_code, "TEST_ERROR")
    
    def test_default_error_code(self):
        """测试默认错误码"""
        error = MoodDiaryBaseError("测试错误")
        
        self.assertEqual(error.error_code, "UNKNOWN_ERROR")
    
    def test_str_representation(self):
        """测试字符串表示"""
        error = MoodDiaryBaseError("发生错误", "CUSTOM_CODE")
        str_repr = str(error)
        
        self.assertIn("CUSTOM_CODE", str_repr)
        self.assertIn("发生错误", str_repr)


class TestSpecificErrors(unittest.TestCase):
    """测试特定异常类"""
    
    def test_invalid_text_error(self):
        """测试无效文本错误"""
        error = InvalidTextError("文本不能为空")
        
        self.assertIsInstance(error, MoodDiaryBaseError)
        self.assertEqual(error.error_code, "INVALID_TEXT_ERROR")
        self.assertEqual(error.message, "文本不能为空")
    
    def test_default_invalid_text_error(self):
        """测试默认无效文本错误"""
        error = InvalidTextError()
        
        self.assertEqual(error.message, "文本输入无效")
    
    def test_data_storage_error(self):
        """测试数据存储错误"""
        error = DataStorageError("存储操作失败")
        
        self.assertIsInstance(error, MoodDiaryBaseError)
        self.assertEqual(error.error_code, "DATA_STORAGE_ERROR")
    
    def test_data_load_error(self):
        """测试数据加载错误"""
        error = DataLoadError("加载失败")
        
        self.assertIsInstance(error, DataStorageError)
        self.assertEqual(error.error_code, "DATA_LOAD_ERROR")
    
    def test_data_save_error(self):
        """测试数据保存错误"""
        error = DataSaveError("保存失败")
        
        self.assertIsInstance(error, DataStorageError)
        self.assertEqual(error.error_code, "DATA_SAVE_ERROR")
    
    def test_sentiment_analysis_error(self):
        """测试情感分析错误"""
        error = SentimentAnalysisError("分析失败")
        
        self.assertIsInstance(error, MoodDiaryBaseError)
        self.assertEqual(error.error_code, "SENTIMENT_ANALYSIS_ERROR")
    
    def test_analyzer_initialization_error(self):
        """测试分析器初始化错误"""
        error = AnalyzerInitializationError("初始化失败")
        
        self.assertIsInstance(error, SentimentAnalysisError)
        self.assertEqual(error.error_code, "ANALYZER_INIT_ERROR")
    
    def test_visualization_error(self):
        """测试可视化错误"""
        error = VisualizationError("可视化失败")
        
        self.assertIsInstance(error, MoodDiaryBaseError)
        self.assertEqual(error.error_code, "VISUALIZATION_ERROR")
    
    def test_configuration_error(self):
        """测试配置错误"""
        error = ConfigurationError("配置错误")
        
        self.assertIsInstance(error, MoodDiaryBaseError)
        self.assertEqual(error.error_code, "CONFIGURATION_ERROR")
    
    def test_no_records_error(self):
        """测试无记录错误"""
        error = NoRecordsError("没有记录")
        
        self.assertIsInstance(error, MoodDiaryBaseError)
        self.assertEqual(error.error_code, "NO_RECORDS_ERROR")
    
    def test_default_no_records_error(self):
        """测试默认无记录错误"""
        error = NoRecordsError()
        
        self.assertEqual(error.message, "没有找到情绪记录")


class TestErrorHierarchy(unittest.TestCase):
    """测试错误继承关系"""
    
    def test_data_load_error_hierarchy(self):
        """测试数据加载错误继承关系"""
        error = DataLoadError()
        
        self.assertIsInstance(error, DataLoadError)
        self.assertIsInstance(error, DataStorageError)
        self.assertIsInstance(error, MoodDiaryBaseError)
        self.assertIsInstance(error, Exception)
    
    def test_data_save_error_hierarchy(self):
        """测试数据保存错误继承关系"""
        error = DataSaveError()
        
        self.assertIsInstance(error, DataSaveError)
        self.assertIsInstance(error, DataStorageError)
        self.assertIsInstance(error, MoodDiaryBaseError)
    
    def test_analyzer_initialization_error_hierarchy(self):
        """测试分析器初始化错误继承关系"""
        error = AnalyzerInitializationError()
        
        self.assertIsInstance(error, AnalyzerInitializationError)
        self.assertIsInstance(error, SentimentAnalysisError)
        self.assertIsInstance(error, MoodDiaryBaseError)


if __name__ == '__main__':
    unittest.main()
