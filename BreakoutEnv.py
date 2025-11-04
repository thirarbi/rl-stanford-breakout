import gymnasium as gym
from gymnasium import spaces
import pygame
import math
import random
import numpy as np
import BreakoutParams as bp
import BreakoutComponents as bc


class V2(gym.Env):
    metadata = {'render_modes': ['human'], 'render_fps': 60}

    def __init__(self, render_mode=None):
        super(V2, self).__init__()
        
        self.screen = None
        self.clock = None
        assert render_mode is None or render_mode in self.metadata["render_modes"]
        self.render_mode = render_mode
        
        pygame.init()
        
        self.action_space = spaces.Discrete(2)
        
        low = np.array([-1.0, -1.0], dtype=np.float32)
        high = np.array([1.0, 1.0], dtype=np.float32)
        self.observation_space = spaces.Box(low, high, dtype=np.float32)

    # =====================[ TUNE EXPERIMENT PARAMS]===================

    # V2
    def _get_obs(self):

        # RELATIVE POSITION OF BALL
        if self.ball.rect.centerx < self.player.rect.centerx:
            ball_rel_x = -1.0 # LEFT OF PADDLE
        elif self.ball.rect.centerx > self.player.rect.centerx:
            ball_rel_x = 1.0 # RIGHT OF PADDLE
        else:
            ball_rel_x = 0.0 # RIGHT ON TOP OF PADDLE

        # HORIZONTAL MOVEMENT DIRECTION ( Right or left )
        ball_dir_x = 1.0 if self.ball.velocity[0] > 0 else -1.0
        return np.array([ball_rel_x, ball_dir_x], dtype=np.float32)


    def get_reward(self):
        reward = 0
        # Rewards for bouncing off paddle
        if self.ball_bounced_off_paddle:
            reward = 1.0

        # Rewards if ball is close enough to the paddle?????
        distance = abs(self.player.rect.centerx - self.ball.rect.centerx)
        if distance < (bp.PADDLE_WIDTH / 3):
             reward += 0.1
        return reward
    
    # =================================================================

    def _create_bricks(self):
        brick_rows = 5
        bricks_per_row = (bp.SCREEN_WIDTH // (bp.BLOCK_WIDTH + 2))
        for row in range(brick_rows):
            for col in range(bricks_per_row):
                color = bp.BLUE if row % 2 == 0 else bp.RED
                x = col * (bp.BLOCK_WIDTH + 2) + 1
                y = row * (bp.BLOCK_HEIGHT + 2) + 50
                brick = bc.Block(color, x, y)
                self.all_sprites.add(brick)
                self.blocks.add(brick)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        
        self.all_sprites = pygame.sprite.Group()
        self.blocks = pygame.sprite.Group()
        self.balls = pygame.sprite.Group()
        
        self.player = bc.Player()
        self.all_sprites.add(self.player)
        
        self.ball = bc.Ball()
        self.all_sprites.add(self.ball)
        self.balls.add(self.ball)
        
        self.ball.rect.x = (bp.SCREEN_WIDTH // 2) - bp.BALL_RADIUS
        self.ball.rect.y = (bp.SCREEN_HEIGHT // 2) - bp.BALL_RADIUS
        self.ball.velocity = [self.np_random.choice([-5, 5]), -5]
        
        self._create_bricks()
        
        self.score = 0
        self.lives = 1
        self.ball_bounced_off_paddle = False
        
        if self.render_mode == "human":
            # --- UPDATED CALL ---
            self.render()
            
        return self._get_obs(), {"score": self.score}

    def step(self, action):
        if self.render_mode == "human":
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.close()
                    return self._get_obs(), 0, True, True, {"score": self.score}
        
        # TAKE ACTION 0/1 MOVE LEFT/RIGHT
        if action == 0:
            self.player.move_left(15)
        elif action == 1:
            self.player.move_right(15)

        self.all_sprites.update()
        self.ball_bounced_off_paddle = False
        self.ball.bounce_wall()
        
        # BOUNCE OFF PADDLE
        if pygame.sprite.collide_rect(self.ball, self.player) and self.ball.velocity[1] > 0:
            self.ball.velocity[1] *= -1
            self.ball.velocity[0] += self.np_random.uniform(-1.0, 1.0)
            self.ball.velocity[0] = max(-7, min(7, self.ball.velocity[0]))
            self.ball_bounced_off_paddle = True
        
        #  HIT BRICK
        brick_hit_list = pygame.sprite.spritecollide(self.ball, self.blocks, True)
        for brick in brick_hit_list:
            self.ball.velocity[1] *= -1
            self.score += 1
        
        terminated = False
        if self.ball.rect.y > bp.SCREEN_HEIGHT - (bp.BALL_RADIUS * 2):
            self.lives -= 1
            if self.lives <= 0:
                terminated = True
                
        if terminated:
            reward = -1.0
        else:
            reward = self.get_reward()
            
        observation = self._get_obs()
        
        if self.render_mode == "human":
            # --- UPDATED CALL ---
            self.render()

        return observation, reward, terminated, False, {"score": self.score}


    def render(self):
        """
        Implements the gymnasium render() method.
        This is called by check_env and by step/reset.
        """
        if self.render_mode != "human":
            return
        
        # Initialize window and clock on first render call
        if self.screen is None:
            pygame.display.init()
            self.screen = pygame.display.set_mode((bp.SCREEN_WIDTH, bp.SCREEN_HEIGHT))
            pygame.display.set_caption("Breakout RL Env")
        if self.clock is None:
            self.clock = pygame.time.Clock()

        # --- Drawing logic ---
        self.screen.fill(bp.BLACK)
        self.all_sprites.draw(self.screen)
        pygame.display.flip()
        
        # Tick the clock
        self.clock.tick(self.metadata["render_fps"])

    def close(self):
        pygame.quit()