"""
Menu system for chess game - Game mode and color selection
"""

import pygame

class Button:
    """Simple button class"""
    def __init__(self, x, y, width, height, text, color=(200, 200, 200), text_color=(0, 0, 0)):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.text_color = text_color
        self.hover = False
    
    def draw(self, surface, font):
        """Draw the button"""
        color = tuple(min(c + 30, 255) for c in self.color) if self.hover else self.color
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, (0, 0, 0), self.rect, 2)
        
        text_surf = font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
    
    def is_clicked(self, pos):
        """Check if button is clicked"""
        return self.rect.collidepoint(pos)
    
    def update_hover(self, pos):
        """Update hover state"""
        self.hover = self.rect.collidepoint(pos)


class GameMenu:
    """Main menu for game mode selection"""
    
    WINDOW_WIDTH = 800
    WINDOW_HEIGHT = 600
    
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    DARK_GRAY = (50, 50, 50)
    LIGHT_GRAY = (240, 240, 240)
    
    def __init__(self):
        """Initialize the menu"""
        self.screen = pygame.display.set_mode((self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
        pygame.display.set_caption("Chess 2D - Main Menu")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.title_font = pygame.font.Font(None, 56)
        
        # Menu state
        self.state = "mode_selection"  # mode_selection, color_selection, or done
        self.game_mode = None  # 'pvp' or 'cpu'
        self.player_color = None  # 'white' or 'black' (only used in CPU mode)
        
        self._create_mode_buttons()
        self._create_color_buttons()
    
    def _create_mode_buttons(self):
        """Create game mode selection buttons"""
        button_width = 300
        button_height = 80
        button_x = (self.WINDOW_WIDTH - button_width) // 2
        button_y_1 = 200
        button_y_2 = 320
        
        self.pvp_button = Button(button_x, button_y_1, button_width, button_height, 
                                  "Player vs Player", (100, 200, 100), (255, 255, 255))
        self.cpu_button = Button(button_x, button_y_2, button_width, button_height, 
                                 "Player vs CPU", (100, 150, 200), (255, 255, 255))
    
    def _create_color_buttons(self):
        """Create color selection buttons"""
        button_width = 200
        button_height = 80
        button_x_1 = 100
        button_x_2 = self.WINDOW_WIDTH - button_width - 100
        button_y = 300
        
        self.white_button = Button(button_x_1, button_y, button_width, button_height, 
                                    "Play as White", (220, 220, 220), (0, 0, 0))
        self.black_button = Button(button_x_2, button_y, button_width, button_height, 
                                    "Play as Black", (50, 50, 50), (255, 255, 255))
    
    def handle_click(self, pos):
        """Handle button clicks"""
        if self.state == "mode_selection":
            if self.pvp_button.is_clicked(pos):
                self.game_mode = "pvp"
                self.state = "done"
                return True
            elif self.cpu_button.is_clicked(pos):
                self.game_mode = "cpu"
                self.state = "color_selection"
        
        elif self.state == "color_selection":
            if self.white_button.is_clicked(pos):
                self.player_color = "white"
                self.state = "done"
                return True
            elif self.black_button.is_clicked(pos):
                self.player_color = "black"
                self.state = "done"
                return True
        
        return False
    
    def update(self, mouse_pos):
        """Update menu state"""
        if self.state == "mode_selection":
            self.pvp_button.update_hover(mouse_pos)
            self.cpu_button.update_hover(mouse_pos)
        elif self.state == "color_selection":
            self.white_button.update_hover(mouse_pos)
            self.black_button.update_hover(mouse_pos)
    
    def draw(self):
        """Draw the menu"""
        self.screen.fill(self.DARK_GRAY)
        
        if self.state == "mode_selection":
            # Draw title
            title = self.title_font.render("Chess 2D", True, self.WHITE)
            title_rect = title.get_rect(center=(self.WINDOW_WIDTH // 2, 80))
            self.screen.blit(title, title_rect)
            
            # Draw subtitle
            subtitle = self.font.render("Select Game Mode", True, self.LIGHT_GRAY)
            subtitle_rect = subtitle.get_rect(center=(self.WINDOW_WIDTH // 2, 140))
            self.screen.blit(subtitle, subtitle_rect)
            
            # Draw buttons
            self.pvp_button.draw(self.screen, self.font)
            self.cpu_button.draw(self.screen, self.font)
        
        elif self.state == "color_selection":
            # Draw title
            title = self.title_font.render("Chess 2D", True, self.WHITE)
            title_rect = title.get_rect(center=(self.WINDOW_WIDTH // 2, 80))
            self.screen.blit(title, title_rect)
            
            # Draw subtitle
            subtitle = self.font.render("Select Your Piece Color", True, self.LIGHT_GRAY)
            subtitle_rect = subtitle.get_rect(center=(self.WINDOW_WIDTH // 2, 140))
            self.screen.blit(subtitle, subtitle_rect)
            
            # Draw color explanation
            explanation = self.font.render("White moves first. Black moves second.", True, self.LIGHT_GRAY)
            explanation_rect = explanation.get_rect(center=(self.WINDOW_WIDTH // 2, 220))
            self.screen.blit(explanation, explanation_rect)
            
            # Draw buttons
            self.white_button.draw(self.screen, self.font)
            self.black_button.draw(self.screen, self.font)
        
        pygame.display.flip()
    
    def run(self):
        """Run the menu loop"""
        running = True
        while running and self.state != "done":
            mouse_pos = pygame.mouse.get_pos()
            self.update(mouse_pos)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None  # User quit without selecting
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if self.handle_click(event.pos):
                        running = False
            
            self.draw()
            self.clock.tick(60)
        
        if self.state == "done":
            return {
                'mode': self.game_mode,
                'player_color': self.player_color
            }
        return None
