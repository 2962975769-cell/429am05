import os
import json
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any, Iterator

from mood_diary.models import MoodRecord
from mood_diary.utils.errors import (
    DataStorageError,
    DataLoadError,
    DataSaveError,
    NoRecordsError
)


class BaseStorage(ABC):
    """数据存储抽象基类"""
    
    @abstractmethod
    def save(self, record: MoodRecord) -> MoodRecord:
        """保存情绪记录"""
        pass
    
    @abstractmethod
    def get_by_id(self, record_id: int) -> Optional[MoodRecord]:
        """根据ID获取记录"""
        pass
    
    @abstractmethod
    def get_all(self) -> List[MoodRecord]:
        """获取所有记录"""
        pass
    
    @abstractmethod
    def get_by_date_range(self, start_date: datetime, end_date: datetime) -> List[MoodRecord]:
        """获取指定日期范围内的记录"""
        pass
    
    @abstractmethod
    def get_recent(self, days: int = 7) -> List[MoodRecord]:
        """获取最近N天的记录"""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """获取记录总数"""
        pass
    
    @abstractmethod
    def delete(self, record_id: int) -> bool:
        """删除指定记录"""
        pass
    
    @abstractmethod
    def clear_all(self) -> None:
        """清除所有记录"""
        pass


class JSONStorage(BaseStorage):
    """JSON文件存储实现"""
    
    DEFAULT_DATA_DIR = "mood_data"
    DEFAULT_DATA_FILE = "mood_records.json"
    
    def __init__(self, data_dir: Optional[str] = None, data_file: Optional[str] = None):
        self.data_dir = data_dir or self.DEFAULT_DATA_DIR
        self.data_file = os.path.join(
            self.data_dir,
            data_file or self.DEFAULT_DATA_FILE
        )
        self._records: List[MoodRecord] = []
        self._next_id: int = 1
        self._init_storage()
        self._load_records()
    
    def _init_storage(self) -> None:
        """初始化存储目录"""
        try:
            if not os.path.exists(self.data_dir):
                os.makedirs(self.data_dir)
        except OSError as e:
            raise DataStorageError(f"创建数据目录失败: {e}")
    
    def _load_records(self) -> None:
        """从文件加载记录"""
        if not os.path.exists(self.data_file):
            self._records = []
            self._next_id = 1
            return
        
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                raw_data = json.load(f)
                
            self._records = [MoodRecord.from_dict(item) for item in raw_data]
            
            if self._records:
                self._next_id = max(r.id for r in self._records if r.id) + 1
            else:
                self._next_id = 1
                
        except (json.JSONDecodeError, IOError, KeyError) as e:
            raise DataLoadError(f"加载情绪记录失败: {e}")
    
    def _save_to_file(self) -> None:
        """保存记录到文件"""
        try:
            raw_data = [record.to_dict() for record in self._records]
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(raw_data, f, ensure_ascii=False, indent=2)
        except IOError as e:
            raise DataSaveError(f"保存情绪记录失败: {e}")
    
    def save(self, record: MoodRecord) -> MoodRecord:
        """保存情绪记录"""
        if record.id is None:
            record.id = self._next_id
            self._next_id += 1
        else:
            for i, existing in enumerate(self._records):
                if existing.id == record.id:
                    self._records[i] = record
                    self._save_to_file()
                    return record
        
        self._records.append(record)
        self._save_to_file()
        return record
    
    def get_by_id(self, record_id: int) -> Optional[MoodRecord]:
        """根据ID获取记录"""
        for record in self._records:
            if record.id == record_id:
                return record
        return None
    
    def get_all(self) -> List[MoodRecord]:
        """获取所有记录"""
        return list(self._records)
    
    def get_by_date_range(self, start_date: datetime, end_date: datetime) -> List[MoodRecord]:
        """获取指定日期范围内的记录"""
        end_date = end_date + timedelta(days=1)
        return [
            record for record in self._records
            if start_date <= record.timestamp < end_date
        ]
    
    def get_recent(self, days: int = 7) -> List[MoodRecord]:
        """获取最近N天的记录"""
        cutoff_date = datetime.now() - timedelta(days=days)
        return [
            record for record in self._records
            if record.timestamp >= cutoff_date
        ]
    
    def count(self) -> int:
        """获取记录总数"""
        return len(self._records)
    
    def delete(self, record_id: int) -> bool:
        """删除指定记录"""
        for i, record in enumerate(self._records):
            if record.id == record_id:
                del self._records[i]
                self._save_to_file()
                return True
        return False
    
    def clear_all(self) -> None:
        """清除所有记录"""
        self._records = []
        self._next_id = 1
        self._save_to_file()
    
    def __iter__(self) -> Iterator[MoodRecord]:
        return iter(self._records)
    
    def __len__(self) -> int:
        return len(self._records)
