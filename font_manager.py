from kivy.core.text import LabelBase
from kivy.resources import resource_add_path
import os


class FontManager:
    """字体管理器"""

    @staticmethod
    def register_fonts():
        """注册字体"""
        try:
            # 添加字体搜索路径
            font_paths = [
                'assets/fonts',
                'fonts',
                '/system/fonts',  # Android系统字体路径
                '/usr/share/fonts',  # Linux系统字体路径
                'C:/Windows/Fonts',  # Windows系统字体路径
                '/Library/Fonts',  # macOS系统字体路径
            ]

            # 尝试添加字体路径到资源路径
            for path in font_paths:
                if os.path.exists(path):
                    resource_add_path(path)

            # 注册中文字体
            chinese_fonts = [
                'simhei.ttf',  # 黑体
                'msyh.ttc',  # 微软雅黑
                'simsun.ttc',  # 宋体
                'DroidSansFallback.ttf',  # Android备用字体
                'Arial Unicode MS.ttf',  # macOS字体
            ]

            # 尝试注册字体
            for font_file in chinese_fonts:
                try:
                    LabelBase.register(name='ChineseFont', fn_regular=font_file)
                    print(f"成功注册字体: {font_file}")
                    return 'ChineseFont'
                except:
                    continue

            # 如果找不到中文字体，使用默认字体
            print("警告: 未找到中文字体，使用默认字体")
            return 'Roboto'

        except Exception as e:
            print(f"字体注册失败: {e}")
            return 'Roboto'


# 在模块加载时注册字体
DEFAULT_FONT = FontManager.register_fonts()