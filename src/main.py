import pygame
import sys
import os


# Initialize Pygame
pygame.init()

# Set up window dimensions
WIDTH, HEIGHT = 1200, 800
window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TeraSand")

images_directory = r"C:\Users\Jacob\Desktop\GitHub Projects\TeraSand\img"
menu_images = {
    
    # Load splash screen and main menu background images
    'splash_screen_image' : pygame.image.load(os.path.join(images_directory, "splash_screen_image.png")),
    'main_menu_background_image' : pygame.image.load(os.path.join(images_directory, "main_menu_background_image.png"))
}

# Function to display splash screen
def show_splash_screen():
    
    # Draw splash screen image
    window.blit(menu_images['splash_screen_image'], (0, 0))
    
    # Draw JakeSublime text in the bottom right
    font = pygame.font.Font(None, 36)
    text = font.render("JakeSublime", True, (255, 255, 255))
    text_rect = text.get_rect(bottomright=(WIDTH - 10, HEIGHT - 10))
    window.blit(text, text_rect)

    pygame.display.flip()
    pygame.time.delay(2000)  # Display for 2 seconds

# Function to display main menu
def show_main_menu():
    
    # Draw main menu background image
    window.blit(menu_images['main_menu_background_image'], (0, 0))

    # Temporary code to display main menu text
    font = pygame.font.Font(None, 36)
    new_game_text = font.render("New Game", True, (255, 255, 255))
    load_game_text = font.render("Load Game", True, (255, 255, 255))
    settings_text = font.render("Settings", True, (255, 255, 255))
    exit_text = font.render("Exit", True, (255, 255, 255))

    # Draw main menu text
    window.blit(new_game_text, (WIDTH // 2 - 50, HEIGHT // 2 - 50))
    window.blit(load_game_text, (WIDTH // 2 - 50, HEIGHT // 2))
    window.blit(settings_text, (WIDTH // 2 - 50, HEIGHT // 2 + 50))
    window.blit(exit_text, (WIDTH // 2 - 50, HEIGHT // 2 + 100))
    
    pygame.display.flip()

# Function to handle main menu events
def handle_main_menu_events():
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        # Add other event handling specific to the main menu

# Function to handle game events
def handle_game_events():
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        # Add other event handling specific to the game world

# Function to handle settings events
def handle_settings_events():
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        # Add other event handling specific to the settings screen



show_splash_screen()
game_state = "main_menu"  # Initial state
while True: # Main game loop
    
    if game_state == "main_menu":
        handle_main_menu_events()
        show_main_menu()

    elif game_state == "game_world":
        handle_game_events()

    elif game_state == "settings":
        handle_settings_events()
        
