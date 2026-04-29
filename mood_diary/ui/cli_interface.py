from typing import Optional, List
import sys

from mood_diary.services import MoodDiaryService
from mood_diary.ui.message_handler import UIMessageHandler
from mood_diary.utils.errors import MoodDiaryBaseError


class CLIInterface:
    """命令行界面类"""
    
    MENU_OPTIONS = {
        '1': '记录今日心情',
        '2': '查看最近记录',
        '3': '查看情绪统计',
        '4': '生成每周情绪趋势图',
        '5': '生成每月情绪趋势图',
        '6': '退出程序'
    }
    
    def __init__(self, service: Optional[MoodDiaryService] = None):
        self.service = service or MoodDiaryService()
        self.ui = UIMessageHandler()
    
    def run(self) -> None:
        """启动CLI界面"""
        self._show_welcome()
        
        while True:
            try:
                self._show_menu()
                choice = self._get_user_choice()
                
                if choice == '6':
                    self._show_exit_message()
                    break
                
                self._handle_choice(choice)
                
            except KeyboardInterrupt:
                print("\n\n⚠️ 程序被用户中断")
                self._show_exit_message()
                break
            except MoodDiaryBaseError as e:
                self.ui.error(str(e), e.error_code)
            except Exception as e:
                self.ui.error(f"发生意外错误: {str(e)}")
    
    def _show_welcome(self) -> None:
        """显示欢迎信息"""
        self.ui.section("情绪日记助手")
        print("📝 记录您的心情，了解自己的情绪变化")
        print("💡 程序会分析您的情绪，并在需要时提供支持")
    
    def _show_menu(self) -> None:
        """显示主菜单"""
        print("\n" + "=" * 50)
        print("请选择操作:")
        for key, value in self.MENU_OPTIONS.items():
            print(f"{key}. {value}")
    
    def _get_user_choice(self) -> str:
        """获取用户选择"""
        choice = input("\n请输入选项 (1-6): ").strip()
        
        while choice not in self.MENU_OPTIONS:
            self.ui.error("无效选项，请重新输入")
            choice = input("请输入选项 (1-6): ").strip()
        
        return choice
    
    def _handle_choice(self, choice: str) -> None:
        """处理用户选择"""
        handlers = {
            '1': self._handle_add_record,
            '2': self._handle_view_records,
            '3': self._handle_statistics,
            '4': self._handle_weekly_chart,
            '5': self._handle_monthly_chart
        }
        
        handler = handlers.get(choice)
        if handler:
            handler()
    
    def _handle_add_record(self) -> None:
        """处理添加情绪记录"""
        text = input("\n请输入您今日的心情记录: ").strip()
        
        if not text:
            self.ui.error("心情记录不能为空，请重新输入")
            return
        
        record = self.service.add_mood_record(text)
        
        self.ui.success("记录已保存！")
        self.ui.sentiment_result({
            'description': record.sentiment.description,
            'score': record.score
        })
        
        support = self.service.check_and_provide_support()
        if support:
            self.ui.support_message(support)
    
    def _handle_view_records(self) -> None:
        """处理查看最近记录"""
        limit_input = input("请输入要查看的记录数量 (默认10): ").strip()
        
        try:
            limit = int(limit_input) if limit_input.isdigit() else 10
        except ValueError:
            limit = 10
        
        records = self.service.get_recent_records(days=30)
        self.ui.recent_records(records, limit=limit)
    
    def _handle_statistics(self) -> None:
        """处理查看统计信息"""
        try:
            stats = self.service.get_statistics()
            self.ui.statistics(stats)
        except MoodDiaryBaseError as e:
            self.ui.error(str(e), e.error_code)
    
    def _handle_weekly_chart(self) -> None:
        """处理生成每周图表"""
        try:
            file_path = self.service.generate_weekly_chart()
            self.ui.chart_saved(file_path)
        except MoodDiaryBaseError as e:
            self.ui.error(str(e), e.error_code)
    
    def _handle_monthly_chart(self) -> None:
        """处理生成每月图表"""
        try:
            file_path = self.service.generate_monthly_chart()
            self.ui.chart_saved(file_path)
        except MoodDiaryBaseError as e:
            self.ui.error(str(e), e.error_code)
    
    def _show_exit_message(self) -> None:
        """显示退出消息"""
        print("\n👋 感谢使用情绪日记助手！")
        print("💡 记得每天记录心情，了解自己的情绪变化。")
