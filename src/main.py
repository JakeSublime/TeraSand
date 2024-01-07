import pygame
import sys
import os
import random

from materials import materials_list
from fluids import fluids_list
from things import things_list

pygame.init()

WIDTH, HEIGHT = 1200, 800
window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TeraSand")
clock = pygame.time.Clock()
default_simulation_speed = 120

images_directory = r"C:\Users\Jacob\Desktop\GitHub Projects\TeraSand\img"
menu_images = {
    
    # Load splash screen and main menu background images
    'splash_screen_image' : pygame.image.load(os.path.join(images_directory, "splash_screen_image.png")),
    'main_menu_background_image' : pygame.image.load(os.path.join(images_directory, "main_menu_background_image.png"))
}

# This button class handles the construction of buttons
class Button:
    
    def __init__(self, button_rect, button_text=None, button_text_color=(120,120,120), button_action=None, button_color=(60,60,60)):
        self.rect = pygame.Rect(button_rect)
        self.text = button_text
        self.text_color = button_text_color
        self.action = button_action
        self.button_color = button_color

    def draw(self):
        pygame.draw.rect(window, self.button_color, self.rect)
        if self.text != None:
            font = pygame.font.Font(None, 36)
            text_surface = font.render(self.text, True, self.text_color)
            text_rect = text_surface.get_rect(center=self.rect.center)
            window.blit(text_surface, text_rect)

    def handle_click(self):
        return self.action

# This slider class handles the construction of sliders
class Slider:
    
    def __init__(self, slider_rect, slider_min_val=0, slider_max_val=1, slider_initial_value=0, slider_color=(120,120,120), slider_background_color=(25,25,25)):
        self.rect = pygame.Rect(slider_rect)
        self.min_val = slider_min_val
        self.max_val = slider_max_val
        self.value = slider_initial_value
        self.slider_color = slider_color
        self.slider_background_color = slider_background_color
        
    def draw(self):
        pygame.draw.rect(window, self.slider_color, self.rect)
        percentage = (self.value - self.min_val) / (self.max_val - self.min_val)
        slider_rect = pygame.Rect(self.rect.x, self.rect.y, int(self.rect.width * percentage), self.rect.height)
        pygame.draw.rect(window, self.slider_background_color, slider_rect)
        
    def handle_click(self, x, y):
        percentage = (x - self.rect.x) / self.rect.width
        exact_value = self.min_val + percentage * (self.max_val - self.min_val)
        rounded_value = round(exact_value)
        self.value = max(self.min_val, min(self.max_val, rounded_value))  # Ensure the value is within the valid range
        self.draw()
        return self.value

# Detects if there is a click to any buttons sent to the function
def button_click_detection(buttons, mouse_pos_cur):

    for button in buttons:
        if button.rect.collidepoint(mouse_pos_cur):
            handle_click = button.handle_click()
            return handle_click

    return None

# Function to display the splash screen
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
    
    # Draw Main Menu Image
    window.blit(menu_images['main_menu_background_image'], (0, 0))
    
    buttons = [
                Button((WIDTH // 2 - 50, HEIGHT // 2 - 50, 100, 50), "New Game", (255, 255, 255), "new_game"),
                Button((WIDTH // 2 - 50, HEIGHT // 2, 100, 50), "Load Game", (255, 255, 255), "load_game"),
                Button((WIDTH // 2 - 50, HEIGHT // 2 + 50, 100, 50), "Settings", (255, 255, 255), "settings_menu"),
                Button((WIDTH // 2 - 50, HEIGHT // 2 + 100, 100, 50), "Exit", (255, 255, 255), "exit")
            ]
    
    for button in buttons:
        button.draw()
        
    return buttons
    
# Function to display the new game menu
def new_game():
    
    # Draw Main Menu Image
    window.blit(menu_images['main_menu_background_image'], (0, 0))
    
    buttons = [
        Button((WIDTH // 2 - 50, HEIGHT // 2 - 50, 100, 50), "Start Game", (255, 255, 255), "game_world"),
        Button((WIDTH // 2 - 50, HEIGHT // 2, 100, 50), "Back", (255, 255, 255), "main_menu")
    ]
    
    for button in buttons:
        button.draw()
    
    return buttons

# Function to display the load game menu
def load_game():
    print("Load Game Clicked")
    return "main_menu"

# Function to display the settings menu
def settings_menu():
    print("Settings Clicked")
    return "main_menu"

# The pause menu
def pause_menu():
    
    buttons = [
            Button((WIDTH//2 - 25, HEIGHT//2 - 15, 50, 20), "Return", button_action='return'),
            Button((WIDTH//2 - 25, HEIGHT//2 + 15, 50, 20), "Quit", button_action='quit')
    ]

    for button in buttons:
        button.draw()
        
    return buttons

# The Game World Object
class GameWorld:
    
    # This is the initialization for the GameWorld, builds all relevant elements
    def __init__(self, simulation_speed, user_events):
        self.simulation_speed = simulation_speed
        self.user_events = user_events
        
        # Set background color
        window.fill((0, 0, 0))

        # Define grid parameters
        self.grid_size = 8  # Size of each grid block in pixels
        self.top_offset = 200  # Top area reserved for material/brush selection
        rows = (HEIGHT - self.top_offset) // self.grid_size
        cols = WIDTH // self.grid_size
        
        self.selected_item_left = None
        self.selected_item_right = None
        self.brush_size = 0
        
        self.game_click = [False, False, False] # This is a variable that carries over to check if the game world window was last clicked on to prevent accidental dragging of objects (namely from the pause menu)
        
        # This is to keep track of game time, to perform certain actions based on time passed
        self.ticks = 0
        
        # Sets initial gravity attributes
        self.gravity = {'strength': 15, 'direction': 'down'}

        # Create a 2D list to store grid positions
        self.grid = [[{'pos': (col * self.grid_size, self.top_offset + row * self.grid_size), 'color': (0, 0, 70), 'contains': None} for col in range(cols)] for row in range(rows)]
        
        for row in self.grid:
            for cell in row:
                x, y = cell['pos']
                pygame.draw.rect(window, cell['color'], (x, y, self.grid_size, self.grid_size))  # Draw grid cell
                
        
        # Draw materials buttons
        material_buttons = [
            Button((i * 50 + 25, 0 + 25, 20, 20), button_color=material['color'], button_action=material)
            for i, material in enumerate(materials_list)
        ]

        # Draw fluids buttons
        fluid_buttons = [
            Button((i * 50 + 25, 50 + 25, 20, 20), button_color=fluid['color'], button_action=fluid)
            for i, fluid in enumerate(fluids_list)
        ]

        # Draw things buttons
        thing_buttons = [
            Button((i * 50 + 25, 100 + 25, 20, 20), button_color=thing['color'], button_action=thing)
            for i, thing in enumerate(things_list)
        ]
        
        #  Draw adjustment sliders
        self.sliders = {
            
            # Slider for brush size
            'brush_size_slider': Slider((WIDTH - 200, 30, 150, 20), 0, 5, 0), 
            
            # Slider for gravity strength
            'gravity_strength_slider': Slider((WIDTH - 200, 60, 150, 20), 1, self.simulation_speed, self.gravity['strength']), 
            
            # Slider for simulation speed
            'simulation_speed_slider': Slider((WIDTH - 200, 90, 150, 20), 5, 300, self.simulation_speed)
        }
        
        #  Assigning all buttons to a common location
        self.buttons = [
            *material_buttons, *fluid_buttons, *thing_buttons
        ]
        
        #  Draw all GUI sliders to the screen
        for _, slider in self.sliders.items():
            slider.draw()
        
        #  Draw all materials/fluids/things buttons on the gui area
        for button in self.buttons:
            button.draw()
       
    # This handles checking for user events in the game world or the game gui      
    def user_event(self):
            
        #  Check if the click is in the gui area
        if self.top_offset >= self.user_events['mouse_pos'][1]:
            
            # This handles user interaction with the gui buttons
            for button in self.buttons:
                if button.rect.collidepoint(self.user_events['mouse_pos']):
                    for mouse_button in self.user_events['mouse_buttons']:
                        if mouse_button == 'down':
                            result = button.handle_click()
                            if self.user_events['mouse_buttons'][0] == 'down':
                                print('left mouse selected: ', result)
                                self.selected_item_left = result
                            elif self.user_events['mouse_buttons'][2] == 'down':
                                print('right mouse selected: ', result)
                                self.selected_item_right = result
                            else:
                                pass
            
            # This handles the user interaction with the gui sliders
            for slider_name, slider in self.sliders.items():
                if slider.rect.collidepoint(self.user_events['mouse_pos']):
                    for mouse_button in self.user_events['mouse_buttons']:
                        if mouse_button == 'down':
                            result = slider.handle_click(*(self.user_events['mouse_pos']))
                            if slider_name == 'brush_size_slider':
                                self.brush_size = result
                            elif slider_name == 'gravity_strength_slider':
                                self.gravity['strength'] = result
                            elif slider_name == 'simulation_speed_slider':
                                return {'simulation_speed': result}
        
        # Check if the click is within the grid area
        elif self.top_offset < self.user_events['mouse_pos'][1]:
            
            row = (self.user_events['mouse_pos'][1] - self.top_offset) // self.grid_size
            col = self.user_events['mouse_pos'][0] // self.grid_size

            # Function to check if a cell is within the brush area
            def is_within_brush(i, j):
                return (
                    abs(i - row) + abs(j - col) <= self.brush_size and  # Vertical diamond condition
                    0 <= i < len(self.grid) and 0 <= j < len(self.grid[i])  # Within grid bounds
                )

            # This checks if dragging can happen, setting self.game_click[mouseButton] to true if it took place within the game world
            for i, mouse_button in enumerate(self.user_events['mouse_buttons']):
                if mouse_button == 'down':
                    self.game_click[i] = True
                elif not mouse_button or mouse_button == 'up':
                    self.game_click[i] = False
            
            # Check if it's a left click
            if self.user_events['mouse_buttons'][0] == 'down' or self.user_events['mouse_buttons'][0] == 'hold' and self.game_click[0]:
                if self.selected_item_left is not None:
                    for i in range(len(self.grid)):
                        for j in range(len(self.grid[i])):
                            if is_within_brush(i, j):
                                self.grid[i][j]['contains'] = self.selected_item_left

            # Check if it's a right click
            elif self.user_events['mouse_buttons'][2] == 'down' or self.user_events['mouse_buttons'][2] == 'hold' and self.game_click[2]:
                if self.selected_item_right is not None:
                    for i in range(len(self.grid)):
                        for j in range(len(self.grid[i])):
                            if is_within_brush(i, j):
                                self.grid[i][j]['contains'] = self.selected_item_right
            
            else: 
                pass
    
    # Where all game physics happens
    def update(self, simulation_speed):
        self.simulation_speed = simulation_speed
        self.ticks += 1  # Increment the ticks counter, essentially our time kepper

        # Gravity handling for materials, happens every gravity['strength'] ticks
        if self.ticks % self.gravity['strength'] == 0:
            
            # We reverse the direction in which we read the rows so we start from the bottom of the screen, to assist in the illusion of gravity
            for row in reversed(range(len(self.grid))):
                
                # Randomization of the columns in a row gives a more realistic feel to the falling objects
                columns = list(range(len(self.grid[row])))
                random.shuffle(columns)
                for col in columns:
                    
                    # This is the section of the physics engine that calculates the physics of 'loose' materials
                    if self.grid[row][col]['contains'] != None and self.grid[row][col]['contains']['stability'] == 'loose':
                            
                        # This check is to ensure that when loose objects are about to path off the bottom of the screen, they are deleted
                        if row + 1 < len(self.grid):
                            
                            # Check if the cell below is empty. And, if empty: 
                            if self.grid[row + 1][col]['contains'] == None:
                                
                                # Swap empty grid 'contains' with current 'loose' object's grid's 'contains', simulating falling 1 grid
                                self.grid[row][col]['contains'], self.grid[row + 1][col]['contains'] = self.grid[row + 1][col]['contains'], self.grid[row][col]['contains']
                                continue
                            
                            # Else if the cell below is not empty, check if the cell is stable or not. If stable, stop moving. If not:
                            elif self.grid[row + 1][col]['contains']['stability'] != 'stable':
                                
                                # Randomly choose -1 (left) or 1 (right)
                                diagonal_direction = random.choice([-1, 1])
                                
                                # This check makes sure object is not against the left side of the screen, and delete it accordingly, if necessary
                                if col == 0:
                                    if self.grid[row + 1][col + 1] != None:
                                        self.grid[row][col]['contains'] = None
                                        continue
                                    elif self.grid[row + 1][col + 1] == None:
                                        self.grid[row][col]['contains'], self.grid[row + 1][col + 1]['contains'] = self.grid[row + 1][col + 1]['contains'], self.grid[row][col]['contains']
                                        continue
                                
                                # This check makes sure object is not against the right side of the screen, and delete it accordingly, if necessary
                                elif col == len(self.grid[row]) - 1:
                                    if self.grid[row + 1][col - 1] != None:
                                        self.grid[row][col]['contains'] = None
                                        continue
                                    elif self.grid[row + 1][col - 1] == None:
                                        self.grid[row][col]['contains'], self.grid[row + 1][col - 1]['contains'] = self.grid[row + 1][col - 1]['contains'], self.grid[row][col]['contains']
                                        continue
                                    
                                # And this is the final physics logic to handle random direction selection if an object is not against the edge of the screen
                                else: 
                                    if self.grid[row + 1][col - diagonal_direction]['contains'] is None:
                                        self.grid[row][col]['contains'], self.grid[row + 1][col - diagonal_direction]['contains'] = self.grid[row + 1][col - diagonal_direction]['contains'], self.grid[row][col]['contains']
                                        continue
                                    elif self.grid[row + 1][col + diagonal_direction]['contains'] is None:
                                        self.grid[row][col]['contains'], self.grid[row + 1][col + diagonal_direction]['contains'] = self.grid[row + 1][col + diagonal_direction]['contains'], self.grid[row][col]['contains']
                                        continue
                        
                        # If there is not a grid below, delete object
                        else: 
                            self.grid[row][col]['contains'] = None
                        
        #Redraw the new grid after all physics have happened
        for row in self.grid:
            for cell in row:
                if cell['contains'] == None:
                    x, y = cell['pos']
                    pygame.draw.rect(window, cell['color'], (x, y, self.grid_size, self.grid_size))
                elif cell['contains'] != None:
                    x, y = cell['pos']
                    pygame.draw.rect(window, cell['contains']['color'], (x, y, self.grid_size, self.grid_size))
      
# Main Function containing the main loop
def main(default_simulation_speed):
    
    # Run that juicy spash screen
    splash_screen()
    
    current_state = "main_menu"  # Initial program state [main_menu, new_game, load_game, setting_menu, game_world, exit]
    game_state = "stopped"  # Initial game state when the program starts
    simulation_speed = default_simulation_speed
    paused = False
    
    user_events = {
        'pygame_events' : [],
        'key_states' : {},
        'mouse_buttons' : [False, False, False],
        'mouse_pos' : [0, 0]
    }
    
    while True: # Main loop
        
        # Catch quitting the game first and foremost
        for event in user_events['pygame_events']:
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
        
        # Statements for recording the current information about the mouse and keyboard
        user_events['pygame_events'] = pygame.event.get()
        user_events['mouse_pos'] = pygame.mouse.get_pos()
               
        # This checks for any mouse buttons that were previously in the 'down' or 'up' positions, and changes them to 'hold' or False respectively
        for i, mouse_button in enumerate(user_events['mouse_buttons']):
            
            # If a mouse button is being held down
            if user_events['mouse_buttons'][i] == 'down':
                user_events['mouse_buttons'][i] = 'hold'
                
            # And this clears the button
            elif user_events['mouse_buttons'][i] == 'up':
                user_events['mouse_buttons'][i] = False
               
        # This records all mouse button press and release events
        for event in user_events['pygame_events']:
            
            if event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.MOUSEBUTTONUP:
                mouse_button = event.button - 1
            
                # If a mouse button has been freshly pressed
                if user_events['mouse_buttons'][mouse_button] == False:
                    user_events['mouse_buttons'][mouse_button] = 'down'
                
                # If a mouse button has been freshly un-pressed
                elif user_events['mouse_buttons'][mouse_button] == 'hold':
                    user_events['mouse_buttons'][mouse_button] = 'up'
            
        # This checks for any KB keys that were previously in the 'down' or 'up' positions, and changes them to 'hold' or False respectively
        for kb_key in user_events['key_states']:
            
            # If a key is being held down
            if user_events['key_states'][kb_key] == 'down':
                user_events['key_states'][kb_key] = 'hold'
            
            # And this clears the key
            elif user_events['key_states'][kb_key] == 'up':
                user_events['key_states'][kb_key] = False
        
        # This records all KB press and release events
        for event in user_events['pygame_events']:
            
            if event.type == pygame.KEYDOWN or event.type == pygame.KEYUP:
                kb_key_code = pygame.key.name(event.key)
                kb_key = pygame.key.key_code(kb_key_code)

                # If a key has been freshly pressed
                if event.type == pygame.KEYDOWN and kb_key not in user_events['key_states'] or event.type == pygame.KEYDOWN and not user_events['key_states'][kb_key]:
                    user_events['key_states'][kb_key] = 'down'

                # If a key has been freshly un-pressed
                elif event.type == pygame.KEYUP and user_events['key_states'][kb_key] == 'hold':
                    user_events['key_states'][kb_key] = 'up'
        
        
        # The code that handles the main menu screen
        if current_state == "main_menu":
            buttons = main_menu()
            for mouse_button in user_events['mouse_buttons']:
                if mouse_button == 'down':
                    result = button_click_detection(buttons, user_events['mouse_pos'])
                    if result:
                        current_state = result
            
        # The code that handles the new game screen
        elif current_state == "new_game":
            buttons = new_game()
            for mouse_button in user_events['mouse_buttons']:
                if mouse_button == 'down':
                    result = button_click_detection(buttons, user_events['mouse_pos'])
                    if result:
                        current_state = result

        # The code that handles the load game screen
        elif current_state == "load_game":
            current_state = load_game()

        # The code that handles the settings screen
        elif current_state == "settings_menu":
            current_state = settings_menu()

        # This is the code that handles the GameWorld object and oversees everything that is the actual game
        elif current_state == "game_world":
            
            # This is the in game pause menu, the game stops when you press escape
            if paused:
                
                buttons = pause_menu()
                
                # This handles KB key presses while the game world is paused
                for kb_key in user_events['key_states']:
                    
                    if pygame.K_ESCAPE in user_events['key_states']: 
                        
                        if user_events['key_states'][kb_key] == 'down':
                            paused = False
                        
                # This handles mouse button presses while the game world is paused
                for mouse_button in user_events['mouse_buttons']:
                    
                    if mouse_button == 'down':
                        result = button_click_detection(buttons, user_events['mouse_pos'])
                        if result is not None:
                            
                            if result == 'quit':
                                current_state = "main_menu"
                                game_state = "stopped"
                                paused = False
                            
                            elif result == 'return':
                                paused = False
            
            # The game runs here while not paused via escape key
            elif not paused:
                
                # If the game is just starting and the game world is currently not running
                if game_state == "stopped":
                    print("Starting new game")
                    objGameWorld = GameWorld(simulation_speed, user_events)
                    game_state = "running"
                else:
                    objGameWorld.update(simulation_speed)
                
                # This handles KB key presses while the game world is unpaused
                for kb_key in user_events['key_states']:
                    
                    if pygame.K_ESCAPE in user_events['key_states']: 
                        
                        if user_events['key_states'][kb_key] == 'down':
                            paused = True
                            
                    # If key is not esc key, send event to gameworld
                    else:
                        result = objGameWorld.user_event() 
                        if result is not None:
                            if 'simulation_speed' in result:
                                simulation_speed = result['simulation_speed']
                
                # This handles mouse button presses while the game is unpaused
                for mouse_button in user_events['mouse_buttons']:
                    if mouse_button:
                        result = objGameWorld.user_event() 
                        if result is not None:
                            if 'simulation_speed' in result:
                                simulation_speed = result['simulation_speed']

        # This simply catches if you press the exit button from the main menu
        elif current_state == "exit":
            pygame.quit()
            sys.exit()
           
        pygame.display.flip()
        clock.tick(simulation_speed)
        
if __name__ == "__main__":
    main(default_simulation_speed)
