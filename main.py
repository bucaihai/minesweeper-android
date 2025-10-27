from kivy.app import App
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.clock import Clock
from kivy.config import Config
import os
from game_fixed import MinesweeperGame
from font_manager import DEFAULT_FONT

# 配置窗口大小 - 设置为可适应手机竖屏
Config.set('graphics', 'width', '400')
Config.set('graphics', 'height', '700')
Config.set('graphics', 'resizable', '1')

# 禁用多点触控，防止键盘事件产生小红点
Config.set('input', 'mouse', 'mouse,disable_multitouch')

# 设置默认字体
Config.set('kivy', 'default_font', [DEFAULT_FONT])

from ui import MainMenu, GameScreen, DifficultyScreen, ScoresScreen, InstructionsScreen


class GameScreenWrapper(Screen):
    """游戏屏幕包装器，专门处理键盘事件"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = None
        self.game_widget = GameScreen()
        self.add_widget(self.game_widget)

        # Ctrl键状态
        self.ctrl_pressed = False

    def set_app(self, app):
        """设置应用实例"""
        self.app = app
        self.game_widget.set_app(app)

        # 绑定全局键盘事件
        Window.bind(on_key_down=self._on_keyboard_down)
        Window.bind(on_key_up=self._on_keyboard_up)

        # 监听窗口大小变化，确保布局适应
        Window.bind(on_resize=self._on_window_resize)

    def _on_window_resize(self, window, width, height):
        """窗口大小变化时重新布局"""
        # 修复：直接调用游戏组件的 on_window_resize 方法
        if hasattr(self.game_widget, 'on_window_resize'):
            self.game_widget.on_window_resize(window, width, height)

    def _on_keyboard_down(self, window, key, scancode, codepoint, modifiers):
        """处理键盘按下"""
        # 只在游戏界面处理键盘事件
        if self.app and self.app.screen_manager.current == 'game':
            # 检测Ctrl键
            if key in [305, 306]:  # 左Ctrl或右Ctrl
                self.ctrl_pressed = True
                print("Ctrl键按下")
                return True

            # ESC键返回菜单
            if key == 27:  # ESC键
                self.app.show_main_menu()
                return True

            # 传递到游戏组件
            if hasattr(self.game_widget, 'handle_key_down'):
                result = self.game_widget.handle_key_down(key, modifiers)
                if result:
                    return True

        return False

    def _on_keyboard_up(self, window, key, scancode):
        """处理键盘释放"""
        # 只在游戏界面处理键盘事件
        if self.app and self.app.screen_manager.current == 'game':
            # 检测Ctrl键释放
            if key in [305, 306]:  # 左Ctrl或右Ctrl
                self.ctrl_pressed = False
                print("Ctrl键释放")
                return True

            # 传递到游戏组件
            if hasattr(self.game_widget, 'handle_key_up'):
                result = self.game_widget.handle_key_up(key)
                if result:
                    return True

        return False

    def get_ctrl_state(self):
        """获取Ctrl键状态"""
        return self.ctrl_pressed


class MinesweeperApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.screen_manager = None
        self.game_screen_wrapper = None

    def build(self):
        self.title = '扫雷游戏 - 移动端优化版'

        # 创建屏幕管理器
        self.screen_manager = ScreenManager()

        # 创建各个屏幕
        main_menu_screen = Screen(name='main_menu')
        main_menu_widget = MainMenu()
        main_menu_widget.set_app(self)
        main_menu_screen.add_widget(main_menu_widget)

        difficulty_screen = Screen(name='difficulty')
        difficulty_widget = DifficultyScreen()
        difficulty_widget.set_app(self)
        difficulty_screen.add_widget(difficulty_widget)

        # 使用包装器创建游戏屏幕
        self.game_screen_wrapper = GameScreenWrapper(name='game')
        self.game_screen_wrapper.set_app(self)

        scores_screen = Screen(name='scores')
        scores_widget = ScoresScreen()
        scores_widget.set_app(self)
        scores_screen.add_widget(scores_widget)

        instructions_screen = Screen(name='instructions')
        instructions_widget = InstructionsScreen()
        instructions_widget.set_app(self)
        instructions_screen.add_widget(instructions_widget)

        # 添加所有屏幕
        self.screen_manager.add_widget(main_menu_screen)
        self.screen_manager.add_widget(difficulty_screen)
        self.screen_manager.add_widget(self.game_screen_wrapper)
        self.screen_manager.add_widget(scores_screen)
        self.screen_manager.add_widget(instructions_screen)

        return self.screen_manager

    def start_game(self, difficulty='普通', tutorial=False):
        """开始游戏"""
        if self.game_screen_wrapper:
            self.game_screen_wrapper.game_widget.start_new_game(difficulty, tutorial)
            self.screen_manager.current = 'game'

    def show_main_menu(self):
        """显示主菜单"""
        self.screen_manager.current = 'main_menu'

    def show_difficulty(self):
        """显示难度选择"""
        self.screen_manager.current = 'difficulty'

    def show_scores(self):
        """显示得分记录"""
        scores_screen = self.screen_manager.get_screen('scores')
        if scores_screen and scores_screen.children:
            scores_widget = scores_screen.children[0]
            if hasattr(scores_widget, 'refresh_scores'):
                scores_widget.refresh_scores()
        self.screen_manager.current = 'scores'

    def show_instructions(self):
        """显示游戏说明"""
        self.screen_manager.current = 'instructions'

    def get_ctrl_state(self):
        """获取Ctrl键状态"""
        if self.game_screen_wrapper:
            return self.game_screen_wrapper.get_ctrl_state()
        return False


if __name__ == '__main__':
    MinesweeperApp().run()