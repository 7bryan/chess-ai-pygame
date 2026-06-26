# Chess AI - Pygame Desktop App 

A responsive, interactive desktop chess game built in pure Python using **Pygame** for the graphical interface and **python-chess** for move validation. Play as White against a local **Stockfish AI** engine running dynamically in the background!

## Features
* Full chess ruleset validation (including castling, en passant, and pawn promotion).
* Integrated Stockfish engine opponent with a adjustable thinking-time limits.
* Visual move assistance (highlights selected pieces and displays valid destination squares).
* Safe thread and resource management to prevent engine ghost processes on quit.

## Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/7bryan/chess-ai-pygame
cd chess-ai-pygame
