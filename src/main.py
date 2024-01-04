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

# Function to run and display the game world
def game_world():
    print("Start New Game Clicked")
    return "main_menu"

# Main Function
def main():
    splash_screen()
    current_state = "main_menu"  # Initial game state [main_menu, new_game, load_game, setting_menu, game_world, exit]
    
    while True: # Main game loop
        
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
            returned_state = game_world()

        elif current_state == "exit":
            pygame.quit()
            sys.exit()
            
        if returned_state is not None:
            current_state = returned_state
        
        pygame.display.flip()
        clock.tick(60)
        
if __name__ == "__main__":
    main()
