#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
情绪日记助手 - 主程序入口
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mood_diary import CLIInterface, MoodDiaryService
from mood_diary.utils.errors import MoodDiaryBaseError


def main():
    """主函数"""
    try:
        service = MoodDiaryService()
        cli = CLIInterface(service)
        cli.run()
    except MoodDiaryBaseError as e:
        print(f"\n❌ [{e.error_code}] {e.message}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 程序启动失败: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
