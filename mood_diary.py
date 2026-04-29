import os
import json
import random
from datetime import datetime, timedelta
from collections import defaultdict

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.font_manager import FontProperties
from snownlp import SnowNLP


class MoodDiaryAssistant:
    def __init__(self):
        self.data_dir = "mood_data"
        self.data_file = os.path.join(self.data_dir, "mood_records.json")
        self.records = []
        self.positive_quotes = [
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
        self.relaxation_tips = [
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
        self._init_data_directory()
        self._load_records()

    def _init_data_directory(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def _load_records(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.records = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.records = []

    def _save_records(self):
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.records, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"保存记录时出错: {e}")

    def analyze_sentiment(self, text):
        if not text.strip():
            return {
                'polarity': 'neutral',
                'score': 0.5,
                'description': '文本为空，无法分析'
            }
        
        s = SnowNLP(text)
        sentiment_score = s.sentiments
        
        if sentiment_score > 0.6:
            polarity = 'positive'
            description = '正面情绪'
        elif sentiment_score < 0.4:
            polarity = 'negative'
            description = '负面情绪'
        else:
            polarity = 'neutral'
            description = '中性情绪'
        
        return {
            'polarity': polarity,
            'score': round(sentiment_score, 3),
            'description': description
        }

    def add_mood_record(self, text):
        sentiment = self.analyze_sentiment(text)
        record = {
            'id': len(self.records) + 1,
            'text': text,
            'sentiment': sentiment,
            'timestamp': datetime.now().isoformat(),
            'date': datetime.now().strftime('%Y-%m-%d')
        }
        
        self.records.append(record)
        self._save_records()
        
        print(f"\n✅ 记录已保存！")
        print(f"📊 情绪分析结果: {sentiment['description']}")
        print(f"⭐ 情绪评分: {sentiment['score']} (0.0-1.0)")
        
        self._check_negative_mood()
        
        return record

    def _check_negative_mood(self):
        recent_records = self.get_recent_records(days=3)
        negative_count = 0
        
        for record in recent_records:
            if record['sentiment']['polarity'] == 'negative':
                negative_count += 1
        
        if negative_count >= 2:
            print("\n🔴 检测到连续负面情绪，为您提供一些建议：")
            self._provide_support()

    def _provide_support(self):
        choice = random.choice(['quote', 'tip'])
        
        if choice == 'quote':
            quote = random.choice(self.positive_quotes)
            print(f"\n💬 励志名言:")
            print(f"   \"{quote}\"")
        else:
            tip = random.choice(self.relaxation_tips)
            print(f"\n🧘 放松建议:")
            print(f"   {tip}")
        
        print("\n💡 如果您感到情绪持续低落，请考虑寻求专业帮助。")

    def get_recent_records(self, days=7):
        cutoff_date = datetime.now() - timedelta(days=days)
        recent = []
        
        for record in self.records:
            record_date = datetime.fromisoformat(record['timestamp'])
            if record_date >= cutoff_date:
                recent.append(record)
        
        return recent

    def get_records_by_date_range(self, start_date, end_date):
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
        
        filtered = []
        for record in self.records:
            record_date = datetime.fromisoformat(record['timestamp'])
            if start <= record_date < end:
                filtered.append(record)
        
        return filtered

    def generate_mood_chart(self, period='week'):
        if period == 'week':
            days = 7
            title = '本周情绪趋势图'
        elif period == 'month':
            days = 30
            title = '本月情绪趋势图'
        else:
            raise ValueError("时间段只能是 'week' 或 'month'")
        
        recent_records = self.get_recent_records(days=days)
        
        if not recent_records:
            print(f"\n❌ 过去{days}天没有情绪记录，无法生成图表。")
            return None
        
        daily_data = defaultdict(list)
        for record in recent_records:
            date = record['date']
            score = record['sentiment']['score']
            daily_data[date].append(score)
        
        daily_avg = {}
        for date, scores in daily_data.items():
            daily_avg[date] = sum(scores) / len(scores)
        
        sorted_dates = sorted(daily_avg.keys())
        sorted_scores = [daily_avg[date] for date in sorted_dates]
        
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
        plt.rcParams['axes.unicode_minus'] = False
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        dates = [datetime.strptime(d, '%Y-%m-%d') for d in sorted_dates]
        
        colors = []
        for score in sorted_scores:
            if score > 0.6:
                colors.append('#4CAF50')
            elif score < 0.4:
                colors.append('#F44336')
            else:
                colors.append('#FFC107')
        
        ax.scatter(dates, sorted_scores, c=colors, s=100, alpha=0.8, zorder=5)
        
        ax.plot(dates, sorted_scores, color='#2196F3', linestyle='-', linewidth=2, alpha=0.6, zorder=3)
        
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
            plt.Line2D([0], [0], marker='o', color='w', label='正面情绪', markersize=10, markerfacecolor='#4CAF50'),
            plt.Line2D([0], [0], marker='o', color='w', label='中性情绪', markersize=10, markerfacecolor='#FFC107'),
            plt.Line2D([0], [0], marker='o', color='w', label='负面情绪', markersize=10, markerfacecolor='#F44336')
        ]
        ax.legend(handles=legend_elements, loc='best')
        
        plt.tight_layout()
        
        chart_file = os.path.join(self.data_dir, f'mood_chart_{period}_{datetime.now().strftime("%Y%m%d%H%M%S")}.png')
        plt.savefig(chart_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"\n📊 图表已保存: {chart_file}")
        return chart_file

    def show_statistics(self):
        if not self.records:
            print("\n❌ 没有情绪记录，无法显示统计信息。")
            return
        
        total_records = len(self.records)
        positive_count = sum(1 for r in self.records if r['sentiment']['polarity'] == 'positive')
        negative_count = sum(1 for r in self.records if r['sentiment']['polarity'] == 'negative')
        neutral_count = sum(1 for r in self.records if r['sentiment']['polarity'] == 'neutral')
        
        avg_score = sum(r['sentiment']['score'] for r in self.records) / total_records
        
        print(f"\n📊 情绪统计信息:")
        print(f"   总记录数: {total_records}")
        print(f"   正面情绪: {positive_count} ({positive_count/total_records*100:.1f}%)")
        print(f"   中性情绪: {neutral_count} ({neutral_count/total_records*100:.1f}%)")
        print(f"   负面情绪: {negative_count} ({negative_count/total_records*100:.1f}%)")
        print(f"   平均情绪评分: {avg_score:.3f}")
        
        recent_7 = self.get_recent_records(days=7)
        if recent_7:
            recent_avg = sum(r['sentiment']['score'] for r in recent_7) / len(recent_7)
            print(f"   近7天平均评分: {recent_avg:.3f}")

    def show_recent_records(self, limit=10):
        if not self.records:
            print("\n❌ 没有情绪记录。")
            return
        
        recent = self.records[-min(limit, len(self.records)):]
        
        print(f"\n📝 最近的情绪记录:")
        for i, record in enumerate(reversed(recent), 1):
            date = datetime.fromisoformat(record['timestamp']).strftime('%Y-%m-%d %H:%M')
            sentiment = record['sentiment']
            emoji = "😊" if sentiment['polarity'] == 'positive' else "😢" if sentiment['polarity'] == 'negative' else "😐"
            
            print(f"\n   {i}. [{date}] {emoji} {sentiment['description']} (评分: {sentiment['score']})")
            print(f"      记录: {record['text'][:50]}{'...' if len(record['text']) > 50 else ''}")

    def run(self):
        print("=" * 50)
        print("        情绪日记助手")
        print("=" * 50)
        print("📝 记录您的心情，了解自己的情绪变化")
        print("💡 程序会分析您的情绪，并在需要时提供支持")
        
        while True:
            print("\n" + "=" * 50)
            print("请选择操作:")
            print("1. 记录今日心情")
            print("2. 查看最近记录")
            print("3. 查看情绪统计")
            print("4. 生成每周情绪趋势图")
            print("5. 生成每月情绪趋势图")
            print("6. 退出程序")
            
            choice = input("\n请输入选项 (1-6): ")
            
            if choice == '1':
                text = input("\n请输入您今日的心情记录: ")
                if text.strip():
                    self.add_mood_record(text)
                else:
                    print("\n❌ 心情记录不能为空，请重新输入。")
            
            elif choice == '2':
                limit = input("请输入要查看的记录数量 (默认10): ")
                limit = int(limit) if limit.isdigit() else 10
                self.show_recent_records(limit)
            
            elif choice == '3':
                self.show_statistics()
            
            elif choice == '4':
                self.generate_mood_chart('week')
            
            elif choice == '5':
                self.generate_mood_chart('month')
            
            elif choice == '6':
                print("\n👋 感谢使用情绪日记助手！")
                print("💡 记得每天记录心情，了解自己的情绪变化。")
                break
            
            else:
                print("\n❌ 无效选项，请重新输入。")


if __name__ == "__main__":
    assistant = MoodDiaryAssistant()
    assistant.run()
