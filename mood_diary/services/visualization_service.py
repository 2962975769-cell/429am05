import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict

import matplotlib.pyplot as plt
import matplotlib.dates as mdates

from mood_diary.models import MoodRecord, SentimentPolarity
from mood_diary.utils.errors import VisualizationError, NoRecordsError


class VisualizationService:
    """可视化服务 - 生成情绪趋势图"""
    
    COLORS = {
        SentimentPolarity.POSITIVE: '#4CAF50',
        SentimentPolarity.NEUTRAL: '#FFC107',
        SentimentPolarity.NEGATIVE: '#F44336'
    }
    
    def __init__(self, output_dir: str = "mood_data"):
        self.output_dir = output_dir
        self._setup_matplotlib()
    
    def _setup_matplotlib(self) -> None:
        """设置matplotlib中文支持"""
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
        plt.rcParams['axes.unicode_minus'] = False
    
    def _ensure_output_dir(self) -> None:
        """确保输出目录存在"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def generate_mood_chart(self, records: List[MoodRecord], 
                            period: str = 'week',
                            title: Optional[str] = None) -> str:
        """
        生成情绪趋势图
        
        Args:
            records: 情绪记录列表
            period: 时间段 ('week' 或 'month')
            title: 图表标题
        
        Returns:
            生成的图表文件路径
        """
        if not records:
            raise NoRecordsError("没有情绪记录可用于生成图表")
        
        try:
            daily_data = defaultdict(list)
            for record in records:
                date = record.date
                score = record.score
                daily_data[date].append(score)
            
            daily_avg = {}
            for date, scores in daily_data.items():
                daily_avg[date] = sum(scores) / len(scores)
            
            sorted_dates = sorted(daily_avg.keys())
            sorted_scores = [daily_avg[date] for date in sorted_dates]
            
            if not title:
                title = f"{'本周' if period == 'week' else '本月'}情绪趋势图"
            
            fig, ax = plt.subplots(figsize=(12, 6))
            
            dates = [datetime.strptime(d, '%Y-%m-%d') for d in sorted_dates]
            
            colors = [self.COLORS.get(self._classify_polarity(score), '#9E9E9E') 
                     for score in sorted_scores]
            
            ax.scatter(dates, sorted_scores, c=colors, s=100, alpha=0.8, zorder=5)
            
            ax.plot(dates, sorted_scores, color='#2196F3', linestyle='-', 
                   linewidth=2, alpha=0.6, zorder=3)
            
            ax.axhline(y=0.5, color='gray', linestyle='--', alpha=0.5, zorder=1)
            ax.fill_between(dates, 0.4, 0.6, alpha=0.1, color='gray', zorder=0)
            
            ax.set_xlabel('日期', fontsize=12)
            ax.set_ylabel('情绪评分 (0.0-1.0)', fontsize=12)
            ax.set_title(title, fontsize=16, fontweight='bold')
            
            ax.set_ylim(0, 1)
            
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            ax.xaxis.set_major_locator(mdates.DayLocator(interval=1))
            plt.xticks(rotation=45)
            
            legend_elements = [
                plt.Line2D([0], [0], marker='o', color='w', label='正面情绪', 
                          markersize=10, markerfacecolor=self.COLORS[SentimentPolarity.POSITIVE]),
                plt.Line2D([0], [0], marker='o', color='w', label='中性情绪', 
                          markersize=10, markerfacecolor=self.COLORS[SentimentPolarity.NEUTRAL]),
                plt.Line2D([0], [0], marker='o', color='w', label='负面情绪', 
                          markersize=10, markerfacecolor=self.COLORS[SentimentPolarity.NEGATIVE])
            ]
            ax.legend(handles=legend_elements, loc='best')
            
            plt.tight_layout()
            
            self._ensure_output_dir()
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            chart_file = os.path.join(self.output_dir, f'mood_chart_{period}_{timestamp}.png')
            plt.savefig(chart_file, dpi=300, bbox_inches='tight')
            plt.close()
            
            return chart_file
            
        except Exception as e:
            raise VisualizationError(f"生成情绪图表失败: {str(e)}")
    
    def _classify_polarity(self, score: float) -> SentimentPolarity:
        """根据分数分类情绪极性"""
        if score > 0.6:
            return SentimentPolarity.POSITIVE
        elif score < 0.4:
            return SentimentPolarity.NEGATIVE
        else:
            return SentimentPolarity.NEUTRAL
