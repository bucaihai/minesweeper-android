from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.popup import Popup
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line, Ellipse, Triangle
from kivy.properties import ListProperty, StringProperty, NumericProperty, BooleanProperty
from kivy.metrics import dp, sp
from kivy.clock import Clock
from kivy.core.text import Label as CoreLabel
from kivy.core.window import Window
from kivy.core.audio import SoundLoader
import math
import random
import os
import datetime

# 导入字体管理器
from font_manager import DEFAULT_FONT


class ChineseLabel(Label):
    """支持中文的标签"""

    def __init__(self, **kwargs):
        kwargs.setdefault('font_name', DEFAULT_FONT)
        super().__init__(**kwargs)


class RoundedButton(Button):
    """圆角按钮"""
    background_color = ListProperty([0.27, 0.51, 0.71, 1])

    def __init__(self, **kwargs):
        kwargs.setdefault('font_name', DEFAULT_FONT)
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_down = ''
        self.bind(pos=self.update_canvas, size=self.update_canvas)
        self.update_canvas()

    def update_canvas(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self.background_color)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(10)])

            # 边框
            Color(1, 1, 1, 1)
            Line(rounded_rectangle=(self.pos[0], self.pos[1], self.size[0], self.size[1], dp(10)), width=1.2)


class HintIcon(Widget):
    """提示图标 - 卡通风格的灯泡图标"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        self.size = (dp(30), dp(30))
        self.bind(pos=self.update_canvas, size=self.update_canvas)

    def update_canvas(self, *args):
        self.canvas.clear()
        with self.canvas:
            # 灯泡主体 - 黄色
            Color(1, 1, 0.6, 1)  # 亮黄色
            Ellipse(pos=(self.pos[0] + dp(5), self.pos[1] + dp(5)),
                    size=(self.size[0] - dp(10), self.size[1] - dp(10)))

            # 灯泡高光
            Color(1, 1, 1, 0.8)
            Ellipse(pos=(self.pos[0] + dp(10), self.pos[1] + dp(15)),
                    size=(dp(5), dp(5)))

            # 灯泡底部 - 金属色
            Color(0.8, 0.8, 0.8, 1)
            Rectangle(pos=(self.pos[0] + dp(12), self.pos[1] + dp(2)),
                      size=(dp(6), dp(4)))

            # 灯泡光芒 - 放射线
            Color(1, 1, 0.3, 0.6)
            center_x = self.pos[0] + self.size[0] / 2
            center_y = self.pos[1] + self.size[1] / 2
            for i in range(8):
                angle = i * 45
                rad = math.radians(angle)
                end_x = center_x + math.cos(rad) * dp(15)
                end_y = center_y + math.sin(rad) * dp(15)
                Line(points=[center_x, center_y, end_x, end_y], width=dp(1.5))


class ColorExampleCell(Widget):
    """颜色示例格子"""

    def __init__(self, cell_type="blue", **kwargs):
        super().__init__(**kwargs)
        self.cell_type = cell_type
        self.size_hint = (None, None)
        self.size = (dp(20), dp(20))
        self.bind(pos=self.update_canvas, size=self.update_canvas)
        self.flash_animation = None

    def update_canvas(self, *args):
        self.canvas.clear()
        with self.canvas:
            if self.cell_type == "blue":
                # 蓝色高亮格子
                Color(0.8, 0.9, 1, 0.7)  # 浅蓝色半透明
                Rectangle(pos=self.pos, size=self.size)
                Color(0.2, 0.5, 1, 1)  # 蓝色边框
                Line(rectangle=(self.pos[0], self.pos[1], self.size[0], self.size[1]), width=1.5)
            else:  # yellow
                # 黄色闪烁格子
                flash_alpha = (math.sin(Clock.get_time() * 8) + 1) / 2 * 0.6 + 0.4
                Color(1, 1, 0, flash_alpha)  # 闪烁的黄色
                Rectangle(pos=self.pos, size=self.size)
                Color(1, 0.8, 0, 1)  # 黄色边框
                Line(rectangle=(self.pos[0], self.pos[1], self.size[0], self.size[1]), width=1.5)


class ScoreDetailsPopup(Popup):
    """得分详情弹窗"""

    def __init__(self, score_details, **kwargs):
        super().__init__(**kwargs)
        self.title = '得分详情'
        self.size_hint = (0.8, 0.8)
        self.auto_dismiss = True

        # 主布局
        main_layout = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(10))

        # 标题
        title_label = ChineseLabel(
            text='本局得分详情',
            font_size=sp(24),
            color=(0, 0, 0, 1),
            size_hint=(1, 0.1),
            bold=True
        )
        main_layout.add_widget(title_label)

        # 得分详情表格
        scroll_view = ScrollView(size_hint=(1, 0.8))
        details_layout = BoxLayout(orientation='vertical', size_hint=(1, None), spacing=dp(5))
        details_layout.bind(minimum_height=details_layout.setter('height'))

        # 表头
        header_layout = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(40))
        headers = ['ID', '得分项', '得分数', '得分时刻']
        for header in headers:
            header_label = ChineseLabel(
                text=header,
                font_size=sp(16),
                color=(0, 0, 0, 1),
                size_hint=(0.25, 1),
                bold=True
            )
            header_layout.add_widget(header_label)
        details_layout.add_widget(header_layout)

        # 得分项数据
        for i, detail in enumerate(score_details, 1):
            row_layout = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(35))

            id_label = ChineseLabel(
                text=str(i),
                font_size=sp(14),
                color=(0, 0, 0, 1),
                size_hint=(0.25, 1)
            )
            item_label = ChineseLabel(
                text=detail['item'],
                font_size=sp(14),
                color=(0, 0, 0, 1),
                size_hint=(0.25, 1)
            )
            score_label = ChineseLabel(
                text=str(detail['score']),
                font_size=sp(14),
                color=(0, 0.5, 0, 1),
                size_hint=(0.25, 1)
            )
            time_label = ChineseLabel(
                text=detail['time'],
                font_size=sp(12),
                color=(0, 0, 0, 1),
                size_hint=(0.25, 1)
            )

            row_layout.add_widget(id_label)
            row_layout.add_widget(item_label)
            row_layout.add_widget(score_label)
            row_layout.add_widget(time_label)
            details_layout.add_widget(row_layout)

        scroll_view.add_widget(details_layout)
        main_layout.add_widget(scroll_view)

        # 关闭按钮
        close_button = RoundedButton(
            text='关闭',
            font_size=sp(18),
            size_hint=(1, 0.1),
            on_press=self.dismiss
        )
        main_layout.add_widget(close_button)

        self.content = main_layout


class VictoryPopup(Popup):
    """游戏胜利结算弹窗"""

    def __init__(self, game_screen, **kwargs):
        super().__init__(**kwargs)
        self.game_screen = game_screen
        self.title = '游戏胜利！'
        self.size_hint = (0.7, 0.8)
        self.auto_dismiss = False

        # 主布局
        main_layout = BoxLayout(orientation='vertical', padding=dp(30), spacing=dp(20))

        # 胜利标题
        victory_label = ChineseLabel(
            text='🎉 恭喜获胜！ 🎉',
            font_size=sp(28),
            color=(0, 0.7, 0, 1),
            size_hint=(1, 0.15),
            bold=True
        )
        main_layout.add_widget(victory_label)

        # 胜利信息
        info_layout = BoxLayout(orientation='vertical', size_hint=(1, 0.5), spacing=dp(15))

        # 结算时间
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        time_label = ChineseLabel(
            text=f'结算时间: {current_time}',
            font_size=sp(18),
            color=(0, 0, 0, 1),
            size_hint=(1, 0.2)
        )
        info_layout.add_widget(time_label)

        # 总得分
        total_score = self.game_screen.game.current_score if self.game_screen.game else 0
        score_label = ChineseLabel(
            text=f'总得分: {total_score}',
            font_size=sp(22),
            color=(0, 0.5, 0, 1),
            size_hint=(1, 0.2),
            bold=True
        )
        info_layout.add_widget(score_label)

        # 排除地雷数
        mines_flagged = 0
        total_mines = 0
        if self.game_screen.game:
            total_mines = self.game_screen.game.MINES_COUNT
            for y in range(self.game_screen.game.GRID_HEIGHT):
                for x in range(self.game_screen.game.GRID_WIDTH):
                    if self.game_screen.game.grid[y][x]['is_mine'] and self.game_screen.game.flagged[y][x]:
                        mines_flagged += 1

        mines_label = ChineseLabel(
            text=f'排除地雷数: {mines_flagged}/{total_mines}',
            font_size=sp(18),
            color=(0, 0, 0, 1),
            size_hint=(1, 0.2)
        )
        info_layout.add_widget(mines_label)

        # 游戏时间
        game_time = self.game_screen.game.elapsed_time if self.game_screen.game else 0
        time_used_label = ChineseLabel(
            text=f'游戏用时: {game_time}秒',
            font_size=sp(18),
            color=(0, 0, 0, 1),
            size_hint=(1, 0.2)
        )
        info_layout.add_widget(time_used_label)

        main_layout.add_widget(info_layout)

        # 按钮布局
        button_layout = BoxLayout(orientation='horizontal', size_hint=(1, 0.2), spacing=dp(15))

        # 得分详情按钮
        details_button = RoundedButton(
            text='得分详情',
            font_size=sp(18),
            on_press=self.show_score_details
        )

        # 返回主菜单按钮
        menu_button = RoundedButton(
            text='返回主菜单',
            font_size=sp(18),
            on_press=self.return_to_menu
        )

        # 重新开始按钮
        restart_button = RoundedButton(
            text='重新开始',
            font_size=sp(18),
            on_press=self.restart_game
        )

        button_layout.add_widget(details_button)
        button_layout.add_widget(menu_button)
        button_layout.add_widget(restart_button)

        main_layout.add_widget(button_layout)

        self.content = main_layout

    def show_score_details(self, instance):
        """显示得分详情"""
        score_details = self.get_score_details()
        details_popup = ScoreDetailsPopup(score_details)
        details_popup.open()

    def get_score_details(self):
        """获取得分详情"""
        if not self.game_screen.game:
            return []

        score_details = []

        # 安全格子得分
        safe_cells = getattr(self.game_screen.game, 'safe_cells_revealed', 0)
        if safe_cells > 0:
            score_details.append({
                'item': '安全格子揭示',
                'score': safe_cells,
                'time': datetime.datetime.now().strftime("%H:%M:%S")
            })

        # 正确标记地雷得分
        correct_flags = getattr(self.game_screen.game, 'flags_correct', 0)
        if correct_flags > 0:
            score_details.append({
                'item': '正确标记地雷',
                'score': correct_flags * 5,
                'time': datetime.datetime.now().strftime("%H:%M:%S")
            })

        # 胜利奖励
        total_score = self.game_screen.game.current_score
        base_score = safe_cells + (correct_flags * 5)
        victory_bonus = total_score - base_score
        if victory_bonus > 0:
            # 分解胜利奖励为时间奖励和基础胜利奖励
            game_time = self.game_screen.game.elapsed_time
            time_bonus = max(0, 300 - game_time)
            base_victory = 100

            if time_bonus > 0:
                score_details.append({
                    'item': '时间奖励',
                    'score': time_bonus,
                    'time': datetime.datetime.now().strftime("%H:%M:%S")
                })

            if base_victory > 0:
                score_details.append({
                    'item': '胜利奖励',
                    'score': base_victory,
                    'time': datetime.datetime.now().strftime("%H:%M:%S")
                })

        return score_details

    def return_to_menu(self, instance):
        """返回主菜单"""
        self.dismiss()
        if self.game_screen.app:
            self.game_screen.app.show_main_menu()

    def restart_game(self, instance):
        """重新开始游戏"""
        self.dismiss()
        if self.game_screen.game:
            self.game_screen.restart_game(None)


class ResizableHintPopup(Popup):
    """可调整大小和移动的提示弹窗"""

    def __init__(self, hint_text, **kwargs):
        super().__init__(**kwargs)
        # 移除标题文字，使用图标代替
        self.title = ''
        self.size_hint = (0.7, 0.6)
        self.auto_dismiss = True
        self.min_width = dp(400)
        self.min_height = dp(300)
        self.max_width = Window.width * 0.9
        self.max_height = Window.height * 0.9

        # 拖拽状态
        self.dragging = False
        self.resizing = False
        self._drag_start_pos = None
        self._resize_start_pos = None
        self._start_size = None

        # 主内容容器
        main_layout = FloatLayout()

        # 标题栏 - 包含图标和拖拽区域
        title_layout = BoxLayout(orientation='horizontal', size_hint=(1, 0.1), padding=[dp(10), 0])

        # 提示图标
        hint_icon = HintIcon(size_hint=(None, None), size=(dp(30), dp(30)))

        # 标题文字
        title_label = ChineseLabel(
            text='游戏提示',
            font_size=sp(18),
            color=(1, 1, 1, 1),
            size_hint=(1, 1),
            bold=True
        )

        # 拖拽区域（占用剩余空间）
        drag_area = Widget(size_hint=(1, 1))
        drag_area.bind(on_touch_down=self.on_drag_area_touch_down)

        title_layout.add_widget(hint_icon)
        title_layout.add_widget(title_label)
        title_layout.add_widget(drag_area)

        # 内容区域
        content_layout = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))
        content_layout.size_hint = (1, 0.8)
        content_layout.pos_hint = {'x': 0, 'y': 0.1}  # 为标题栏留出空间

        # 提示内容
        self.hint_label = ChineseLabel(
            text=hint_text,
            font_size=sp(16),
            color=(0, 0, 0, 1),
            size_hint=(1, 0.7),
            text_size=(None, None),
            halign='left',
            valign='top'
        )
        self.hint_label.bind(texture_size=lambda lbl, ts: setattr(lbl, 'height', max(ts[1], dp(150))))

        # 颜色示例说明
        example_layout = BoxLayout(orientation='vertical', size_hint=(1, 0.2), spacing=dp(5))

        # 第一行：蓝色高亮格子示例 - 缩小间距
        blue_example_layout = BoxLayout(orientation='horizontal', size_hint=(1, 0.5), spacing=dp(5))  # 缩小间距
        blue_cell = ColorExampleCell(cell_type="blue")
        blue_label = ChineseLabel(
            text='蓝色高亮格子为安全位置',
            font_size=sp(14),
            color=(0, 0, 0, 1),
            size_hint=(1, 1),
            halign='left',
            valign='middle'
        )
        blue_example_layout.add_widget(blue_cell)
        blue_example_layout.add_widget(blue_label)

        # 第二行：黄色闪烁格子示例 - 缩小间距
        yellow_example_layout = BoxLayout(orientation='horizontal', size_hint=(1, 0.5), spacing=dp(5))  # 缩小间距
        yellow_cell = ColorExampleCell(cell_type="yellow")
        yellow_label = ChineseLabel(
            text='黄色闪烁格子为地雷位置',
            font_size=sp(14),
            color=(0, 0, 0, 1),
            size_hint=(1, 1),
            halign='left',
            valign='middle'
        )
        yellow_example_layout.add_widget(yellow_cell)
        yellow_example_layout.add_widget(yellow_label)

        example_layout.add_widget(blue_example_layout)
        example_layout.add_widget(yellow_example_layout)

        # 确定按钮
        button_layout = BoxLayout(orientation='horizontal', size_hint=(1, 0.1), spacing=dp(10))
        ok_button = RoundedButton(
            text='明白了',
            font_size=sp(18),
            size_hint=(0.5, 1),
            on_press=self.dismiss
        )
        button_layout.add_widget(Widget(size_hint=(0.25, 1)))  # 左边距
        button_layout.add_widget(ok_button)
        button_layout.add_widget(Widget(size_hint=(0.25, 1)))  # 右边距

        content_layout.add_widget(self.hint_label)
        content_layout.add_widget(example_layout)
        content_layout.add_widget(button_layout)

        # 添加可拖拽调整大小的边框
        self.setup_resize_handles(main_layout)

        main_layout.add_widget(title_layout)
        main_layout.add_widget(content_layout)
        self.content = main_layout

    def setup_resize_handles(self, parent_layout):
        """设置可拖拽调整大小的边框"""
        # 右下角拖拽手柄
        self.resize_handle = Widget(
            size_hint=(None, None),
            size=(dp(25), dp(25)),
            pos_hint={'right': 1, 'bottom': 1}
        )
        self.resize_handle.bind(on_touch_down=self.on_resize_handle_touch_down)

        with self.resize_handle.canvas:
            Color(0.3, 0.3, 0.3, 0.7)
            Rectangle(pos=self.resize_handle.pos, size=self.resize_handle.size)
            Color(0.1, 0.1, 0.1, 1)
            Line(rectangle=(self.resize_handle.pos[0], self.resize_handle.pos[1],
                            self.resize_handle.size[0], self.resize_handle.size[1]), width=1)
            # 绘制拖拽图标（对角线）
            Color(0.8, 0.8, 0.8, 1)
            Line(points=[
                self.resize_handle.pos[0] + dp(5), self.resize_handle.pos[1] + dp(5),
                self.resize_handle.pos[0] + dp(20), self.resize_handle.pos[1] + dp(20)
            ], width=2)
            Line(points=[
                self.resize_handle.pos[0] + dp(10), self.resize_handle.pos[1] + dp(5),
                self.resize_handle.pos[0] + dp(20), self.resize_handle.pos[1] + dp(15)
            ], width=2)
            Line(points=[
                self.resize_handle.pos[0] + dp(5), self.resize_handle.pos[1] + dp(10),
                self.resize_handle.pos[0] + dp(15), self.resize_handle.pos[1] + dp(20)
            ], width=2)

        parent_layout.add_widget(self.resize_handle)

    def on_drag_area_touch_down(self, instance, touch):
        """处理标题栏拖拽区域的触摸事件"""
        if instance.collide_point(*touch.pos):
            self.dragging = True
            self._drag_start_pos = touch.pos
            self._start_pos = (self.pos[0], self.pos[1])
            touch.grab(self)
            return True
        return False

    def on_resize_handle_touch_down(self, instance, touch):
        """处理拖拽手柄的触摸事件"""
        if instance.collide_point(*touch.pos):
            self.resizing = True
            self._resize_start_pos = touch.pos
            self._start_size = (self.width, self.height)
            self._start_pos = (self.pos[0], self.pos[1])
            touch.grab(self)
            return True
        return False

    def on_touch_move(self, touch):
        """处理触摸移动事件"""
        if self.dragging and touch.grab_current is self:
            # 计算新的位置
            dx = touch.x - self._drag_start_pos[0]
            dy = touch.y - self._drag_start_pos[1]

            new_x = self._start_pos[0] + dx
            new_y = self._start_pos[1] + dy

            # 限制在屏幕范围内
            new_x = max(0, min(Window.width - self.width, new_x))
            new_y = max(0, min(Window.height - self.height, new_y))

            self.pos = (new_x, new_y)
            return True

        elif self.resizing and touch.grab_current is self.resize_handle:
            # 计算新的尺寸
            dx = touch.x - self._resize_start_pos[0]
            dy = touch.y - self._resize_start_pos[1]

            new_width = max(self.min_width, min(self.max_width, self._start_size[0] + dx))
            new_height = max(self.min_height, min(self.max_height, self._start_size[1] - dy))  # 注意y轴方向

            self.size = (new_width, new_height)

            # 调整位置以防止超出屏幕
            if self.right > Window.width:
                self.x = Window.width - self.width
            if self.top > Window.height:
                self.y = Window.height - self.height

            return True

        return super().on_touch_move(touch)

    def on_touch_up(self, touch):
        """处理触摸释放事件"""
        if self.dragging and touch.grab_current is self:
            self.dragging = False
            self._drag_start_pos = None
            self._start_pos = None
            touch.ungrab(self)
            return True

        elif self.resizing and touch.grab_current is self.resize_handle:
            self.resizing = False
            self._resize_start_pos = None
            self._start_size = None
            self._start_pos = None
            touch.ungrab(self.resize_handle)
            return True

        return super().on_touch_up(touch)

    def on_size(self, instance, size):
        """当弹窗大小改变时更新内容"""
        if hasattr(self, 'hint_label'):
            # 更新文本区域的大小
            self.hint_label.text_size = (size[0] - dp(40), None)


class ExplosionEffect(Widget):
    """增强版爆炸效果"""

    def __init__(self, pos, size, **kwargs):
        super().__init__(**kwargs)
        self.pos = pos
        self.size = size
        self.particles = []
        self.shockwave_radius = 5
        self.shockwave_max_radius = min(size) * 2
        self.create_particles()
        Clock.schedule_interval(self.update_effect, 1 / 60.0)
        Clock.schedule_once(self.remove_self, 1.5)  # 1.5秒后移除

    def create_particles(self):
        """创建爆炸粒子和效果"""
        center_x = self.pos[0] + self.size[0] / 2
        center_y = self.pos[1] + self.size[1] / 2

        # 创建更多粒子
        for i in range(25):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3, 12)
            size = random.uniform(4, 10)
            life = random.uniform(0.8, 2.0)

            self.particles.append({
                'pos': [center_x, center_y],
                'velocity': [speed * math.cos(angle), speed * math.sin(angle)],
                'size': size,
                'life': life,
                'max_life': life,
                'color': random.choice([
                    (1, 0.8, 0, 1),  # 亮黄色
                    (1, 0.5, 0, 1),  # 橙色
                    (1, 0.2, 0, 1),  # 红色
                    (1, 1, 0.5, 1),  # 浅黄色
                    (0.8, 0.3, 0, 1)  # 深橙色
                ]),
                'type': 'particle'
            })

        # 创建烟雾粒子
        for i in range(15):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1, 4)
            size = random.uniform(8, 20)
            life = random.uniform(1.5, 3.0)

            self.particles.append({
                'pos': [center_x, center_y],
                'velocity': [speed * math.cos(angle), speed * math.sin(angle)],
                'size': size,
                'life': life,
                'max_life': life,
                'color': random.choice([
                    (0.3, 0.3, 0.3, 0.8),  # 深灰色烟雾
                    (0.5, 0.5, 0.5, 0.6),  # 灰色烟雾
                    (0.2, 0.2, 0.2, 0.7)  # 黑灰色烟雾
                ]),
                'type': 'smoke'
            })

    def update_effect(self, dt):
        """更新爆炸效果"""
        # 更新冲击波
        self.shockwave_radius += 15

        # 更新粒子
        for particle in self.particles[:]:
            particle['pos'][0] += particle['velocity'][0]
            particle['pos'][1] += particle['velocity'][1]
            particle['life'] -= dt

            # 烟雾粒子上升效果
            if particle['type'] == 'smoke':
                particle['velocity'][1] += 0.2
                # 烟雾扩散
                particle['size'] += 0.1
            else:
                # 火焰粒子重力效果
                particle['velocity'][1] -= 0.15
                # 火焰粒子变小
                particle['size'] = max(1, particle['size'] - 0.1)

            if particle['life'] <= 0:
                self.particles.remove(particle)

        self.draw_effect()

    def draw_effect(self):
        """绘制爆炸效果"""
        self.canvas.clear()
        center_x = self.pos[0] + self.size[0] / 2
        center_y = self.pos[1] + self.size[1] / 2

        with self.canvas:
            # 绘制冲击波
            if self.shockwave_radius < self.shockwave_max_radius:
                alpha = 1 - (self.shockwave_radius / self.shockwave_max_radius)
                Color(1, 0.8, 0, alpha * 0.3)
                Line(
                    circle=(center_x, center_y, self.shockwave_radius),
                    width=2
                )

            # 绘制粒子
            for particle in self.particles:
                if particle['life'] > 0:
                    alpha = particle['life'] / particle['max_life']
                    color = list(particle['color'])
                    color[3] *= alpha  # 根据生命周期调整透明度

                    Color(*color)
                    Ellipse(
                        pos=(particle['pos'][0] - particle['size'] / 2,
                             particle['pos'][1] - particle['size'] / 2),
                        size=(particle['size'], particle['size'])
                    )

    def remove_self(self, dt):
        """移除自身"""
        if self.parent:
            self.parent.remove_widget(self)


class GameCell(Widget):
    """游戏格子"""
    is_revealed = BooleanProperty(False)
    is_flagged = BooleanProperty(False)
    is_mine = BooleanProperty(False)
    adjacent_mines = NumericProperty(0)
    cell_color = ListProperty([0.47, 0.47, 0.47, 1])
    is_exploded = BooleanProperty(False)
    is_hint_cell = BooleanProperty(False)  # 是否为提示格子
    is_mine_hint = BooleanProperty(False)  # 是否为地雷提示格子（闪烁标记）

    def __init__(self, x, y, on_press=None, **kwargs):
        super().__init__(**kwargs)
        self.grid_x = x
        self.grid_y = y
        self.on_press_callback = on_press
        self.flash_animation = None
        self.bind(pos=self.update_canvas, size=self.update_canvas)
        self.update_canvas()

    def update_canvas(self, *args):
        self.canvas.clear()
        with self.canvas:
            # 格子背景
            if self.is_revealed:
                if self.is_exploded:
                    # 爆炸格子有红色闪烁效果
                    flash_value = (math.sin(Clock.get_time() * 10) + 1) / 2
                    Color(1, 0.3 + flash_value * 0.2, 0.3, 0.6)
                else:
                    Color(1, 1, 1, 1)  # 白色
            elif self.is_mine_hint:
                # 地雷提示格子 - 黄色闪烁效果
                flash_alpha = (math.sin(Clock.get_time() * 8) + 1) / 2 * 0.6 + 0.4
                Color(1, 1, 0, flash_alpha)  # 闪烁的黄色
            elif self.is_hint_cell:
                # 提示格子 - 高亮显示
                Color(0.8, 0.9, 1, 0.7)  # 浅蓝色半透明
            else:
                Color(*self.cell_color)  # 暗灰色

            Rectangle(pos=self.pos, size=self.size)

            # 格子边框
            if self.is_mine_hint:
                Color(1, 0.8, 0, 1)  # 黄色边框
                Line(rectangle=(self.pos[0], self.pos[1], self.size[0], self.size[1]), width=2)
            elif self.is_hint_cell:
                Color(0.2, 0.5, 1, 1)  # 蓝色边框
                Line(rectangle=(self.pos[0], self.pos[1], self.size[0], self.size[1]), width=2)
            else:
                Color(0, 0, 0, 1)
                Line(rectangle=(self.pos[0], self.pos[1], self.size[0], self.size[1]), width=1)

            # 如果已揭示且不是地雷，显示数字
            if self.is_revealed and not self.is_mine and self.adjacent_mines > 0:
                self.draw_number()

            # 如果是地雷，绘制地雷
            elif self.is_revealed and self.is_mine:
                self.draw_realistic_mine()

            # 如果被标记，绘制旗子
            elif self.is_flagged:
                self.draw_flag()

            # 如果是地雷提示格子且未揭示，绘制闪烁标记
            elif self.is_mine_hint and not self.is_revealed:
                self.draw_mine_hint()

    def draw_number(self):
        """绘制数字"""
        from game_fixed import NUMBER_COLORS

        color = NUMBER_COLORS.get(self.adjacent_mines, (0, 0, 0, 1))

        with self.canvas:
            Color(*color)
            # 根据格子大小动态调整字体大小
            font_size = max(12, min(self.size[0] * 0.6, 24))
            text_label = CoreLabel(text=str(self.adjacent_mines), font_size=font_size)
            text_label.refresh()
            text_texture = text_label.texture

            if text_texture:
                text_pos = (
                    self.pos[0] + self.size[0] / 2 - text_texture.width / 2,
                    self.pos[1] + self.size[1] / 2 - text_texture.height / 2
                )
                Rectangle(texture=text_texture, pos=text_pos, size=text_texture.size)

    def draw_realistic_mine(self):
        """绘制更真实的地雷"""
        center_x = self.pos[0] + self.size[0] / 2
        center_y = self.pos[1] + self.size[1] / 2
        mine_radius = min(self.size) * 0.3

        with self.canvas:
            # 地雷主体 - 金属灰色渐变
            # 外层深灰色
            Color(0.3, 0.3, 0.3, 1)
            Ellipse(pos=(center_x - mine_radius, center_y - mine_radius),
                    size=(mine_radius * 2, mine_radius * 2))

            # 中层灰色
            Color(0.4, 0.4, 0.4, 1)
            inner_radius = mine_radius * 0.8
            Ellipse(pos=(center_x - inner_radius, center_y - inner_radius),
                    size=(inner_radius * 2, inner_radius * 2))

            # 内层浅灰色
            Color(0.5, 0.5, 0.5, 1)
            core_radius = mine_radius * 0.5
            Ellipse(pos=(center_x - core_radius, center_y - core_radius),
                    size=(core_radius * 2, core_radius * 2))

            # 地雷顶部压力板 - 红色圆形
            Color(0.8, 0.1, 0.1, 1)
            pressure_radius = mine_radius * 0.3
            Ellipse(pos=(center_x - pressure_radius, center_y + mine_radius * 0.4 - pressure_radius),
                    size=(pressure_radius * 2, pressure_radius * 2))

            # 压力板高光
            Color(1, 0.3, 0.3, 0.6)
            highlight_radius = pressure_radius * 0.5
            Ellipse(pos=(center_x - highlight_radius, center_y + mine_radius * 0.45 - highlight_radius),
                    size=(highlight_radius * 2, highlight_radius * 2))

            # 地雷刺 - 更加立体的三角形刺
            Color(0.6, 0.6, 0.6, 1)
            spike_length = mine_radius * 0.9
            spike_width = mine_radius * 0.25

            # 绘制8个方向的刺
            for angle in range(0, 360, 45):
                rad_angle = math.radians(angle)
                spike_x = center_x + (mine_radius + spike_length * 0.3) * math.cos(rad_angle)
                spike_y = center_y + (mine_radius + spike_length * 0.3) * math.sin(rad_angle)

                # 主刺
                points = [
                    spike_x, spike_y,
                    spike_x + spike_length * math.cos(rad_angle),
                    spike_y + spike_length * math.sin(rad_angle),
                    spike_x + spike_width * math.cos(rad_angle + math.pi / 2),
                    spike_y + spike_width * math.sin(rad_angle + math.pi / 2)
                ]
                Triangle(points=points)

                # 刺的阴影效果
                Color(0.4, 0.4, 0.4, 0.7)
                shadow_points = [
                    spike_x + spike_length * math.cos(rad_angle),
                    spike_y + spike_length * math.sin(rad_angle),
                    spike_x + spike_width * math.cos(rad_angle + math.pi / 2),
                    spike_y + spike_width * math.sin(rad_angle + math.pi / 2),
                    spike_x + spike_width * math.cos(rad_angle - math.pi / 2),
                    spike_y + spike_width * math.sin(rad_angle - math.pi / 2)
                ]
                Triangle(points=shadow_points)

                Color(0.6, 0.6, 0.6, 1)  # 恢复颜色

    def draw_flag(self):
        """绘制旗子"""
        center_x = self.pos[0] + self.size[0] / 2
        center_y = self.pos[1] + self.size[1] / 2
        flag_size = min(self.size) * 0.6

        with self.canvas:
            # 旗杆 - 棕色
            Color(0.55, 0.27, 0.07, 1)
            Line(points=[center_x, self.pos[1] + self.size[1] * 0.2,
                         center_x, self.pos[1] + self.size[1] * 0.8], width=2)

            # 旗面 - 红色渐变
            Color(1, 0, 0, 1)
            Triangle(points=[
                center_x, self.pos[1] + self.size[1] * 0.8,
                center_x, self.pos[1] + self.size[1] * 0.5,
                          center_x - flag_size * 0.6, self.pos[1] + self.size[1] * 0.65
            ])

            # 旗面条纹
            Color(1, 1, 1, 1)
            Line(points=[
                center_x, self.pos[1] + self.size[1] * 0.75,
                          center_x - flag_size * 0.4, self.pos[1] + self.size[1] * 0.68
            ], width=1)
            Line(points=[
                center_x, self.pos[1] + self.size[1] * 0.7,
                          center_x - flag_size * 0.3, self.pos[1] + self.size[1] * 0.66
            ], width=1)
            Line(points=[
                center_x, self.pos[1] + self.size[1] * 0.65,
                          center_x - flag_size * 0.2, self.pos[1] + self.size[1] * 0.64
            ], width=1)

    def draw_mine_hint(self):
        """绘制地雷提示标记"""
        center_x = self.pos[0] + self.size[0] / 2
        center_y = self.pos[1] + self.size[1] / 2
        hint_size = min(self.size) * 0.4

        with self.canvas:
            # 闪烁的黄色感叹号
            flash_alpha = (math.sin(Clock.get_time() * 8) + 1) / 2
            Color(1, 1, 0, flash_alpha)

            # 绘制感叹号
            dot_radius = hint_size * 0.15
            line_height = hint_size * 0.5

            # 上方的点
            Ellipse(pos=(center_x - dot_radius, center_y + line_height * 0.3 - dot_radius),
                    size=(dot_radius * 2, dot_radius * 2))

            # 下方的竖线
            Rectangle(pos=(center_x - dot_radius * 0.5, center_y - line_height * 0.5),
                      size=(dot_radius, line_height * 0.7))

    def trigger_explosion(self):
        """触发爆炸效果"""
        self.is_exploded = True
        self.update_canvas()

        # 创建爆炸效果
        explosion = ExplosionEffect(self.pos, self.size)
        if self.parent and hasattr(self.parent, 'parent'):
            self.parent.parent.add_widget(explosion)

    def set_hint(self, is_hint):
        """设置提示状态"""
        self.is_hint_cell = is_hint
        self.update_canvas()

    def set_mine_hint(self, is_mine_hint):
        """设置地雷提示状态"""
        self.is_mine_hint = is_mine_hint
        self.update_canvas()


class CenteredGridLayout(FloatLayout):
    """居中网格布局 - 支持真正的缩放"""

    def __init__(self, game_screen, **kwargs):
        super().__init__(**kwargs)
        self.game_screen = game_screen
        self.grid_layout = None
        self.cells = []
        self.base_cell_size = 30  # 基础格子大小
        self.current_cell_size = self.base_cell_size  # 当前格子大小
        self.bind(pos=self.on_layout_change, size=self.on_layout_change)

    def on_layout_change(self, *args):
        """当布局改变时重新居中网格"""
        if self.grid_layout and self.game_screen.game:
            self.center_grid()

    def create_grid(self, game):
        """创建居中网格"""
        self.clear_widgets()
        self.cells = []

        # 创建网格布局
        self.grid_layout = GridLayout(
            cols=game.GRID_WIDTH,
            rows=game.GRID_HEIGHT,
            spacing=1,
            size_hint=(None, None)
        )

        # 创建所有格子
        for y in range(game.GRID_HEIGHT):
            for x in range(game.GRID_WIDTH):
                cell = GameCell(
                    x, y,
                    on_press=self.game_screen.on_cell_press,
                    size_hint=(None, None)
                )
                self.cells.append(cell)
                self.grid_layout.add_widget(cell)

        self.add_widget(self.grid_layout)
        Clock.schedule_once(self.center_grid, 0.1)

    def set_cell_size(self, cell_size):
        """设置格子大小"""
        self.current_cell_size = cell_size
        self.center_grid()

    def center_grid(self, dt=None):
        """居中网格 - 修复：确保网格在屏幕正中心"""
        if not self.grid_layout or not self.game_screen.game:
            return

        # 设置格子大小
        for cell in self.cells:
            cell.size = (self.current_cell_size, self.current_cell_size)

        # 计算网格总大小（包括间距）
        grid_width = self.game_screen.game.GRID_WIDTH * self.current_cell_size + (self.game_screen.game.GRID_WIDTH - 1)
        grid_height = self.game_screen.game.GRID_HEIGHT * self.current_cell_size + (
                self.game_screen.game.GRID_HEIGHT - 1)

        # 修复：确保网格在容器正中心，而不是偏底部
        # 计算可用高度（减去顶部信息栏和底部按钮区域）
        top_area_height = self.game_screen.height * 0.15  # 顶部信息栏高度
        bottom_area_height = self.game_screen.height * 0.13  # 底部按钮区域高度
        available_height = self.game_screen.height - top_area_height - bottom_area_height

        # 计算垂直居中位置
        center_y = (available_height - grid_height) / 2 + bottom_area_height

        # 居中网格 - 修复：使用正确的垂直位置计算
        self.grid_layout.size = (grid_width, grid_height)
        self.grid_layout.pos = (
            (self.width - grid_width) / 2 + self.game_screen.input_handler.view_offset_x,
            center_y + self.game_screen.input_handler.view_offset_y  # 使用计算出的垂直居中位置
        )

        self.game_screen.cell_size = self.current_cell_size

    def clear_hints(self):
        """清除所有提示"""
        for cell in self.cells:
            cell.set_hint(False)
            cell.set_mine_hint(False)

    def set_hint_cells(self, safe_cells, mine_cells):
        """设置提示格子"""
        self.clear_hints()
        # 只显示前2个安全位置
        for x, y in safe_cells[:2]:
            for cell in self.cells:
                if cell.grid_x == x and cell.grid_y == y:
                    cell.set_hint(True)
                    break
        # 只显示前2个地雷位置
        for x, y in mine_cells[:2]:
            for cell in self.cells:
                if cell.grid_x == x and cell.grid_y == y:
                    cell.set_mine_hint(True)
                    break


class SoundManager:
    """增强版音效管理器"""

    def __init__(self):
        self.sounds = {}
        self.sound_volume = 0.8
        self.load_sounds()

    def load_sounds(self):
        """加载音效"""
        try:
            # 尝试加载爆炸音效
            sound_files = {
                'explosion': 'sounds/explosion.wav',
                'click': 'sounds/click.wav',
                'flag': 'sounds/flag.wav',
                'win': 'sounds/win.wav',
                'hint': 'sounds/hint.wav'
            }

            for sound_name, sound_file in sound_files.items():
                # 首先检查文件是否存在
                if os.path.exists(sound_file):
                    sound = SoundLoader.load(sound_file)
                    if sound:
                        self.sounds[sound_name] = sound
                        print(f"成功加载音效: {sound_name}")
                    else:
                        print(f"警告: 无法加载音效文件 {sound_file}")
                else:
                    # 如果文件不存在，打印提示但不报错
                    print(f"提示: 音效文件 {sound_file} 不存在，将使用默认提示")

        except Exception as e:
            print(f"加载音效时出错: {e}")

    def play_sound(self, sound_name):
        """播放指定音效"""
        if sound_name in self.sounds:
            sound = self.sounds[sound_name]
            sound.volume = self.sound_volume
            sound.play()
            return True
        else:
            # 如果音效不存在，在控制台输出提示
            print(f"音效提示: {sound_name}")
            return False

    def play_explosion(self):
        """播放爆炸音效"""
        return self.play_sound('explosion')

    def play_click(self):
        """播放点击音效"""
        return self.play_sound('click')

    def play_flag(self):
        """播放标记音效"""
        return self.play_sound('flag')

    def play_win(self):
        """播放胜利音效"""
        return self.play_sound('win')

    def play_hint(self):
        """播放提示音效"""
        return self.play_sound('hint')


class InputHandler:
    """处理鼠标和键盘输入"""

    def __init__(self, game_screen):
        self.game_screen = game_screen
        self.game = None
        self.zoom_factor = 1.0
        self.min_zoom = 0.5  # 最小缩放比例
        self.max_zoom = 3.0  # 最大缩放比例
        self.view_offset_x = 0
        self.view_offset_y = 0
        self.is_ctrl_pressed = False

        # 绑定全局事件
        Window.bind(on_key_down=self._on_keyboard_down)
        Window.bind(on_key_up=self._on_keyboard_up)

    def _on_keyboard_down(self, window, key, scancode, codepoint, modifiers):
        """处理键盘按下事件"""
        # 检测Ctrl键
        if key in [305, 306]:  # 左Ctrl或右Ctrl
            self.is_ctrl_pressed = True
            return True
        return False

    def _on_keyboard_up(self, window, key, scancode):
        """处理键盘释放事件"""
        # 检测Ctrl键释放
        if key in [305, 306]:  # 左Ctrl或右Ctrl
            self.is_ctrl_pressed = False
            return True
        return False

    def set_game(self, game):
        """设置游戏实例"""
        self.game = game

    def handle_key_down(self, key, modifiers, ctrl_pressed):
        """处理键盘按下"""
        self.is_ctrl_pressed = ctrl_pressed

        # 快捷键处理
        if key == 61 and ctrl_pressed:  # Ctrl + = 放大
            self.zoom_in()
            return True
        elif key == 45 and ctrl_pressed:  # Ctrl + - 缩小
            self.zoom_out()
            return True
        elif key == 48 and ctrl_pressed:  # Ctrl + 0 重置缩放
            self.reset_zoom()
            return True

        # WASD移动视图 (只在放大时允许移动)
        if self.zoom_factor > 1.0 and self.game:
            move_speed = 20 * self.zoom_factor

            if key in [97, 276]:  # A 或 左箭头 - 向左移动
                self.view_offset_x += move_speed
                self.clamp_view_offset()
                self.game_screen.update_grid_position()
                return True
            elif key in [100, 275]:  # D 或 右箭头 - 向右移动
                self.view_offset_x -= move_speed
                self.clamp_view_offset()
                self.game_screen.update_grid_position()
                return True
            elif key in [119, 273]:  # W 或 上箭头 - 向上移动
                self.view_offset_y -= move_speed
                self.clamp_view_offset()
                self.game_screen.update_grid_position()
                return True
            elif key in [115, 274]:  # S 或 下箭头 - 向下移动
                self.view_offset_y += move_speed
                self.clamp_view_offset()
                self.game_screen.update_grid_position()
                return True

        return False

    def handle_key_up(self, key):
        """处理键盘释放"""
        if key in [305, 306]:  # 左Ctrl或右Ctrl
            self.is_ctrl_pressed = False
        return False

    def zoom_in(self):
        """放大 - 真正增大格子大小"""
        old_zoom = self.zoom_factor
        new_zoom = min(self.max_zoom, self.zoom_factor * 1.2)

        if new_zoom != old_zoom:
            self.zoom_factor = new_zoom
            self.update_cell_size()
            self.clamp_view_offset()
            self.game_screen.update_grid_position()
            print(f"放大到: {self.zoom_factor:.1f}x, 格子大小: {self.game_screen.cell_size}px")

    def zoom_out(self):
        """缩小 - 真正减小格子大小"""
        old_zoom = self.zoom_factor
        new_zoom = max(self.min_zoom, self.zoom_factor / 1.2)

        if new_zoom != old_zoom:
            self.zoom_factor = new_zoom
            self.update_cell_size()
            self.clamp_view_offset()
            self.game_screen.update_grid_position()
            print(f"缩小到: {self.zoom_factor:.1f}x, 格子大小: {self.game_screen.cell_size}px")

    def reset_zoom(self):
        """重置缩放"""
        if self.zoom_factor != 1.0:
            self.zoom_factor = 1.0
            self.view_offset_x = 0
            self.view_offset_y = 0
            self.update_cell_size()
            self.game_screen.update_grid_position()
            print("重置缩放")

    def update_cell_size(self):
        """根据缩放因子更新格子大小"""
        if self.game_screen.centered_layout:
            base_size = 30  # 基础格子大小
            new_cell_size = base_size * self.zoom_factor
            # 限制最小和最大格子大小
            new_cell_size = max(15, min(90, new_cell_size))
            self.game_screen.centered_layout.set_cell_size(new_cell_size)

    def clamp_view_offset(self):
        """限制视图移动范围 - 改进版本，防止底部被遮挡"""
        if not self.game:
            return

        # 计算网格在屏幕上的实际大小
        grid_width = self.game.GRID_WIDTH * self.game_screen.cell_size + (self.game.GRID_WIDTH - 1)
        grid_height = self.game.GRID_HEIGHT * self.game_screen.cell_size + (self.game.GRID_HEIGHT - 1)

        # 计算游戏容器可用高度（减去顶部信息栏和底部按钮区域的高度）
        top_area_height = self.game_screen.height * 0.15  # 顶部信息栏高度
        bottom_area_height = self.game_screen.height * 0.13  # 底部按钮区域高度
        available_height = self.game_screen.height - top_area_height - bottom_area_height

        max_offset_x = max(0, (grid_width - self.game_screen.game_container.width) / 2)
        max_offset_y = max(0, (grid_height - available_height) / 2)  # 使用可用高度计算

        self.view_offset_x = max(-max_offset_x, min(max_offset_x, self.view_offset_x))
        self.view_offset_y = max(-max_offset_y, min(max_offset_y, self.view_offset_y))

    def handle_mouse_click(self, x, y, button, is_press=True):
        """处理鼠标点击"""
        if not self.game or self.game.game_over:
            return False

        # 转换到网格坐标
        grid_x, grid_y = self.screen_to_grid(x, y)

        if 0 <= grid_x < self.game.GRID_WIDTH and 0 <= grid_y < self.game.GRID_HEIGHT:
            if button == 'left' and is_press:
                # 播放点击音效
                self.game_screen.sound_manager.play_click()
                # 左键点击 - 揭示格子
                self.game.reveal_cell(grid_x, grid_y)
                self.game_screen.update_grid_display()
                self.game_screen.update_mines_label()
                self.game_screen.update_score_label()
                return True
            elif button == 'right' and is_press:
                # 播放标记音效
                self.game_screen.sound_manager.play_flag()
                # 右键点击 - 标记格子
                self.game.toggle_flag(grid_x, grid_y)
                self.game_screen.update_grid_display()
                self.game_screen.update_mines_label()
                self.game_screen.update_score_label()
                return True

        return False

    def handle_mouse_scroll(self, x, y, scroll_y, ctrl_pressed):
        """处理鼠标滚轮 - 真正的网格缩放"""
        if ctrl_pressed:
            # Ctrl+滚轮缩放 - 真正改变格子大小
            if scroll_y > 0:  # 滚轮向上 - 放大
                self.zoom_in()
            else:  # 滚轮向下 - 缩小
                self.zoom_out()
            return True

        return False

    def screen_to_grid(self, x, y):
        """将屏幕坐标转换为网格坐标"""
        try:
            if not self.game:
                return -1, -1

            # 获取居中网格布局
            centered_layout = self.game_screen.centered_layout
            if not centered_layout or not centered_layout.grid_layout:
                return -1, -1

            # 获取网格布局的实际位置和大小
            grid_x = centered_layout.grid_layout.x
            grid_y = centered_layout.grid_layout.y
            grid_width = centered_layout.grid_layout.width
            grid_height = centered_layout.grid_layout.height

            # 计算相对于网格布局的坐标
            relative_x = x - grid_x
            relative_y = y - grid_y

            # 计算网格坐标
            grid_x_index = int(relative_x / (self.game_screen.cell_size + 1))  # +1 是间距

            # Y坐标需要翻转，因为屏幕坐标原点在左下角，网格坐标原点在左上角
            grid_y_index = self.game.GRID_HEIGHT - 1 - int(relative_y / (self.game_screen.cell_size + 1))

            return grid_x_index, grid_y_index
        except Exception as e:
            print(f"坐标转换错误: {e}")
            return -1, -1


class GameScreen(BoxLayout):
    """游戏界面"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = None
        self.orientation = 'vertical'
        self.padding = dp(10)
        self.spacing = dp(5)

        # 设置背景颜色
        with self.canvas.before:
            Color(0.2, 0.2, 0.3, 1)
            self.rect = Rectangle(pos=self.pos, size=self.size)

        self.bind(pos=self.update_rect, size=self.update_rect)

        self.game = None
        self.cells = []
        self.input_handler = InputHandler(self)
        self.time_update_event = None
        self.cell_size = 30  # 默认格子大小
        self.centered_layout = None
        self.sound_manager = SoundManager()
        self.tutorial_mode = False  # 是否为教程模式
        self.victory_popup = None  # 胜利弹窗
        self.touch_mode = 'reveal'  # 触屏模式：reveal或flag
        self.is_portrait = Window.width < Window.height  # 判断是否为竖屏

        # 确保能接收键盘事件
        self.focus = True

        self.setup_ui()

        # 监听窗口大小变化
        Window.bind(on_resize=self.on_window_resize)

    def on_window_resize(self, window, width, height):
        """窗口大小变化时重新布局"""
        self.is_portrait = width < height
        # 修复：直接调用 setup_ui 而不是 setup_ui_layout
        self.setup_ui()

    def set_app(self, app):
        """设置应用实例"""
        self.app = app

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def setup_ui(self):
        """设置UI布局"""
        self.clear_widgets()

        # 顶部信息栏 - 根据横竖屏调整布局
        if self.is_portrait:
            # 竖屏：信息垂直排列
            info_layout = BoxLayout(orientation='vertical', size_hint=(1, 0.15), spacing=dp(5))

            # 第一行：地雷和时间
            row1 = BoxLayout(orientation='horizontal', size_hint=(1, 0.5))
            self.mines_label = ChineseLabel(
                text='地雷: 0',
                font_size=sp(16),
                color=(1, 1, 1, 1),
                size_hint=(0.5, 1)
            )
            self.time_label = ChineseLabel(
                text='时间: 0秒',
                font_size=sp(16),
                color=(1, 1, 1, 1),
                size_hint=(0.5, 1)
            )
            row1.add_widget(self.mines_label)
            row1.add_widget(self.time_label)

            # 第二行：得分和缩放信息
            row2 = BoxLayout(orientation='horizontal', size_hint=(1, 0.5))
            self.score_label = ChineseLabel(
                text='得分: 0',
                font_size=sp(16),
                color=(0, 1, 0, 1),
                size_hint=(0.5, 1)
            )
            zoom_info_layout = BoxLayout(orientation='horizontal', size_hint=(0.5, 1))
            self.zoom_label = ChineseLabel(
                text='100%',
                font_size=sp(14),
                color=(1, 1, 1, 0.8),
                size_hint=(0.5, 1)
            )
            self.cell_size_label = ChineseLabel(
                text='30px',
                font_size=sp(14),
                color=(1, 1, 1, 0.8),
                size_hint=(0.5, 1)
            )
            zoom_info_layout.add_widget(self.zoom_label)
            zoom_info_layout.add_widget(self.cell_size_label)
            row2.add_widget(self.score_label)
            row2.add_widget(zoom_info_layout)

            info_layout.add_widget(row1)
            info_layout.add_widget(row2)
        else:
            # 横屏：信息水平排列
            info_layout = BoxLayout(orientation='horizontal', size_hint=(1, 0.08), spacing=dp(10))

            self.mines_label = ChineseLabel(
                text='地雷: 0',
                font_size=sp(18),
                color=(1, 1, 1, 1),
                size_hint=(0.2, 1)
            )
            self.time_label = ChineseLabel(
                text='时间: 0秒',
                font_size=sp(18),
                color=(1, 1, 1, 1),
                size_hint=(0.2, 1)
            )
            self.score_label = ChineseLabel(
                text='得分: 0',
                font_size=sp(18),
                color=(0, 1, 0, 1),
                size_hint=(0.2, 1)
            )
            self.zoom_label = ChineseLabel(
                text='缩放: 100%',
                font_size=sp(16),
                color=(1, 1, 1, 0.8),
                size_hint=(0.2, 1)
            )
            self.cell_size_label = ChineseLabel(
                text='格子: 30px',
                font_size=sp(16),
                color=(1, 1, 1, 0.8),
                size_hint=(0.2, 1)
            )

            info_layout.add_widget(self.mines_label)
            info_layout.add_widget(self.time_label)
            info_layout.add_widget(self.score_label)
            info_layout.add_widget(self.zoom_label)
            info_layout.add_widget(self.cell_size_label)

        self.add_widget(info_layout)

        # 游戏区域容器 - 修复：增加游戏区域高度比例，确保网格有足够空间居中
        self.game_container = FloatLayout(size_hint=(1, 0.72 if self.is_portrait else 0.82))
        self.add_widget(self.game_container)

        # 底部按钮和提示
        bottom_layout = BoxLayout(
            orientation='vertical' if self.is_portrait else 'horizontal',
            size_hint=(1, 0.13 if self.is_portrait else 0.1),
            spacing=dp(5)
        )

        # 操作模式切换（仅竖屏显示）
        if self.is_portrait:
            mode_layout = BoxLayout(orientation='horizontal', size_hint=(1, 0.4), spacing=dp(10))

            # 模式切换按钮
            self.mode_button = RoundedButton(
                text='探索模式',
                font_size=sp(16),
                size_hint=(0.6, 1),
                on_press=self.toggle_touch_mode
            )

            # 模式说明
            mode_label = ChineseLabel(
                text='点击切换操作模式',
                font_size=sp(12),
                color=(1, 1, 1, 0.8),
                size_hint=(0.4, 1)
            )

            mode_layout.add_widget(self.mode_button)
            mode_layout.add_widget(mode_label)
            bottom_layout.add_widget(mode_layout)

        # 提示信息
        if self.is_portrait:
            hint_text = '提示: 点击格子探索，长按标记 | 双指缩放'
        else:
            hint_text = '提示: Ctrl+ +/- 缩放 | Ctrl+0 重置 | WASD移动'

        hint_label = ChineseLabel(
            text=hint_text,
            font_size=sp(12),
            color=(1, 1, 1, 0.6),
            size_hint=(1, 0.3 if self.is_portrait else 0.3)
        )
        bottom_layout.add_widget(hint_label)

        # 按钮布局
        button_layout = BoxLayout(
            orientation='horizontal',
            size_hint=(1, 0.3 if self.is_portrait else 0.7),
            spacing=dp(10)
        )

        # 教程模式下显示提示按钮
        self.hint_button = RoundedButton(
            text='游戏提示',
            font_size=sp(16),
            on_press=self.show_hint
        )
        self.hint_button.opacity = 0  # 默认隐藏

        exit_btn = RoundedButton(
            text='退出',
            font_size=sp(16),
            on_press=self.exit_game
        )
        restart_btn = RoundedButton(
            text='重新开始',
            font_size=sp(16),
            on_press=self.restart_game
        )

        button_layout.add_widget(self.hint_button)
        button_layout.add_widget(exit_btn)
        button_layout.add_widget(restart_btn)
        bottom_layout.add_widget(button_layout)

        self.add_widget(bottom_layout)

    def toggle_touch_mode(self, instance):
        """切换触屏操作模式"""
        if self.touch_mode == 'reveal':
            self.touch_mode = 'flag'
            self.mode_button.text = '标记模式'
            self.mode_button.background_color = [0.8, 0.2, 0.2, 1]  # 红色
        else:
            self.touch_mode = 'reveal'
            self.mode_button.text = '探索模式'
            self.mode_button.background_color = [0.27, 0.51, 0.71, 1]  # 蓝色

    def start_new_game(self, difficulty, tutorial=False):
        """开始新游戏"""
        try:
            from game_fixed import MinesweeperGame

            # 清除之前的游戏
            self.game_container.clear_widgets()
            self.cells = []

            # 取消之前的定时器
            if self.time_update_event:
                self.time_update_event.cancel()

            # 关闭之前的胜利弹窗
            if self.victory_popup:
                self.victory_popup.dismiss()
                self.victory_popup = None

            # 创建游戏逻辑实例
            self.game = MinesweeperGame()
            self.input_handler.set_game(self.game)

            self.game.set_difficulty(difficulty)
            if tutorial:
                self.game.tutorial_mode = True
                self.tutorial_mode = True
                # 显示提示按钮
                self.hint_button.opacity = 1
            else:
                self.tutorial_mode = False
                self.hint_button.opacity = 0

            # 重置缩放和偏移
            self.input_handler.zoom_factor = 1.0
            self.input_handler.view_offset_x = 0
            self.input_handler.view_offset_y = 0

            # 重置触屏模式
            self.touch_mode = 'reveal'
            if hasattr(self, 'mode_button'):
                self.mode_button.text = '探索模式'
                self.mode_button.background_color = [0.27, 0.51, 0.71, 1]

            # 创建居中网格
            self.create_centered_grid()

            # 初始更新
            self.update_mines_label()
            self.update_time_label()
            self.update_score_label()
            self.update_zoom_display()

            # 启动定时器
            self.time_update_event = Clock.schedule_interval(self.update_game_time, 0.1)

        except Exception as e:
            print(f"开始新游戏时出错: {e}")

    def create_centered_grid(self):
        """创建居中网格"""
        self.centered_layout = CenteredGridLayout(self)
        self.centered_layout.create_grid(self.game)
        self.game_container.add_widget(self.centered_layout)
        self.cells = self.centered_layout.cells

    def update_grid_position(self):
        """更新网格位置（用于缩放和移动后）"""
        if self.centered_layout:
            self.centered_layout.center_grid()
            self.update_zoom_display()

    def update_zoom_display(self):
        """更新缩放和格子大小显示"""
        zoom_percent = int(self.input_handler.zoom_factor * 100)
        if self.is_portrait:
            self.zoom_label.text = f'{zoom_percent}%'
            self.cell_size_label.text = f'{int(self.cell_size)}px'
        else:
            self.zoom_label.text = f'缩放: {zoom_percent}%'
            self.cell_size_label.text = f'格子: {int(self.cell_size)}px'

    def show_hint(self, instance):
        """显示游戏提示"""
        if not self.tutorial_mode or not self.game:
            return

        # 播放提示音效
        self.sound_manager.play_hint()

        # 分析当前局面，给出智能提示
        hint_text, safe_cells, mine_cells = self.analyze_game_situation()

        # 显示提示弹窗
        popup = ResizableHintPopup(hint_text)
        popup.open()

        # 高亮显示提示的格子（只显示前2个）
        if safe_cells or mine_cells:
            self.centered_layout.set_hint_cells(safe_cells, mine_cells)

    def analyze_game_situation(self):
        """分析游戏局面，生成智能提示"""
        if not self.game:
            return "无法分析当前游戏状态。", [], []

        # 寻找可以推理的位置
        safe_cells = []
        mine_cells = []
        reasoning = []

        # 分析每个已揭示的数字格子
        for y in range(self.game.GRID_HEIGHT):
            for x in range(self.game.GRID_WIDTH):
                if self.game.revealed[y][x] and self.game.grid[y][x]['adjacent_mines'] > 0:
                    adjacent_mines = self.game.grid[y][x]['adjacent_mines']
                    hidden_adjacent = []
                    flagged_adjacent = 0

                    # 统计周围的隐藏格子和标记
                    for dy in [-1, 0, 1]:
                        for dx in [-1, 0, 1]:
                            if dx == 0 and dy == 0:
                                continue
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < self.game.GRID_WIDTH and 0 <= ny < self.game.GRID_HEIGHT:
                                if not self.game.revealed[ny][nx]:
                                    if self.game.flagged[ny][nx]:
                                        flagged_adjacent += 1
                                    else:
                                        hidden_adjacent.append((nx, ny))

                    # 推理逻辑
                    if flagged_adjacent == adjacent_mines and hidden_adjacent:
                        # 所有地雷都已标记，剩余的都是安全格子
                        safe_cells.extend(hidden_adjacent[:2])  # 只显示前2个位置
                        reasoning.append(f"位置({x},{y})的数字{adjacent_mines}周围地雷已全部标记，剩余格子安全")

                    elif len(hidden_adjacent) == adjacent_mines - flagged_adjacent and hidden_adjacent:
                        # 隐藏格子数等于剩余地雷数，所有隐藏格子都是地雷
                        mine_cells.extend(hidden_adjacent[:2])  # 只显示前2个位置
                        reasoning.append(
                            f"位置({x},{y})的数字{adjacent_mines}周围剩余{len(hidden_adjacent)}个隐藏格子正好等于剩余地雷数，这些格子都是地雷")

        # 生成提示文本
        if reasoning:
            hint_text = "智能分析结果：\n\n"
            for i, reason in enumerate(reasoning[:3], 1):  # 最多显示3条推理
                hint_text += f"{i}. {reason}\n"

            if safe_cells:
                hint_text += f"\n安全位置: {', '.join([f'({x},{y})' for x, y in safe_cells[:2]])}"  # 只显示前2个
            if mine_cells:
                hint_text += f"\n地雷位置: {', '.join([f'({x},{y})' for x, y in mine_cells[:2]])}"  # 只显示前2个

            if len(safe_cells) > 2 or len(mine_cells) > 2:
                hint_text += "\n\n(只显示前2个位置)"
        else:
            hint_text = "当前无法找到明确的推理位置。\n\n建议：\n1. 尝试点击数字周围的格子\n2. 观察数字与周围标记的关系\n3. 从角落开始游戏更容易推理"

        return hint_text, safe_cells, mine_cells

    def show_victory_popup(self):
        """显示胜利结算弹窗"""
        if not self.victory_popup:
            self.victory_popup = VictoryPopup(self)
            self.victory_popup.open()

    def check_victory_condition(self):
        """检查胜利条件并显示结算页面"""
        if self.game and self.game.game_won and not self.victory_popup:
            # 播放胜利音效
            self.sound_manager.play_win()
            # 显示胜利结算弹窗
            Clock.schedule_once(lambda dt: self.show_victory_popup(), 0.5)

    def on_cell_press(self, x, y):
        """处理格子点击"""
        if self.game and not self.game.game_over:
            # 清除提示高亮
            if self.centered_layout:
                self.centered_layout.clear_hints()

            self.game.reveal_cell(x, y)
            self.update_grid_display()

            # 检查是否点击到地雷
            if (self.game.game_over and
                    self.game.grid[y][x]['is_mine'] and
                    not self.game.flagged[y][x]):
                self.trigger_mine_explosion(x, y)

            # 检查胜利条件
            self.check_victory_condition()

    def trigger_mine_explosion(self, x, y):
        """触发地雷爆炸效果"""
        # 找到对应的格子
        for cell in self.cells:
            if cell.grid_x == x and cell.grid_y == y:
                cell.trigger_explosion()
                # 播放爆炸音效
                self.sound_manager.play_explosion()
                break

        # 为其他未标记的地雷也创建爆炸效果
        for cell in self.cells:
            if (cell.is_mine and not cell.is_flagged and
                    not (cell.grid_x == x and cell.grid_y == y)):
                # 延迟创建其他地雷的爆炸效果，形成连锁反应
                Clock.schedule_once(
                    lambda dt, c=cell: self.delayed_mine_explosion(c),
                    random.uniform(0.1, 0.5)
                )

    def delayed_mine_explosion(self, cell):
        """延迟触发地雷爆炸"""
        if cell and hasattr(cell, 'trigger_explosion'):
            cell.trigger_explosion()

    def update_grid_display(self):
        """更新网格显示"""
        if not self.game:
            return

        for cell in self.cells:
            x, y = cell.grid_x, cell.grid_y
            cell.is_revealed = self.game.revealed[y][x]
            cell.is_flagged = self.game.flagged[y][x]
            cell.is_mine = self.game.grid[y][x]['is_mine']
            cell.adjacent_mines = self.game.grid[y][x]['adjacent_mines']

            # 强制重绘
            cell.update_canvas()

            # 检查胜利条件 - 修复：只在游戏未结束时检查
            if not self.game.game_over:
                self.check_victory_condition()

    def update_game_time(self, dt):
        """更新时间"""
        if self.game and hasattr(self.game, 'update_time'):
            if self.game.update_time():
                self.update_time_label()

                # 持续检查胜利条件 - 修复：只在游戏未结束时检查
                if not self.game.game_over and not self.game.game_won:
                    self.game.check_win()
                    if self.game.game_won:
                        self.check_victory_condition()

    def update_mines_label(self, *args):
        if self.game:
            self.mines_label.text = f'地雷: {self.game.remaining_mines}'

    def update_time_label(self, *args):
        if self.game:
            self.time_label.text = f'时间: {self.game.elapsed_time}秒'

    def update_score_label(self, *args):
        if self.game:
            self.score_label.text = f'得分: {self.game.current_score}'

    def handle_key_down(self, key, modifiers):
        """处理键盘按下"""
        if self.app and self.game:
            ctrl_pressed = self.app.get_ctrl_state()
            return self.input_handler.handle_key_down(key, modifiers, ctrl_pressed)
        return False

    def handle_key_up(self, key):
        """处理键盘释放"""
        if self.app and self.game:
            return self.input_handler.handle_key_up(key)
        return False

    def on_touch_down(self, touch):
        """处理触摸/鼠标按下"""
        # 确保获得焦点
        self.focus = True

        if self.game_container.collide_point(*touch.pos):
            # 处理双指缩放
            if touch.is_mouse_scrolling:
                if self.app:
                    ctrl_pressed = self.app.get_ctrl_state()
                    # 修复：正确传递滚轮方向参数
                    scroll_y = 1 if touch.button == 'scrollup' else -1
                    result = self.input_handler.handle_mouse_scroll(touch.x, touch.y, scroll_y, ctrl_pressed)
                    if result:
                        return True

            # 处理触屏点击
            elif not touch.is_mouse_scrolling:
                if self.is_portrait:
                    # 竖屏模式：根据当前模式决定操作
                    if self.touch_mode == 'reveal':
                        # 探索模式：点击揭示
                        result = self.input_handler.handle_mouse_click(touch.x, touch.y, 'left', True)
                    else:
                        # 标记模式：点击标记 - 修复：添加额外的胜利条件检查
                        result = self.input_handler.handle_mouse_click(touch.x, touch.y, 'right', True)
                        # 修复：标记后立即更新显示，但不立即检查胜利条件
                        if result and self.game:
                            self.update_grid_display()
                            self.update_mines_label()
                            self.update_score_label()
                            # 延迟检查胜利条件，避免标记一个旗子就立即胜利
                            Clock.schedule_once(lambda dt: self.check_victory_condition(), 0.1)

                    if result:
                        return True
                else:
                    # 横屏模式：正常左右键操作
                    if 'button' in touch.profile and touch.button == 'right':
                        result = self.input_handler.handle_mouse_click(touch.x, touch.y, 'right', True)
                        if result:
                            return True
                    elif touch.button == 'left':
                        result = self.input_handler.handle_mouse_click(touch.x, touch.y, 'left', True)
                        if result:
                            return True

        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        """处理触摸/鼠标释放"""
        if self.game_container.collide_point(*touch.pos):
            if 'button' in touch.profile:
                button = 'right' if touch.button == 'right' else 'left'
                result = self.input_handler.handle_mouse_click(touch.x, touch.y, button, False)
                if result:
                    return True

        return super().on_touch_up(touch)

    def on_touch_move(self, touch):
        """处理触摸/鼠标移动"""
        # 处理鼠标滚轮事件
        if hasattr(touch, 'button') and touch.button in ['scrolldown', 'scrollup']:
            scroll_y = 1 if touch.button == 'scrollup' else -1
            if self.app:
                ctrl_pressed = self.app.get_ctrl_state()
                result = self.input_handler.handle_mouse_scroll(touch.x, touch.y, scroll_y, ctrl_pressed)
                if result:
                    return True

        return super().on_touch_move(touch)

    def exit_game(self, instance):
        if self.time_update_event:
            self.time_update_event.cancel()
        if self.app:
            self.app.show_main_menu()

    def restart_game(self, instance):
        if self.game:
            if self.time_update_event:
                self.time_update_event.cancel()

            # 关闭胜利弹窗
            if self.victory_popup:
                self.victory_popup.dismiss()
                self.victory_popup = None

            # 重置缩放和偏移
            self.input_handler.zoom_factor = 1.0
            self.input_handler.view_offset_x = 0
            self.input_handler.view_offset_y = 0

            self.game.reset_game()
            self.update_grid_display()
            self.update_mines_label()
            self.update_time_label()
            self.update_score_label()
            self.update_zoom_display()
            self.update_grid_position()

            # 清除提示
            if self.centered_layout:
                self.centered_layout.clear_hints()

            self.time_update_event = Clock.schedule_interval(self.update_game_time, 0.1)


class MainMenu(BoxLayout):
    """主菜单界面"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = None
        self.orientation = 'vertical'
        self.padding = dp(50)
        self.spacing = dp(20)

        # 设置背景
        with self.canvas.before:
            Color(0.2, 0.2, 0.3, 1)
            self.rect = Rectangle(pos=self.pos, size=self.size)

        self.bind(pos=self.update_rect, size=self.update_rect)
        self.setup_ui()

    def set_app(self, app):
        """设置应用实例"""
        self.app = app

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def setup_ui(self):
        # 标题
        title_label = ChineseLabel(
            text='扫雷游戏',
            font_size=sp(40),
            color=(1, 1, 1, 1),
            size_hint=(1, 0.3)
        )
        self.add_widget(title_label)

        # 按钮容器
        button_layout = BoxLayout(orientation='vertical', size_hint=(1, 0.6), spacing=dp(15))

        # 将"开始游戏"改为"新手教程"
        tutorial_btn = RoundedButton(
            text='新手教程',
            font_size=sp(24),
            size_hint=(1, 0.2),
            on_press=self.start_tutorial
        )
        difficulty_btn = RoundedButton(
            text='选择难度',
            font_size=sp(24),
            size_hint=(1, 0.2),
            on_press=self.show_difficulty
        )
        scores_btn = RoundedButton(
            text='得分记录',
            font_size=sp(24),
            size_hint=(1, 0.2),
            on_press=self.show_scores
        )
        instructions_btn = RoundedButton(
            text='游戏说明',
            font_size=sp(24),
            size_hint=(1, 0.2),
            on_press=self.show_instructions
        )
        exit_btn = RoundedButton(
            text='退出游戏',
            font_size=sp(24),
            size_hint=(1, 0.2),
            on_press=self.exit_app
        )

        button_layout.add_widget(tutorial_btn)
        button_layout.add_widget(difficulty_btn)
        button_layout.add_widget(scores_btn)
        button_layout.add_widget(instructions_btn)
        button_layout.add_widget(exit_btn)

        self.add_widget(button_layout)

    def start_tutorial(self, instance):
        if self.app:
            self.app.start_game('简单', tutorial=True)

    def show_difficulty(self, instance):
        if self.app:
            self.app.show_difficulty()

    def show_scores(self, instance):
        if self.app:
            self.app.show_scores()

    def show_instructions(self, instance):
        if self.app:
            self.app.show_instructions()

    def exit_app(self, instance):
        if self.app:
            self.app.stop()


class DifficultyScreen(BoxLayout):
    """难度选择界面"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = None
        self.orientation = 'vertical'
        self.padding = dp(50)
        self.spacing = dp(20)

        with self.canvas.before:
            Color(0.2, 0.2, 0.3, 1)
            self.rect = Rectangle(pos=self.pos, size=self.size)

        self.bind(pos=self.update_rect, size=self.update_rect)
        self.setup_ui()

    def set_app(self, app):
        self.app = app

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def setup_ui(self):
        # 标题
        title_label = ChineseLabel(
            text='选择难度',
            font_size=sp(40),
            color=(1, 1, 1, 1),
            size_hint=(1, 0.2)
        )
        self.add_widget(title_label)

        # 难度按钮容器
        difficulty_layout = BoxLayout(orientation='vertical', size_hint=(1, 0.6), spacing=dp(15))

        easy_btn = RoundedButton(
            text='简单 (9x9, 10个地雷)',
            font_size=sp(20),
            size_hint=(1, 0.2),
            on_press=lambda x: self.select_difficulty('简单')
        )
        normal_btn = RoundedButton(
            text='普通 (16x16, 40个地雷)',
            font_size=sp(20),
            size_hint=(1, 0.2),
            on_press=lambda x: self.select_difficulty('普通')
        )
        hard_btn = RoundedButton(
            text='困难 (24x24, 99个地雷)',
            font_size=sp(20),
            size_hint=(1, 0.2),
            on_press=lambda x: self.select_difficulty('困难')
        )
        expert_btn = RoundedButton(
            text='地狱 (30x16, 250个地雷)',
            font_size=sp(20),
            size_hint=(1, 0.2),
            on_press=lambda x: self.select_difficulty('地狱')
        )

        difficulty_layout.add_widget(easy_btn)
        difficulty_layout.add_widget(normal_btn)
        difficulty_layout.add_widget(hard_btn)
        difficulty_layout.add_widget(expert_btn)

        self.add_widget(difficulty_layout)

        # 返回按钮
        back_btn = RoundedButton(
            text='返回主菜单',
            font_size=sp(20),
            size_hint=(1, 0.1),
            on_press=self.go_back
        )
        self.add_widget(back_btn)

    def select_difficulty(self, difficulty):
        if self.app:
            self.app.start_game(difficulty)

    def go_back(self, instance):
        if self.app:
            self.app.show_main_menu()


class ScoresScreen(BoxLayout):
    """得分记录界面"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = None
        self.orientation = 'vertical'
        self.padding = dp(20)
        self.spacing = dp(10)
        self.is_portrait = Window.width < Window.height

        with self.canvas.before:
            Color(0.2, 0.2, 0.3, 1)
            self.rect = Rectangle(pos=self.pos, size=self.size)

        self.bind(pos=self.update_rect, size=self.update_rect)
        Window.bind(on_resize=self.on_window_resize)
        self.setup_ui()

    def on_window_resize(self, window, width, height):
        """窗口大小变化时重新布局"""
        self.is_portrait = width < height
        self.setup_ui()

    def set_app(self, app):
        self.app = app

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def setup_ui(self):
        self.clear_widgets()

        # 标题
        title_label = ChineseLabel(
            text='得分记录',
            font_size=sp(30),
            color=(1, 1, 1, 1),
            size_hint=(1, 0.1)
        )
        self.add_widget(title_label)

        # 得分列表容器
        scores_container = BoxLayout(orientation='vertical', size_hint=(1, 0.7))

        # 使用ScrollView来显示得分列表
        self.scroll_view = ScrollView(
            size_hint=(1, 1),
            do_scroll_x=True,  # 允许水平滚动
            do_scroll_y=True  # 允许垂直滚动
        )

        # 根据横竖屏设置表格布局
        if self.is_portrait:
            # 竖屏：列宽自适应，允许水平滚动
            self.scores_layout = GridLayout(
                cols=1,
                size_hint=(None, None),
                spacing=dp(5),
                padding=dp(10)
            )
            self.scores_layout.bind(
                minimum_width=self.scores_layout.setter('width'),
                minimum_height=self.scores_layout.setter('height')
            )
        else:
            # 横屏：固定列宽
            self.scores_layout = BoxLayout(
                orientation='vertical',
                size_hint=(1, None),
                spacing=dp(5)
            )
            self.scores_layout.bind(minimum_height=self.scores_layout.setter('height'))

        self.scroll_view.add_widget(self.scores_layout)
        scores_container.add_widget(self.scroll_view)

        self.add_widget(scores_container)

        # 按钮容器
        button_layout = BoxLayout(orientation='horizontal', size_hint=(1, 0.1), spacing=dp(10))

        refresh_btn = RoundedButton(
            text='刷新',
            font_size=sp(18),
            on_press=self.refresh_scores
        )
        back_btn = RoundedButton(
            text='返回',
            font_size=sp(18),
            on_press=self.go_back
        )

        button_layout.add_widget(refresh_btn)
        button_layout.add_widget(back_btn)

        self.add_widget(button_layout)

    def refresh_scores(self, instance=None):
        """刷新得分记录"""
        self.scores_layout.clear_widgets()

        try:
            from game_fixed import ScoreManager
            score_manager = ScoreManager()
            top_scores = score_manager.get_top_scores(10)

            if not top_scores:
                no_scores_label = ChineseLabel(
                    text='暂无得分记录',
                    font_size=sp(20),
                    color=(1, 1, 1, 1),
                    size_hint=(1, None),
                    height=dp(40)
                )
                self.scores_layout.add_widget(no_scores_label)
            else:
                if self.is_portrait:
                    # 竖屏：每行显示一条完整记录
                    for i, score in enumerate(top_scores, 1):
                        # 创建单条记录的容器
                        score_item = BoxLayout(
                            orientation='vertical',
                            size_hint=(None, None),
                            size=(dp(600), dp(80)),  # 固定宽度，允许水平滚动
                            spacing=dp(5),
                            padding=dp(5)
                        )

                        # 排名和得分行
                        row1 = BoxLayout(orientation='horizontal', size_hint=(1, 0.5))
                        rank_label = ChineseLabel(
                            text=f'排名: {i}',
                            font_size=sp(16),
                            color=(1, 1, 1, 1),
                            size_hint=(0.5, 1)
                        )
                        score_label = ChineseLabel(
                            text=f'得分: {score["total_score"]}',
                            font_size=sp(16),
                            color=(0, 1, 0, 1),
                            size_hint=(0.5, 1)
                        )
                        row1.add_widget(rank_label)
                        row1.add_widget(score_label)

                        # 时间和难度行
                        row2 = BoxLayout(orientation='horizontal', size_hint=(1, 0.5))
                        time_label = ChineseLabel(
                            text=f'时间: {score["game_time"]}秒',
                            font_size=sp(14),
                            color=(1, 1, 1, 1),
                            size_hint=(0.5, 1)
                        )
                        difficulty_label = ChineseLabel(
                            text=f'难度: {score["difficulty"]}',
                            font_size=sp(14),
                            color=(1, 1, 1, 1),
                            size_hint=(0.5, 1)
                        )
                        row2.add_widget(time_label)
                        row2.add_widget(difficulty_label)

                        # 日期行
                        row3 = BoxLayout(orientation='horizontal', size_hint=(1, 0.5))
                        date_label = ChineseLabel(
                            text=f'日期: {score["date"]}',
                            font_size=sp(12),
                            color=(1, 1, 1, 0.8),
                            size_hint=(1, 1)
                        )
                        row3.add_widget(date_label)

                        score_item.add_widget(row1)
                        score_item.add_widget(row2)
                        score_item.add_widget(row3)
                        self.scores_layout.add_widget(score_item)
                else:
                    # 横屏：表格布局
                    # 表头
                    header_layout = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(30))
                    headers = ['排名', '得分', '时间', '难度', '日期']
                    widths = [0.15, 0.15, 0.15, 0.15, 0.4]  # 列宽比例

                    for header, width in zip(headers, widths):
                        header_label = ChineseLabel(
                            text=header,
                            font_size=sp(16),
                            color=(1, 1, 0, 1),
                            size_hint=(width, 1),
                            bold=True
                        )
                        header_layout.add_widget(header_label)
                    self.scores_layout.add_widget(header_layout)

                    # 得分记录
                    for i, score in enumerate(top_scores, 1):
                        score_layout = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(30))

                        rank_label = ChineseLabel(
                            text=str(i),
                            font_size=sp(14),
                            color=(1, 1, 1, 1),
                            size_hint=(0.15, 1)
                        )
                        score_label = ChineseLabel(
                            text=str(score['total_score']),
                            font_size=sp(14),
                            color=(0, 1, 0, 1),
                            size_hint=(0.15, 1)
                        )
                        time_label = ChineseLabel(
                            text=f"{score['game_time']}秒",
                            font_size=sp(14),
                            color=(1, 1, 1, 1),
                            size_hint=(0.15, 1)
                        )
                        difficulty_label = ChineseLabel(
                            text=score['difficulty'],
                            font_size=sp(14),
                            color=(1, 1, 1, 1),
                            size_hint=(0.15, 1)
                        )
                        date_label = ChineseLabel(
                            text=score['date'],
                            font_size=sp(12),
                            color=(1, 1, 1, 1),
                            size_hint=(0.4, 1)
                        )

                        score_layout.add_widget(rank_label)
                        score_layout.add_widget(score_label)
                        score_layout.add_widget(time_label)
                        score_layout.add_widget(difficulty_label)
                        score_layout.add_widget(date_label)
                        self.scores_layout.add_widget(score_layout)

        except Exception as e:
            error_label = ChineseLabel(
                text=f'加载得分记录失败: {e}',
                font_size=sp(16),
                color=(1, 0, 0, 1),
                size_hint=(1, None),
                height=dp(40)
            )
            self.scores_layout.add_widget(error_label)

    def go_back(self, instance):
        if self.app:
            self.app.show_main_menu()


class InstructionsScreen(BoxLayout):
    """游戏说明界面"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = None
        self.orientation = 'vertical'
        self.padding = dp(20)
        self.spacing = dp(10)

        with self.canvas.before:
            Color(0.2, 0.2, 0.3, 1)
            self.rect = Rectangle(pos=self.pos, size=self.size)

        self.bind(pos=self.update_rect, size=self.update_rect)
        self.setup_ui()

    def set_app(self, app):
        self.app = app

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def setup_ui(self):
        # 标题
        title_label = ChineseLabel(
            text='游戏说明',
            font_size=sp(30),
            color=(1, 1, 1, 1),
            size_hint=(1, 0.1)
        )
        self.add_widget(title_label)

        # 说明内容容器
        instructions_container = BoxLayout(orientation='vertical', size_hint=(1, 0.8))

        # 使用ScrollView来显示说明内容
        scroll_view = ScrollView(size_hint=(1, 1))
        instructions_layout = BoxLayout(orientation='vertical', size_hint=(1, None), spacing=dp(10))
        instructions_layout.bind(minimum_height=instructions_layout.setter('height'))

        instructions = [
            '游戏目标：',
            '• 揭示所有非地雷的格子',
            '• 标记出所有地雷的位置',
            '',
            '操作方法：',
            '• 左键点击：揭示格子',
            '• 右键点击：标记/取消标记地雷',
            '• Ctrl+滚轮：缩放格子大小',
            '• Ctrl+ +/-：快速缩放格子大小',
            '• Ctrl+0：重置缩放',
            '• WASD/方向键：移动视图（缩放时）',
            '• ESC键：返回主菜单',
            '',
            '触屏操作：',
            '• 点击格子：根据当前模式操作',
            '• 探索模式：点击揭示格子',
            '• 标记模式：点击标记地雷',
            '• 双指缩放：调整格子大小',
            '• 滑动：移动视图（缩放时）',
            '',
            '新手教程：',
            '• 点击"新手教程"开始学习游戏',
            '• 教程中可使用"游戏提示"按钮获得帮助',
            '• 提示会分析当前局面并给出推理',
            '• 安全位置显示为蓝色高亮',
            '• 地雷位置显示为黄色闪烁',
            '',
            '得分规则：',
            '• 揭示安全格子：+1分',
            '• 正确标记地雷：+5分',
            '• 胜利奖励：+100分 + 时间奖励',
            '• 时间奖励：300秒 - 实际用时',
            '',
            '难度级别：',
            '• 简单：9x9网格，10个地雷',
            '• 普通：16x16网格，40个地雷',
            '• 困难：24x24网格，99个地雷',
            '• 地狱：30x16网格，250个地雷',
            '',
            '特效功能：',
            '• 真实地雷外观',
            '• 爆炸动画效果',
            '• 游戏音效',
            '• 智能提示系统',
            '• 可调整大小的提示窗口',
            '• 真正的格子大小缩放'
        ]

        for instruction in instructions:
            if instruction in ['游戏目标：', '操作方法：', '触屏操作：', '新手教程：', '得分规则：', '难度级别：',
                               '特效功能：']:
                # 标题样式
                label = ChineseLabel(
                    text=instruction,
                    font_size=sp(18),
                    color=(1, 1, 0, 1),
                    size_hint=(1, None),
                    height=dp(30),
                    bold=True
                )
            elif instruction.startswith('•'):
                # 列表项样式
                label = ChineseLabel(
                    text=instruction,
                    font_size=sp(16),
                    color=(1, 1, 1, 1),
                    size_hint=(1, None),
                    height=dp(25),
                    text_size=(None, None),
                    halign='left',
                    valign='middle'
                )
                label.bind(texture_size=lambda lbl, ts: setattr(lbl, 'height', ts[1] + dp(10)))
            else:
                # 普通文本样式
                label = ChineseLabel(
                    text=instruction,
                    font_size=sp(16),
                    color=(0.8, 0.8, 0.8, 1),
                    size_hint=(1, None),
                    height=dp(20)
                )
            instructions_layout.add_widget(label)

        scroll_view.add_widget(instructions_layout)
        instructions_container.add_widget(scroll_view)
        self.add_widget(instructions_container)

        # 返回按钮
        back_btn = RoundedButton(
            text='返回主菜单',
            font_size=sp(18),
            size_hint=(1, 0.1),
            on_press=self.go_back
        )
        self.add_widget(back_btn)

    def go_back(self, instance):
        if self.app:
            self.app.show_main_menu()