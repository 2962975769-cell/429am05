class MoodDiaryBaseError(Exception):
    """情绪日记助手基础异常类"""
    
    def __init__(self, message: str, error_code: str = "UNKNOWN_ERROR"):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)
    
    def __str__(self):
        return f"[{self.error_code}] {self.message}"


class InvalidTextError(MoodDiaryBaseError):
    """无效文本输入异常"""
    
    def __init__(self, message: str = "文本输入无效"):
        super().__init__(message, "INVALID_TEXT_ERROR")


class DataStorageError(MoodDiaryBaseError):
    """数据存储异常"""
    
    def __init__(self, message: str = "数据存储操作失败"):
        super().__init__(message, "DATA_STORAGE_ERROR")


class DataLoadError(DataStorageError):
    """数据加载异常"""
    
    def __init__(self, message: str = "数据加载失败"):
        super().__init__(message)
        self.error_code = "DATA_LOAD_ERROR"


class DataSaveError(DataStorageError):
    """数据保存异常"""
    
    def __init__(self, message: str = "数据保存失败"):
        super().__init__(message)
        self.error_code = "DATA_SAVE_ERROR"


class SentimentAnalysisError(MoodDiaryBaseError):
    """情感分析异常"""
    
    def __init__(self, message: str = "情感分析失败"):
        super().__init__(message, "SENTIMENT_ANALYSIS_ERROR")


class AnalyzerInitializationError(SentimentAnalysisError):
    """分析器初始化异常"""
    
    def __init__(self, message: str = "情感分析器初始化失败"):
        super().__init__(message)
        self.error_code = "ANALYZER_INIT_ERROR"


class VisualizationError(MoodDiaryBaseError):
    """可视化异常"""
    
    def __init__(self, message: str = "可视化操作失败"):
        super().__init__(message, "VISUALIZATION_ERROR")


class ConfigurationError(MoodDiaryBaseError):
    """配置异常"""
    
    def __init__(self, message: str = "配置错误"):
        super().__init__(message, "CONFIGURATION_ERROR")


class NoRecordsError(MoodDiaryBaseError):
    """无记录异常"""
    
    def __init__(self, message: str = "没有找到情绪记录"):
        super().__init__(message, "NO_RECORDS_ERROR")
