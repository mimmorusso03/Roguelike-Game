import pgzrun
import random
import pygame
import os
from pygame import Rect

os.environ['SDL_VIDEO_CENTERED'] = '1'

# --- SETTINGS ---
TITLE = "Micro Rogue: Final Edition"
TILE_SIZE = 8
SCALE = 8
DISPLAY_TILE_SIZE = TILE_SIZE * SCALE
GRID_W, GRID_H = 15, 11

WIDTH = GRID_W * DISPLAY_TILE_SIZE
HEIGHT = GRID_H * DISPLAY_TILE_SIZE

game_state = "MENU"
sound_enabled = True
game_map = []


def generate_perfect_maze():
    new_map = [[1 for _ in range(GRID_W)] for _ in range(GRID_H)]
    dirs = [(0, 2), (0, -2), (2, 0), (-2, 0)]

    def dig(x, y):
        new_map[y][x] = 0
        random.shuffle(dirs)
        for dx, dy in dirs:
            nx, ny = x + dx, y + dy
            if 0 < nx < GRID_W - 1 and 0 < ny < GRID_H - 1:
                if new_map[ny][nx] == 1:
                    new_map[y + dy // 2][x + dx // 2] = 0
                    dig(nx, ny)

    dig(1, 1)

    for r in range(1, GRID_H - 1):
        for c in range(1, GRID_W - 1):
            if new_map[r][c] == 1 and random.random() < 0.25:
                new_map[r][c] = 0
    return new_map


def find_random_free_cell():
    while True:
        rx, ry = random.randint(1, GRID_W - 2), random.randint(1, GRID_H - 2)
        if game_map[ry][rx] == 0:
            return rx, ry


def get_scaled_img(img_name):
    surface = pygame.image.load(f'images/{img_name}.png').convert_alpha()
    return pygame.transform.scale(surface, (DISPLAY_TILE_SIZE, DISPLAY_TILE_SIZE))


class Hero:
    def __init__(self):
        self.img_list = [get_scaled_img('hero_1'), get_scaled_img('hero_2')]
        self.frame = 0
        self.grid_x, self.grid_y = 0, 0
        self.pos_x, self.pos_y = 0, 0
        self.anim_timer = 0

    def reset(self):
        self.grid_x, self.grid_y = find_random_free_cell()
        self.pos_x = self.grid_x * DISPLAY_TILE_SIZE
        self.pos_y = self.grid_y * DISPLAY_TILE_SIZE

    def update(self):
        self.anim_timer += 1
        if self.anim_timer > 20:
            self.frame = (self.frame + 1) % 2
            self.anim_timer = 0

        tx, ty = self.grid_x * DISPLAY_TILE_SIZE, self.grid_y * DISPLAY_TILE_SIZE
        if self.pos_x < tx:
            self.pos_x += 4
        elif self.pos_x > tx:
            self.pos_x -= 4
        if self.pos_y < ty:
            self.pos_y += 4
        elif self.pos_y > ty:
            self.pos_y -= 4

    def draw(self):
        screen.blit(self.img_list[self.frame], (self.pos_x, self.pos_y))


class Enemy:
    def __init__(self, img_name):
        self.img_list = [get_scaled_img('enemy_1'), get_scaled_img('enemy_2')]
        self.frame = 0
        self.grid_x, self.grid_y = 0, 0
        self.move_timer = 0
        self.anim_timer = 0

    def reset_position(self, px, py, others):
        while True:
            rx, ry = find_random_free_cell()
            dist = abs(rx - px) + abs(ry - py)
            occupied = any(e.grid_x == rx and e.grid_y == ry for e in others if e != self)
            if dist > 5 and not occupied:
                self.grid_x, self.grid_y = rx, ry
                break

    def move(self, tx, ty, others):
        self.move_timer += 1
        if self.move_timer > 45:
            possible = []
            if self.grid_x < tx: possible.append((1, 0))
            if self.grid_x > tx: possible.append((-1, 0))
            if self.grid_y < ty: possible.append((0, 1))
            if self.grid_y > ty: possible.append((0, -1))
            random.shuffle(possible)

            moved = False
            for dx, dy in possible:
                nx, ny = self.grid_x + dx, self.grid_y + dy
                occ = any(e.grid_x == nx and e.grid_y == ny for e in others if e != self)
                if game_map[ny][nx] == 0 and not occ:
                    self.grid_x, self.grid_y = nx, ny
                    moved = True
                    break

            if not moved:
                for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                    nx, ny = self.grid_x + dx, self.grid_y + dy
                    if 0 < nx < GRID_W - 1 and 0 < ny < GRID_H - 1:
                        if game_map[ny][nx] == 0:
                            self.grid_x, self.grid_y = nx, ny
                            break
            self.move_timer = 0

    def draw(self):
        screen.blit(self.img_list[self.frame], (self.grid_x * DISPLAY_TILE_SIZE, self.grid_y * DISPLAY_TILE_SIZE))

game_map = generate_perfect_maze()
wall_img, floor_img = get_scaled_img('wall'), get_scaled_img('floor')
player = Hero()
player.reset()
enemies = [Enemy('enemy_1'), Enemy('enemy_2')]
for e in enemies: e.reset_position(player.grid_x, player.grid_y, enemies)


def draw():
    screen.clear()
    if game_state == "MENU":
        draw_menu()
    elif game_state in ["GAME", "GAMEOVER", "PAUSE"]:
        for r_idx, row in enumerate(game_map):
            for c_idx, tile in enumerate(row):
                img = wall_img if tile == 1 else floor_img
                screen.blit(img, (c_idx * DISPLAY_TILE_SIZE, r_idx * DISPLAY_TILE_SIZE))
        player.draw()
        for e in enemies: e.draw()
        if game_state == "GAMEOVER":
            draw_gameover_ui()
        elif game_state == "PAUSE":
            draw_pause_ui()


def draw_menu():
    screen.draw.text("MICRO ROGUE", center=(WIDTH / 2, HEIGHT / 3), fontsize=40)
    screen.draw.text("SPACE - START", center=(WIDTH / 2, HEIGHT / 2), fontsize=25)
    status = "ON" if sound_enabled else "OFF"
    screen.draw.text(f"M - AUDIO: {status} | F - FULLSCREEN", center=(WIDTH / 2, HEIGHT / 2 + 40), fontsize=18)
    screen.draw.text("Q - QUIT", center=(WIDTH / 2, HEIGHT / 2 + 70), fontsize=18, color="gray")


def draw_gameover_ui():
    screen.draw.text("GAME OVER", center=(WIDTH / 2, HEIGHT / 2 - 30), fontsize=60, color="red")
    screen.draw.text("R - RESTART | B - MENU", center=(WIDTH / 2, HEIGHT / 2 + 20), fontsize=25)


def draw_pause_ui():
    screen.draw.filled_rect(Rect((0, 0), (WIDTH, HEIGHT)), (0, 0, 0, 180))
    screen.draw.text("PAUSED", center=(WIDTH / 2, HEIGHT / 3), fontsize=60, color="yellow")
    screen.draw.text("ESC - CONTINUE | B - MENU | Q - QUIT", center=(WIDTH / 2, HEIGHT / 2 + 40), fontsize=20)


def update():
    global game_state
    if game_state == "GAME":
        player.update()
        for e in enemies:
            e.move(player.grid_x, player.grid_y, enemies)
            if e.grid_x == player.grid_x and e.grid_y == player.grid_y:
                game_state = "GAMEOVER"
                music.stop()
                if sound_enabled: sounds.death_sound.play()


def restart_game():
    global game_map, game_state
    game_map = generate_perfect_maze()
    player.reset()
    for e in enemies: e.reset_position(player.grid_x, player.grid_y, enemies)
    game_state = "GAME"
    if sound_enabled: music.play('background_music')


def on_key_down(key):
    global game_state, sound_enabled

    if key == keys.Q: exit()

    if key == keys.F:
        is_fs = bool(pygame.display.get_surface().get_flags() & pygame.FULLSCREEN)
        if not is_fs:
            pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
        else:
            pygame.display.set_mode((WIDTH, HEIGHT))

    if key == keys.M:
        sound_enabled = not sound_enabled
        if not sound_enabled:
            music.stop()
        elif game_state in ["GAME", "PAUSE"]:
            music.play('background_music')

    if key == keys.ESCAPE:
        if game_state == "GAME":
            game_state = "PAUSE"
        elif game_state == "PAUSE":
            game_state = "GAME"

    if game_state == "GAME":
        dx, dy = 0, 0
        if key == keys.LEFT:
            dx = -1
        elif key == keys.RIGHT:
            dx = 1
        elif key == keys.UP:
            dy = -1
        elif key == keys.DOWN:
            dy = 1

        target_x, target_y = player.grid_x + dx, player.grid_y + dy
        if 0 <= target_x < GRID_W and 0 <= target_y < GRID_H:
            if game_map[target_y][target_x] == 0:
                player.grid_x, player.grid_y = target_x, target_y
                if sound_enabled:
                    sounds.step_sound.set_volume(0.1)
                    sounds.step_sound.play()

    elif game_state == "MENU" and key == keys.SPACE:
        restart_game()
    elif game_state == "GAMEOVER":
        if key == keys.R: restart_game()
        if key == keys.B: game_state = "MENU"
    elif game_state == "PAUSE" and key == keys.B:
        game_state = "MENU"

pgzrun.go()