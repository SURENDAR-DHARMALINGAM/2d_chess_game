"""
Chess 2D Game - Main Entry Point
A simple chess game built with pygame
"""

import pygame
import sys
from menu import GameMenu
from game import ChessGame

def main():
    # Initialize pygame
    pygame.init()
    
    # Show menu to get game settings
    menu = GameMenu()
    settings = menu.run()
    
    if settings is None:
        # User quit from menu
        pygame.quit()
        sys.exit()
    
    # Create and run the game with selected settings
    game = ChessGame(
        game_mode=settings['mode'],
        player_color=settings.get('player_color')
    )
    game.run()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
