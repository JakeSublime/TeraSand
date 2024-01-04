import pygame
import sys
import os


# Initialize Pygame
pygame.init()

# Set up window dimensions
WIDTH, HEIGHT = 1200, 800
window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TeraSand")
clock = pygame.time.Clock()

images_directory = r"C:\Users\Jacob\Desktop\GitHub Projects\TeraSand\img"
menu_images = {
    
    # Load splash screen and main menu background images
    'splash_screen_image' : pygame.image.load(os.path.join(images_directory, "splash_screen_image.png")),
    'main_menu_background_image' : pygame.image.load(os.path.join(images_directory, "main_menu_background_image.png"))
}

# Create a button class to handle buttons in the menus
class Button:
    def __init__(self, rect, text, text_color, action):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.text_color = text_color
        self.action = action

    def draw(self):
        pygame.draw.rect(window, (200, 200, 200), self.rect)
        font = pygame.font.Font(None, 36)
        text_surface = font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        window.blit(text_surface, text_rect)

    def handle_click(self):
        return self.action

# Chooses what menu to display based on button press
def show_menu(buttons):
    window.blit(menu_images['main_menu_background_image'], (0, 0))

    for button in buttons:
        button.draw()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        elif event.type == pygame.MOUSEBUTTONDOWN:
            for button in buttons:
                if button.rect.collidepoint(event.pos):
                    return button.handle_click()

    return None

# Function to display splash screen
def splash_screen():
    
    # Draw splash screen image
    window.blit(menu_images['splash_screen_image'], (0, 0))
    
    # Draw JakeSublime text in the bottom right
    font = pygame.font.Font(None, 36)
    text = font.render("JakeSublime", True, (255, 255, 255))
    text_rect = text.get_rect(bottomright=(WIDTH - 10, HEIGHT - 10))
    window.blit(text, text_rect)

    pygame.display.flip()
    pygame.time.delay(2000)  # Display for 2 seconds

# Function to handle the main menu
def main_menu():
    buttons = [
                Button((WIDTH // 2 - 50, HEIGHT // 2 - 50, 100, 50), "New Game", (255, 255, 255), "new_game"),
                Button((WIDTH // 2 - 50, HEIGHT // 2, 100, 50), "Load Game", (255, 255, 255), "load_game"),
                Button((WIDTH // 2 - 50, HEIGHT // 2 + 50, 100, 50), "Settings", (255, 255, 255), "settings_menu"),
                Button((WIDTH // 2 - 50, HEIGHT // 2 + 100, 100, 50), "Exit", (255, 255, 255), "exit")
            ]
    return show_menu(buttons)
    
# Function to display new game menu
def new_game():
    buttons = [
        Button((WIDTH // 2 - 50, HEIGHT // 2 - 50, 100, 50), "Start Game", (255, 255, 255), "game_world"),
        Button((WIDTH // 2 - 50, HEIGHT // 2, 100, 50), "Back", (255, 255, 255), "main_menu")
    ]
    return show_menu(buttons)
    
# Function to display load game menu
def load_game():
    print("Load Game Clicked")
    return "main_menu"

# Function to display settings menu
def settings_menu():
    print("Settings Clicked")
    return "main_menu"

# The Game World Object
class GameWorld:
    def __init__(self):
        
        # Set background color
        window.fill((0, 0, 0))

        # Define grid parameters
        self.grid_size = 8  # Size of each grid block in pixels
        self.top_offset = 200  # Top area reserved for material/brush selection
        rows = (HEIGHT - self.top_offset) // self.grid_size
        cols = WIDTH // self.grid_size

        # Create a 2D list to store grid positions
        self.grid = [[{'pos': (col * self.grid_size, self.top_offset + row * self.grid_size), 'color': (0, 0, 70)} for col in range(cols)] for row in range(rows)]
        
        for row in self.grid:
            for cell in row:
                x, y = cell['pos']
                pygame.draw.rect(window, cell['color'], (x, y, self.grid_size, self.grid_size))  # Draw grid cell
                
    def clicked(self, x, y, button):
            
        # Check if the click is within the grid area
        if self.top_offset <= y < HEIGHT:
            
            row = (y - self.top_offset) // self.grid_size
            col = x // self.grid_size

            # Check if it's a left click
            if button == 1:
                self.grid[row][col]['color'] = (128, 128, 128)  # Change color to grey

            # Check if it's a right click
            elif button == 3:
                self.grid[row][col]['color'] = (139, 0, 0)  # Change color to dark red

            # Redraw the updated grid
            for cell in self.grid[row]:
                x, y = cell['pos']
                pygame.draw.rect(window, cell['color'], (x, y, self.grid_size, self.grid_size))  # Draw grid cell

# Main Function
def main():
    splash_screen()
    current_state = "main_menu"  # Initial program state [main_menu, new_game, load_game, setting_menu, game_world, exit]
    game_state = "stopped"  # Initial game state when the program starts
    
    while True: # Main loop
        
        returned_state = current_state
        
        if current_state == "main_menu":
            returned_state = main_menu()
            
        elif current_state == "new_game":
            returned_state = new_game()

        elif current_state == "load_game":
            returned_state = load_game()

        elif current_state == "settings_menu":
            returned_state = settings_menu()

        elif current_state == "game_world":
            
            # If the game is just starting and the game world is currently not running
            if game_state == "stopped":
                print("Starting new game")
                objGameWorld = GameWorld()
                game_state = "running"
            
            for event in pygame.event.get():
            
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                    
                # Checking for key presses
                elif event.type == pygame.KEYDOWN:
                    
                    if event.key == pygame.K_ESCAPE:
                        current_state = "main_menu"
                        game_state = "stopped"
                
                # Checking for mouse presses
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    objGameWorld.clicked(*(event.pos), event.button)

        elif current_state == "exit":
            pygame.quit()
            sys.exit()
            
        if returned_state is not None:
            current_state = returned_state
        
        pygame.display.flip()
        clock.tick(60)
        
if __name__ == "__main__":
    main()
