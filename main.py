import pygame
import chess

pygame.init()

chess_board = chess.Board()
TILE_SIZE = 80
BOARD_SIZE = 8

WIDTH = TILE_SIZE * BOARD_SIZE
HEIGHT = TILE_SIZE * BOARD_SIZE

LIGHT = (240, 217, 181)
DARK = (181, 136, 99)

SELECTED = (255,0,0)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess")
woosh_sound = pygame.mixer.Sound("assets/woosh.mp3")

def square_to_row_col(square):
    col = ord(square[0]) - ord("a")
    row = 8 - int(square[1])
    return row, col

def row_col_to_square(row, col):
    file = chr(ord("a") + col)
    rank = str(8 - row)
    return file + rank

def mouse_to_square(pos):
    x, y = pos
    col = x // TILE_SIZE
    row = y // TILE_SIZE
    return row_col_to_square(row, col)

def load_piece(path):
    image = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))

pieces = {
    "white-pawn": load_piece("assets/white-pawn.png"),
    "white-rook": load_piece("assets/white-rook.png"),
    "white-knight": load_piece("assets/white-knight.png"),
    "white-bishop": load_piece("assets/white-bishop.png"),
    "white-queen": load_piece("assets/white-queen.png"),
    "white-king": load_piece("assets/white-king.png"),

    "black-pawn": load_piece("assets/black-pawn.png"),
    "black-rook": load_piece("assets/black-rook.png"),
    "black-knight": load_piece("assets/black-knight.png"),
    "black-bishop": load_piece("assets/black-bishop.png"),
    "black-queen": load_piece("assets/black-queen.png"),
    "black-king": load_piece("assets/black-king.png"),
}

board = {
    "a1": "white-rook", "b1": "white-knight", "c1": "white-bishop", "d1": "white-queen",
    "e1": "white-king", "f1": "white-bishop", "g1": "white-knight", "h1": "white-rook",

    "a2": "white-pawn", "b2": "white-pawn", "c2": "white-pawn", "d2": "white-pawn",
    "e2": "white-pawn", "f2": "white-pawn", "g2": "white-pawn", "h2": "white-pawn",

    "a8": "black-rook", "b8": "black-knight", "c8": "black-bishop", "d8": "black-queen",
    "e8": "black-king", "f8": "black-bishop", "g8": "black-knight", "h8": "black-rook",

    "a7": "black-pawn", "b7": "black-pawn", "c7": "black-pawn", "d7": "black-pawn",
    "e7": "black-pawn", "f7": "black-pawn", "g7": "black-pawn", "h7": "black-pawn",
}

selected_square = None

def draw_board():
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            colour = LIGHT if (row + col) % 2 == 0 else DARK
            pygame.draw.rect(
                screen,
                colour,
                (col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            )

def draw_selected_square():
    if selected_square is not None:
        row, col = square_to_row_col(selected_square)
        pygame.draw.rect(
            screen,
            SELECTED,
            (col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE),
            5
        )

def draw_pieces():
    for square, piece_name in board.items():
        row, col = square_to_row_col(square)
        x = col * TILE_SIZE
        y = row * TILE_SIZE
        screen.blit(pieces[piece_name], (x, y))

def move_piece(start_square, end_square):
    global board

    if start_square == end_square:
        return

    move_text = start_square + end_square

    piece = board.get(start_square)

    if piece == "white-pawn" and end_square[1] == "8":
        move_text += "q"

    elif piece == "black-pawn" and end_square[1] == "1":
        move_text += "q"

    move = chess.Move.from_uci(move_text)

    if move in chess_board.legal_moves:
        woosh_sound.play()

        is_castling = chess_board.is_castling(move)

        chess_board.push(move)

        if move.promotion == chess.QUEEN:
            if "white" in board[start_square]:
                board[start_square] = "white-queen"
            else:
                board[start_square] = "black-queen"

        board[end_square] = board[start_square]
        del board[start_square]

        if is_castling:
            if end_square == "g1":
                board["f1"] = board["h1"]
                del board["h1"]

            elif end_square == "c1":
                board["d1"] = board["a1"]
                del board["a1"]

            elif end_square == "g8":
                board["f8"] = board["h8"]
                del board["h8"]

            elif end_square == "c8":
                board["d8"] = board["a8"]
                del board["a8"]

    else:
        print("Illegal move:", start_square, "to", end_square)

def get_legal_moves_for_square(square):
    moves = []

    for move in chess_board.legal_moves:
        if move.uci()[:2] == square:
            moves.append(move.uci()[2:4])

    return moves

def draw_legal_moves():
    if selected_square is None:
        return

    legal_moves = get_legal_moves_for_square(selected_square)

    for square in legal_moves:
        row, col = square_to_row_col(square)

        x = col * TILE_SIZE + TILE_SIZE // 2
        y = row * TILE_SIZE + TILE_SIZE // 2

        pygame.draw.circle(screen, (80, 80, 80), (x, y), 12)

running = True

while running:
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            clicked_square = mouse_to_square(event.pos)

            if selected_square is None:
                if clicked_square in board:
                    selected_square = clicked_square
            else:
                move_piece(selected_square, clicked_square)
                selected_square = None

    draw_board()
    draw_selected_square()
    draw_pieces()
    draw_legal_moves()

    pygame.display.flip()

pygame.quit()