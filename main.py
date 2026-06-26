import sys

import chess
import chess.engine
import pygame
from pygame.event import get

# Constants
WIDTH, HEIGHT = 512, 512
DIMENSION = 8
SQ_SIZE = WIDTH // DIMENSION
COLORS = [pygame.Color("#eeeed2"), pygame.Color("#769656")]

# stockfish config
STOCKFISH_PATH = "stockfish/stockfish"
AI_COLOR = chess.BLACK


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Python-Chess + Pygame")
    clock = pygame.time.Clock()

    # Initialize python-chess engine backend
    board = chess.Board()
    selected_square = None  # store destinations across frame
    valid_destinations = []
    game_logged = False

    # stockfish integration
    try:
        engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)
    except FileNotFoundError:
        print(f"Error: stockfish not found at {STOCKFISH_PATH}")
        pygame.quit()
        sys.exit()

    while True:
        # Check game over status after the move
        if board.is_game_over():
            if not game_logged:
                print(f"Game Over! Result: {board.result()}")
                game_logged = True

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    engine.quit()
                    pygame.quit()
                    sys.exit()

            draw_board(screen, board)
            pygame.display.flip()
            clock.tick(30)
            continue

        # stockfish turn
        if board.turn == AI_COLOR:
            draw_board(screen, board)
            pygame.display.flip()

            # query for the best move (0.1 seconds to think)
            result = engine.play(board, chess.engine.Limit(time=0.1))
            board.push(result.move)

            # reset selection states just in case the user is clicking around
            selected_square = None
            valid_destinations = []
            continue  # skip event loop and redraw

        # human turn
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                engine.quit()
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN and board.turn != AI_COLOR:
                location = pygame.mouse.get_pos()  # (x, y) coordinates
                col = location[0] // SQ_SIZE
                row = 7 - (
                    location[1] // SQ_SIZE
                )  # Flip row because pygame (0,0) is top-left
                square = chess.square(col, row)

                if selected_square is None:
                    # Select a piece if the square belongs to active player
                    piece = board.piece_at(square)
                    if piece and piece.color == board.turn:
                        selected_square = square
                        # generate and cache legal destinations on click
                        valid_destinations = [
                            m.to_square
                            for m in board.legal_moves
                            if m.from_square == selected_square
                        ]
                else:
                    # handle pawn promotion
                    piece = board.piece_at(selected_square)
                    is_pawn = piece and piece.piece_type == chess.PAWN
                    is_promo_rank = row == 7 or row == 0

                    if is_pawn and is_promo_rank:
                        move = chess.Move(
                            selected_square, square, promotion=chess.QUEEN
                        )
                    else:
                        move = chess.Move(selected_square, square)

                    # draw the highlight for the valid moves
                    if move in board.legal_moves:
                        board.push(move)

                    selected_square = None  # Reset selection
                    valid_destinations = []

        # Draw the board and pieces
        draw_board(screen, board)

        # overlay the highlight over the base board if a piece is selected
        if selected_square is not None:
            sx, sy = get_screen_coords(selected_square)
            select_surface = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
            select_surface.fill((255, 255, 0, 100))
            screen.blit(select_surface, (sx, sy))

            # highlight all valid destinations squares (green tint)
            for dest_square in valid_destinations:
                x, y = get_screen_coords(dest_square)
                highlight_surface = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
                highlight_surface.fill((0, 255, 0, 100))
                screen.blit(highlight_surface, (x, y))

        pygame.display.flip()
        clock.tick(30)


def draw_board(screen, board):
    # Use standard system font for piece letters
    font = pygame.font.SysFont("Courier", 32, bold=True)

    for r in range(DIMENSION):
        for c in range(DIMENSION):
            # Draw Squares
            color = COLORS[((r + c) % 2)]
            pygame.draw.rect(
                screen,
                color,
                pygame.Rect(c * SQ_SIZE, (7 - r) * SQ_SIZE, SQ_SIZE, SQ_SIZE),
            )

            # Draw Pieces using python-chess mapping
            square = chess.square(c, r)
            piece = board.piece_at(square)
            if piece is not None:
                # Get unicode or standard character representation
                text_surface = font.render(
                    piece.symbol(),
                    True,
                    pygame.Color("black")
                    if piece.color == chess.BLACK
                    else pygame.Color("blue"),
                )
                text_rect = text_surface.get_rect(
                    center=(
                        c * SQ_SIZE + SQ_SIZE // 2,
                        (7 - r) * SQ_SIZE + SQ_SIZE // 2,
                    )
                )
                screen.blit(text_surface, text_rect)


def get_screen_coords(chess_square):
    # convert chess square coordinates
    file = chess.square_file(chess_square)
    rank = chess.square_rank(chess_square)

    # invert rank because chess start from bottom
    x = file * SQ_SIZE
    y = (7 - rank) * SQ_SIZE

    return x, y


if __name__ == "__main__":
    main()
