# Chess 2D Game

A simple chess game built with Python and pygame.

## Features

- Full chess board representation with starting positions
- All piece types with correct movement rules:
  - Pawns: Forward movement and diagonal captures
  - Knights: L-shaped movements
  - Bishops: Diagonal movements
  - Rooks: Straight movements
  - Queens: Combination of rook and bishop
  - Kings: One square in any direction
- Click-based piece selection and movement
- Visual highlights for selected pieces and valid moves
- Turn-based gameplay (White starts)

## Requirements

- Python 3.7+
- pygame 2.1.0+

## Setup Instructions

### Step 1: Check if Python is Installed

Check your Python version by running:

```bash
python --version
```

or

```bash
python3 --version
```

If Python is not installed, download it from [python.org](https://www.python.org/downloads/) (Python 3.7 or higher required).

### Step 2: Prepare the Project Files

1. Copy the entire project folder to your desired location on the new device
2. Ensure the `assets/` folder with chess piece images is included
3. Open a terminal/command prompt in the project folder

### Step 3: Install Dependencies

Navigate to the project folder and run:

```bash
pip install -r requirements.txt
```

This will install pygame and any other required packages.

### Step 4: Run the Game

Execute the game with:

```bash
python main.py
```

## How to Play

1. The game window will open with a menu to select game mode
2. Click on a piece to select it (must be your color)
3. Click on a highlighted square to move the piece
4. Press 'R' to reset the game at any time

## Controls

- **Left Click**: Select piece or move to highlighted square
- **R Key**: Reset game
- **Close Window**: Exit game

## Game Rules

- White moves first
- Players alternate turns
- Each piece has specific movement rules (standard chess rules)
- Click on a piece of your color to see valid moves highlighted

## Project Structure

- `main.py`: Entry point of the game
- `game.py`: Main game class with pygame rendering
- `board.py`: Board representation and piece logic
- `requirements.txt`: Python dependencies

## Future Enhancements

- Game state persistence
- Sound effects and animations
