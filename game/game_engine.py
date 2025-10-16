import pygame
import sys
import time
from .paddle import Paddle
from .ball import Ball

# Game Engine
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

class GameEngine:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.paddle_width = 10
        self.paddle_height = 100

        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ball = Ball(width // 2, height // 2, 7, 7, width, height)

        self.player_score = 0
        self.ai_score = 0
        self.font = pygame.font.SysFont("Arial", 30)
        self.game_over_font = pygame.font.SysFont("Arial", 60)
        self.menu_font = pygame.font.SysFont("Arial", 40)

        self.winning_score = 5  # Default: Best of 5 (first to 5)

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.player.move(-10, self.height)
        if keys[pygame.K_s]:
            self.player.move(10, self.height)

    def update(self):
        """Update ball, paddles, and check for scoring."""
        self.ball.move()
        self.ball.check_collision(self.player, self.ai)

        # Score updates
        if self.ball.x <= 0:
            self.ai_score += 1
            self.ball.reset()
        elif self.ball.x + self.ball.width >= self.width:
            self.player_score += 1
            self.ball.reset()

        # Move AI paddle automatically
        self.ai.auto_track(self.ball, self.height)

    def render(self, screen):
        """Render game elements and scores."""
        screen.fill(BLACK)
        pygame.draw.rect(screen, WHITE, self.player.rect())
        pygame.draw.rect(screen, WHITE, self.ai.rect())
        pygame.draw.ellipse(screen, WHITE, self.ball.rect())
        pygame.draw.aaline(screen, WHITE, (self.width // 2, 0), (self.width // 2, self.height))

        # Draw scores
        player_text = self.font.render(str(self.player_score), True, WHITE)
        ai_text = self.font.render(str(self.ai_score), True, WHITE)
        screen.blit(player_text, (self.width // 4, 20))
        screen.blit(ai_text, (self.width * 3 // 4, 20))

    def check_game_over(self, screen):
        """Display winner message if someone reaches the winning score."""
        winner_text = None

        if self.player_score >= self.winning_score:
            winner_text = "Player Wins!"
        elif self.ai_score >= self.winning_score:
            winner_text = "AI Wins!"

        if winner_text:
            self.show_game_over_menu(screen, winner_text)

    def show_game_over_menu(self, screen, winner_text):
        """Show winner and replay options."""
        # Display winner
        screen.fill(BLACK)
        title_surface = self.game_over_font.render(winner_text, True, WHITE)
        title_rect = title_surface.get_rect(center=(self.width // 2, self.height // 3))
        screen.blit(title_surface, title_rect)

        # Display options
        options = [
            "Press 3 for Best of 3",
            "Press 5 for Best of 5",
            "Press 7 for Best of 7",
            "Press ESC to Exit",
        ]
        for i, text in enumerate(options):
            opt_surface = self.menu_font.render(text, True, WHITE)
            opt_rect = opt_surface.get_rect(center=(self.width // 2, self.height // 2 + i * 50))
            screen.blit(opt_surface, opt_rect)

        pygame.display.flip()

        # Wait for valid key input
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_3:
                        self.start_new_match(screen, 3)
                        waiting = False
                    elif event.key == pygame.K_5:
                        self.start_new_match(screen, 5)
                        waiting = False
                    elif event.key == pygame.K_7:
                        self.start_new_match(screen, 7)
                        waiting = False
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()

    def start_new_match(self, screen, target_score):
        """Reset scores and ball for a new match."""
        self.player_score = 0
        self.ai_score = 0
        self.winning_score = target_score
        self.ball.reset()

        # Flash screen to indicate restart
        screen.fill(BLACK)
        text = self.font.render(f"Starting Best of {target_score}...", True, WHITE)
        rect = text.get_rect(center=(self.width // 2, self.height // 2))
        screen.blit(text, rect)
        pygame.display.flip()
        time.sleep(1)
