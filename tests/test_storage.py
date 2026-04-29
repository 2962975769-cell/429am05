import unittest
import tempfile
import os
import shutil
from datetime import datetime, timedelta

from mood_diary.storage import JSONStorage, BaseStorage
from mood_diary.models import MoodRecord, SentimentResult, SentimentPolarity


class TestJSONStorage(unittest.TestCase):
    """测试JSON存储"""
    
    def setUp(self):
        """设置测试环境"""
        self.test_dir = tempfile.mkdtemp()
        self.storage = JSONStorage(data_dir=self.test_dir, data_file="test_records.json")
        
        self.positive_sentiment = SentimentResult(
            polarity=SentimentPolarity.POSITIVE,
            score=0.85,
            description="正面情绪"
        )
        self.negative_sentiment = SentimentResult(
            polarity=SentimentPolarity.NEGATIVE,
            score=0.15,
            description="负面情绪"
        )
    
    def tearDown(self):
        """清理测试环境"""
        shutil.rmtree(self.test_dir)
    
    def test_initialization(self):
        """测试初始化"""
        self.assertIsInstance(self.storage, BaseStorage)
        self.assertEqual(self.storage.count(), 0)
        
        data_file = os.path.join(self.test_dir, "test_records.json")
        self.assertTrue(os.path.exists(self.test_dir))
    
    def test_save_new_record(self):
        """测试保存新记录"""
        record = MoodRecord(text="今天很开心", sentiment=self.positive_sentiment)
        
        saved = self.storage.save(record)
        
        self.assertIsNotNone(saved.id)
        self.assertEqual(self.storage.count(), 1)
        
        retrieved = self.storage.get_by_id(saved.id)
        self.assertEqual(retrieved.text, "今天很开心")
    
    def test_save_existing_record(self):
        """测试更新现有记录"""
        record = MoodRecord(text="原始文本", sentiment=self.positive_sentiment)
        saved = self.storage.save(record)
        original_id = saved.id
        
        saved.text = "更新后的文本"
        updated = self.storage.save(saved)
        
        self.assertEqual(updated.id, original_id)
        self.assertEqual(self.storage.count(), 1)
        
        retrieved = self.storage.get_by_id(original_id)
        self.assertEqual(retrieved.text, "更新后的文本")
    
    def test_get_by_id_non_existent(self):
        """测试获取不存在的记录"""
        retrieved = self.storage.get_by_id(999)
        self.assertIsNone(retrieved)
    
    def test_get_all(self):
        """测试获取所有记录"""
        for i in range(5):
            record = MoodRecord(text=f"记录 {i}", sentiment=self.positive_sentiment)
            self.storage.save(record)
        
        all_records = self.storage.get_all()
        self.assertEqual(len(all_records), 5)
    
    def test_get_by_date_range(self):
        """测试按日期范围获取"""
        now = datetime.now()
        two_days_ago = now - timedelta(days=2)
        one_week_ago = now - timedelta(days=7)
        
        record1 = MoodRecord(text="今天", sentiment=self.positive_sentiment)
        self.storage.save(record1)
        
        record2 = MoodRecord(text="两天前", sentiment=self.negative_sentiment)
        record2.timestamp = two_days_ago
        self.storage.save(record2)
        
        record3 = MoodRecord(text="一周前", sentiment=self.positive_sentiment)
        record3.timestamp = one_week_ago
        self.storage.save(record3)
        
        start_date = two_days_ago - timedelta(hours=1)
        end_date = now
        
        in_range = self.storage.get_by_date_range(start_date, end_date)
        self.assertEqual(len(in_range), 2)
        
        dates = [r.date for r in in_range]
        self.assertIn(record1.date, dates)
        self.assertIn(record2.date, dates)
    
    def test_get_recent(self):
        """测试获取最近记录"""
        now = datetime.now()
        one_week_ago = now - timedelta(days=7)
        two_weeks_ago = now - timedelta(days=14)
        
        record1 = MoodRecord(text="最近", sentiment=self.positive_sentiment)
        self.storage.save(record1)
        
        record2 = MoodRecord(text="一周前", sentiment=self.negative_sentiment)
        record2.timestamp = one_week_ago
        self.storage.save(record2)
        
        record3 = MoodRecord(text="两周前", sentiment=self.positive_sentiment)
        record3.timestamp = two_weeks_ago
        self.storage.save(record3)
        
        recent_10_days = self.storage.get_recent(days=10)
        self.assertEqual(len(recent_10_days), 2)
        
        recent_5_days = self.storage.get_recent(days=5)
        self.assertEqual(len(recent_5_days), 1)
    
    def test_count(self):
        """测试计数"""
        self.assertEqual(self.storage.count(), 0)
        
        for i in range(3):
            record = MoodRecord(text=f"测试 {i}", sentiment=self.positive_sentiment)
            self.storage.save(record)
        
        self.assertEqual(self.storage.count(), 3)
    
    def test_delete(self):
        """测试删除"""
        record = MoodRecord(text="要删除的记录", sentiment=self.positive_sentiment)
        saved = self.storage.save(record)
        record_id = saved.id
        
        self.assertEqual(self.storage.count(), 1)
        
        deleted = self.storage.delete(record_id)
        self.assertTrue(deleted)
        self.assertEqual(self.storage.count(), 0)
        
        deleted_again = self.storage.delete(record_id)
        self.assertFalse(deleted_again)
    
    def test_clear_all(self):
        """测试清除所有记录"""
        for i in range(10):
            record = MoodRecord(text=f"记录 {i}", sentiment=self.positive_sentiment)
            self.storage.save(record)
        
        self.assertEqual(self.storage.count(), 10)
        
        self.storage.clear_all()
        
        self.assertEqual(self.storage.count(), 0)
    
    def test_iteration(self):
        """测试迭代"""
        for i in range(3):
            record = MoodRecord(text=f"迭代测试 {i}", sentiment=self.positive_sentiment)
            self.storage.save(record)
        
        count = 0
        for record in self.storage:
            self.assertIsInstance(record, MoodRecord)
            count += 1
        
        self.assertEqual(count, 3)
    
    def test_len(self):
        """测试len()"""
        self.assertEqual(len(self.storage), 0)
        
        record = MoodRecord(text="测试", sentiment=self.positive_sentiment)
        self.storage.save(record)
        
        self.assertEqual(len(self.storage), 1)
    
    def test_persistence(self):
        """测试数据持久化"""
        record = MoodRecord(text="持久化测试", sentiment=self.positive_sentiment)
        saved = self.storage.save(record)
        
        new_storage = JSONStorage(data_dir=self.test_dir, data_file="test_records.json")
        
        retrieved = new_storage.get_by_id(saved.id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.text, "持久化测试")


if __name__ == '__main__':
    unittest.main()
