import random
import json
import datetime
import math
import time
import os

from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Ellipse
from kivy.metrics import dp
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.scrollview import ScrollView
from kivy.vector import Vector
from kivy.graphics import Color

# 难度配置
DIFFICULTY_CONFIG = {
    '简单': {'width': 9, 'height': 9, 'mines': 10},
    '普通': {'width': 16, 'height': 16, 'mines': 40},
    '困难': {'width': 24, 'height': 24, 'mines': 99},
    '地狱': {'width': 30, 'height': 16, 'mines': 250}
}

# 颜色定义
COLORS = {
    'BLACK': (0, 0, 0, 1),
    'WHITE': (1, 1, 1, 1),
    'GRAY': (0.78, 0.78, 0.78, 1),
    'DARK_GRAY': (0.47, 0.47, 0.47, 1),
    'LIGHT_GRAY': (0.9, 0.9, 0.9, 1),
    'RED': (1, 0, 0, 1),
    'BLUE': (0, 0, 1, 1),
    'GREEN': (0, 0.5, 0, 1),
    'YELLOW': (1, 1, 0, 1),
    'ORANGE': (1, 0.65, 0, 1),
    'GOLD': (1, 0.84, 0, 1),
    'PURPLE': (0.5, 0, 0.5, 1),
    'MENU_BG': (0.2, 0.2, 0.3, 1),
    'BUTTON': (0.27, 0.51, 0.71, 1),
    'BUTTON_HOVER': (0.39, 0.63, 0.82, 1)
}

# 数字颜色映射
NUMBER_COLORS = {
    1: COLORS['BLUE'],
    2: COLORS['GREEN'],
    3: COLORS['RED'],
    4: COLORS['PURPLE'],
    5: (0.5, 0, 0, 1),  # MAROON
    6: (0.25, 0.88, 0.82, 1),  # TURQUOISE
    7: COLORS['BLACK'],
    8: COLORS['DARK_GRAY']
}


class ScrollableGameContainer(ScrollView):
    """可滚动的游戏容器 - 专门用于竖屏模式"""

    def __init__(self, game_screen, **kwargs):
        super().__init__(**kwargs)
        self.game_screen = game_screen
        self.size_hint = (1, 1)
        self.do_scroll_x = False  # 只允许垂直滚动
        self.do_scroll_y = True
        self.scroll_type = ['bars', 'content']
        self.bar_width = dp(10)
        self.bar_color = [0.5, 0.5, 0.5, 0.8]
        self.bar_inactive_color = [0.5, 0.5, 0.5, 0.3]

        # 创建内部容器
        self.inner_container = FloatLayout(size_hint=(1, None))
        self.add_widget(self.inner_container)

        # 触摸状态
        self.touch_start_y = None
        self.scroll_start_y = None

        # 绑定事件
        self.bind(size=self._update_inner_height)
        Window.bind(on_resize=self._on_window_resize)

    def _on_window_resize(self, window, width, height):
        """窗口大小变化时更新"""
        Clock.schedule_once(lambda dt: self._update_inner_height(), 0.1)

    def _update_inner_height(self, *args):
        """更新内部容器高度"""
        if not self.game_screen.game:
            return

        # 计算网格总高度 - 修复：使用正确的格子大小
        grid_height = (self.game_screen.game.GRID_HEIGHT * self.game_screen.cell_size +
                       (self.game_screen.game.GRID_HEIGHT - 1))

        # 设置最小高度为视口高度，确保可以滚动
        viewport_height = self.height
        # 确保内部容器高度足够容纳整个网格
        self.inner_container.height = max(grid_height + dp(100), viewport_height)  # 增加一些额外空间

        print(
            f"滚动容器更新: 网格高度={grid_height}, 视口高度={viewport_height}, 内部高度={self.inner_container.height}")

        # 更新网格位置
        if hasattr(self.inner_container, 'grid_layout') and self.inner_container.grid_layout:
            self._center_grid()

    def add_grid_layout(self, grid_layout):
        """添加网格布局到滚动容器"""
        self.inner_container.grid_layout = grid_layout
        self.inner_container.add_widget(grid_layout)
        self._update_inner_height()
        self._center_grid()
        # 确保网格可见
        Clock.schedule_once(lambda dt: self._ensure_grid_visible(), 0.2)

    def _ensure_grid_visible(self):
        """确保网格可见"""
        if hasattr(self.inner_container, 'grid_layout') and self.inner_container.grid_layout:
            grid_layout = self.inner_container.grid_layout
            print(
                f"网格位置: x={grid_layout.x}, y={grid_layout.y}, 宽度={grid_layout.width}, 高度={grid_layout.height}")
            print(f"内部容器: 高度={self.inner_container.height}")

    def _center_grid(self):
        """居中网格布局"""
        if not hasattr(self.inner_container, 'grid_layout') or not self.inner_container.grid_layout:
            return

        grid_layout = self.inner_container.grid_layout
        grid_width = grid_layout.width
        grid_height = grid_layout.height

        # 水平居中
        grid_layout.x = (self.width - grid_width) / 2 + self.game_screen.input_handler.view_offset_x

        # 垂直位置：从顶部开始，允许向下滚动查看底部内容
        # 修复：确保网格在内部容器中正确位置
        grid_layout.y = max(0, (
                self.inner_container.height - grid_height) / 2) + self.game_screen.input_handler.view_offset_y

        print(f"网格居中: x={grid_layout.x}, y={grid_layout.y}")

    # ... 其他方法保持不变


class ScoreManager:
    def __init__(self, filename='scores.json'):
        self.filename = filename
        self.scores = []
        self.load_scores()

    def load_scores(self):
        try:
            if os.path.exists(self.filename):
                with open(self.filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.scores = data if isinstance(data, list) else []
            else:
                self.scores = []
                self.save_scores()
        except:
            self.scores = []

    def save_scores(self):
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.scores, f, ensure_ascii=False, indent=2)
            return True
        except:
            return False

    def add_score(self, total_score, game_time, date, difficulty='普通'):
        try:
            score_data = {
                'total_score': total_score,
                'game_time': game_time,
                'date': date,
                'difficulty': difficulty
            }
            self.scores.append(score_data)
            self.scores.sort(key=lambda x: x['total_score'], reverse=True)
            if len(self.scores) > 10:
                self.scores = self.scores[:10]
            return self.save_scores()
        except:
            return False

    def get_top_scores(self, count=10):
        return self.scores[:count]


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def create_explosion(self, pos, size=50):
        """创建爆炸粒子效果"""
        for _ in range(20):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 8)
            velocity = Vector(speed, 0).rotate(angle)
            life = random.uniform(1.0, 2.0)
            color = random.choice([
                (1, 1, 0, 1),  # 黄色
                (1, 0.65, 0, 1),  # 橙色
                (1, 0, 0, 1)  # 红色
            ])

            self.particles.append({
                'pos': list(pos),
                'velocity': velocity,
                'life': life,
                'max_life': life,
                'color': color,
                'size': random.uniform(3, 8)
            })

    def update(self, dt):
        """更新粒子状态"""
        for particle in self.particles[:]:
            particle['pos'][0] += particle['velocity'].x * dt * 60
            particle['pos'][1] += particle['velocity'].y * dt * 60
            particle['life'] -= dt
            particle['velocity'].y -= 0.1 * dt * 60  # 重力

            if particle['life'] <= 0:
                self.particles.remove(particle)

    def draw(self, canvas):
        """绘制粒子"""
        for particle in self.particles:
            alpha = particle['life'] / particle['max_life']
            color = list(particle['color'])
            color[3] = alpha

            with canvas:
                Color(*color)
                Ellipse(
                    pos=(particle['pos'][0] - particle['size'] / 2,
                         particle['pos'][1] - particle['size'] / 2),
                    size=(particle['size'], particle['size'])
                )


class MinesweeperGame:
    """游戏逻辑类 - 不继承Widget，纯逻辑"""

    def __init__(self):
        self.difficulty_config = DIFFICULTY_CONFIG
        self.current_difficulty = '普通'
        self.game_state = 'menu'  # menu, playing, game_over, win
        self.elapsed_time = 0
        self.remaining_mines = 0
        self.current_score = 0

        self.grid = []
        self.revealed = []
        self.flagged = []
        self.game_over = False
        self.game_won = False
        self.first_click = True
        self.mines_placed = False
        self.start_time = None
        self.score_manager = ScoreManager()
        self.particle_system = ParticleSystem()
        self.tutorial_mode = False
        self.tutorial_hint_position = None

        # 添加缺失的属性
        self.TUTORIAL_MINES_COUNT = 9
        self.safe_cells_revealed = 0
        self.flags_correct = 0
        self.score_history = []
        self.score_saved = False
        self.explosion_cell = None

        # 修复：添加游戏开始标志
        self.game_started = False  # 新增：记录游戏是否真正开始（有格子被揭示）

        # 修复时间系统
        self.last_update_time = time.time()

        # 初始化游戏
        self.reset_game()

    def reset_game(self):
        """重置游戏状态"""
        config = self.difficulty_config[self.current_difficulty]
        self.GRID_WIDTH = config['width']
        self.GRID_HEIGHT = config['height']
        self.MINES_COUNT = config['mines']

        # 初始化网格
        self.grid = [[{'is_mine': False, 'adjacent_mines': 0}
                      for _ in range(self.GRID_WIDTH)]
                     for _ in range(self.GRID_HEIGHT)]

        self.revealed = [[False for _ in range(self.GRID_WIDTH)]
                         for _ in range(self.GRID_HEIGHT)]
        self.flagged = [[False for _ in range(self.GRID_WIDTH)]
                        for _ in range(self.GRID_HEIGHT)]

        self.game_over = False
        self.game_won = False
        self.first_click = True
        self.mines_placed = False
        self.start_time = None
        self.elapsed_time = 0
        self.remaining_mines = self.MINES_COUNT
        self.current_score = 0
        self.tutorial_hint_position = None

        # 重置计数
        self.safe_cells_revealed = 0
        self.flags_correct = 0
        self.score_saved = False

        # 修复：重置游戏开始标志
        self.game_started = False

        # 重置时间系统
        self.last_update_time = time.time()

        # 重置粒子系统
        self.particle_system.particles.clear()

    def set_difficulty(self, difficulty):
        """设置难度"""
        if difficulty in self.difficulty_config:
            self.current_difficulty = difficulty
            self.reset_game()

    def start_tutorial(self):
        """开始教程模式"""
        self.tutorial_mode = True
        self.current_difficulty = '简单'
        self.reset_game()
        self.game_state = 'playing'

    def place_mines(self, first_x, first_y):
        """放置地雷"""
        try:
            positions = []
            mines_count = self.MINES_COUNT

            # 生成所有可能的位置，排除第一次点击周围
            for y in range(self.GRID_HEIGHT):
                for x in range(self.GRID_WIDTH):
                    if abs(x - first_x) <= 1 and abs(y - first_y) <= 1:
                        continue
                    positions.append((x, y))

            # 随机选择地雷位置
            mine_positions = random.sample(positions, mines_count)

            # 放置地雷
            for x, y in mine_positions:
                self.grid[y][x]['is_mine'] = True

            # 计算周围地雷数量
            for y in range(self.GRID_HEIGHT):
                for x in range(self.GRID_WIDTH):
                    if not self.grid[y][x]['is_mine']:
                        self.grid[y][x]['adjacent_mines'] = self.count_adjacent_mines(x, y)

            self.mines_placed = True
            self.start_time = datetime.datetime.now()

        except Exception as e:
            print(f"放置地雷时出错: {e}")

    def count_adjacent_mines(self, x, y):
        """计算周围地雷数量"""
        count = 0
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.GRID_WIDTH and 0 <= ny < self.GRID_HEIGHT:
                    if self.grid[ny][nx]['is_mine']:
                        count += 1
        return count

    def reveal_cell(self, x, y):
        """揭示格子"""
        try:
            x, y = int(x), int(y)

            if not (0 <= x < self.GRID_WIDTH and 0 <= y < self.GRID_HEIGHT):
                return

            if self.revealed[y][x] or self.flagged[y][x] or self.game_over:
                return

            # 第一次点击放置地雷
            if self.first_click:
                self.place_mines(x, y)
                self.first_click = False

            self.revealed[y][x] = True

            # 修复：标记游戏已经开始（有格子被揭示）
            if not self.game_started:
                self.game_started = True

            # 点到地雷
            if self.grid[y][x]['is_mine']:
                self.game_over = True
                self.game_state = 'game_over'
                self.explosion_cell = (x, y)
                print(f"游戏结束! 点击到地雷在 ({x}, {y})")

                # 修复：触发爆炸效果
                self.trigger_mine_explosion(x, y)
                return

            # 安全区域得分
            if not self.grid[y][x]['is_mine']:
                self.safe_cells_revealed += 1
                self.current_score += 1
                print(f"安全区域得分 +1, 当前位置: ({x},{y})")

            # 如果是空白格子，递归揭示周围
            if self.grid[y][x]['adjacent_mines'] == 0:
                for dy in [-1, 0, 1]:
                    for dx in [-1, 0, 1]:
                        if dx == 0 and dy == 0:
                            continue
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.GRID_WIDTH and 0 <= ny < self.GRID_HEIGHT:
                            self.reveal_cell(nx, ny)

            # 检查胜利 - 修复：每次揭示后都检查
            self.check_win()

        except Exception as e:
            print(f"揭示格子时出错 ({x},{y}): {e}")

    def toggle_flag(self, x, y):
        """切换标记"""
        try:
            if self.revealed[y][x] or self.game_over:
                return

            self.flagged[y][x] = not self.flagged[y][x]
            if self.flagged[y][x]:
                self.remaining_mines -= 1
                # 正确标记得分
                if self.grid[y][x]['is_mine']:
                    self.flags_correct += 1
                    self.current_score += 5
                    print(f"正确标记地雷得分 +5, 当前位置: ({x},{y})")
            else:
                self.remaining_mines += 1
                # 取消标记时扣除分数
                if self.grid[y][x]['is_mine']:
                    self.flags_correct -= 1
                    self.current_score -= 5
                    print(f"取消标记地雷扣分 -5, 当前位置: ({x},{y})")

            print(f"标记状态: ({x}, {y}) = {self.flagged[y][x]}, 剩余地雷: {self.remaining_mines}")

            # 检查胜利（标记后可能获胜） - 修复：添加游戏开始检查
            if self.game_started:  # 只有游戏真正开始后才检查胜利
                self.check_win()

        except Exception as e:
            print(f"切换标记时出错 ({x},{y}): {e}")

    def check_win(self):
        """检查是否获胜 - 修复：防止开局标记一个旗子就胜利"""
        try:
            # 如果游戏已经结束，不再检查
            if self.game_over:
                return

            # 修复：必须游戏真正开始后才能获胜（有格子被揭示过）
            if not self.game_started:
                return

            # 检查所有安全格子是否都被揭示
            all_safe_revealed = True
            for y in range(self.GRID_HEIGHT):
                for x in range(self.GRID_WIDTH):
                    if not self.grid[y][x]['is_mine'] and not self.revealed[y][x]:
                        all_safe_revealed = False
                        break
                if not all_safe_revealed:
                    break

            # 或者检查所有地雷是否都被正确标记
            all_mines_flagged = True
            for y in range(self.GRID_HEIGHT):
                for x in range(self.GRID_WIDTH):
                    if self.grid[y][x]['is_mine'] and not self.flagged[y][x]:
                        all_mines_flagged = False
                        break
                if not all_mines_flagged:
                    break

            # 修复：必须至少揭示一个安全格子才能通过标记方式获胜
            # 防止开局只标记一个旗子就胜利的情况
            has_revealed_safe_cell = self.safe_cells_revealed > 0

            if (all_safe_revealed or (all_mines_flagged and has_revealed_safe_cell)):
                self.game_won = True
                self.game_over = True
                self.game_state = 'win'

                # 胜利奖励
                time_bonus = max(0, 300 - self.elapsed_time)
                victory_bonus = 100
                self.current_score += time_bonus + victory_bonus  # 时间奖励 + 胜利奖励

                print(f"胜利奖励: 时间奖励 {time_bonus} + 胜利奖励 {victory_bonus}")

                # 保存得分
                current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                success = self.score_manager.add_score(
                    self.current_score,
                    self.elapsed_time,
                    current_time,
                    self.current_difficulty
                )

                if success:
                    print("得分已保存到记录")
                else:
                    print("保存得分失败")

                print(f"游戏胜利! 最终得分: {self.current_score}")

        except Exception as e:
            print(f"检查胜利时出错: {e}")

    def update_time(self):
        """修复时间更新 - 每秒更新一次"""
        current_time = time.time()
        if self.mines_placed and not self.game_over:
            # 只有当距离上次更新超过1秒时才增加时间
            if current_time - self.last_update_time >= 1.0:
                self.elapsed_time += 1
                self.last_update_time = current_time
                return True  # 返回True表示时间已更新
        return False

    def get_cell_screen_position(self, x, y):
        """获取格子在屏幕上的位置"""
        try:
            # 简化实现
            base_x = 50
            base_y = 150
            cell_size = 30

            center_x = base_x + x * cell_size + cell_size // 2
            center_y = base_y + y * cell_size + cell_size // 2

            return (center_x, center_y)
        except Exception as e:
            print(f"计算格子位置失败: {e}")
            return (x * 30 + 50, y * 30 + 150)

    def create_mine_explosion(self, x, y):
        """为未排除的地雷创建爆炸效果"""
        try:
            cell_pos = self.get_cell_screen_position(x, y)
            self.particle_system.create_explosion(cell_pos)
        except Exception as e:
            print(f"创建地雷爆炸效果失败: {e}")

    def trigger_mine_explosion(self, x, y):
        """触发地雷爆炸效果 - 新增方法"""
        try:
            # 为主爆炸地雷创建爆炸效果
            self.create_mine_explosion(x, y)

            # 为其他未标记的地雷也创建爆炸效果（延迟创建，形成连锁反应）
            for mine_y in range(self.GRID_HEIGHT):
                for mine_x in range(self.GRID_WIDTH):
                    if (self.grid[mine_y][mine_x]['is_mine'] and
                            not self.flagged[mine_y][mine_x] and
                            (mine_x, mine_y) != (x, y)):
                        # 随机延迟创建其他地雷的爆炸效果
                        delay = random.uniform(0.1, 0.8)
                        Clock.schedule_once(
                            lambda dt, mx=mine_x, my=mine_y: self.create_mine_explosion(mx, my),
                            delay
                        )

        except Exception as e:
            print(f"触发地雷爆炸效果失败: {e}")

    def save_game_score(self):
        """保存游戏得分"""
        try:
            if self.score_saved:
                return

            total_score = self.current_score
            current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

            success = self.score_manager.add_score(
                total_score,
                self.elapsed_time,
                current_time,
                self.current_difficulty
            )
            if success:
                self.score_saved = True
                print("游戏得分已保存")
            else:
                print("保存游戏得分失败")

        except Exception as e:
            print(f"保存得分时出错: {e}")

    def get_score_breakdown(self):
        """获取得分明细"""
        score_details = []

        # 安全格子得分
        if self.safe_cells_revealed > 0:
            score_details.append({
                'item': '安全格子揭示',
                'score': self.safe_cells_revealed,
                'time': datetime.datetime.now().strftime("%H:%M:%S")
            })

        # 正确标记地雷得分
        if self.flags_correct > 0:
            score_details.append({
                'item': '正确标记地雷',
                'score': self.flags_correct * 5,
                'time': datetime.datetime.now().strftime("%H:%M:%S")
            })

        # 计算胜利奖励
        base_score = self.safe_cells_revealed + (self.flags_correct * 5)
        victory_bonus = self.current_score - base_score
        if victory_bonus > 0:
            # 分解胜利奖励为时间奖励和基础胜利奖励
            time_bonus = max(0, 300 - self.elapsed_time)
            base_victory = victory_bonus - time_bonus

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

    def get_game_statistics(self):
        """获取游戏统计信息"""
        mines_flagged = 0
        for y in range(self.GRID_HEIGHT):
            for x in range(self.GRID_WIDTH):
                if self.grid[y][x]['is_mine'] and self.flagged[y][x]:
                    mines_flagged += 1

        return {
            'total_score': self.current_score,
            'game_time': self.elapsed_time,
            'mines_flagged': mines_flagged,
            'total_mines': self.MINES_COUNT,
            'safe_cells_revealed': self.safe_cells_revealed,
            'flags_correct': self.flags_correct,
            'difficulty': self.current_difficulty
        }