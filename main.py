import time
from pyscript import document, window
from pyodide.ffi import create_proxy

from utils import print_to_terminal, get_ascii, Fore
from models import Player
from levels import setup_game

player = Player()
rooms = setup_game()

ROOM_INDEX = {
    "Entrance": 0,
    "Alchemy Lab": 1,
    "The Sphinx's Gate": 2,
    "The Sorting Chamber": 3,
    "The Whispering Gallery": 4,
    "Bridge of Iteration": 5,
    "The Endless Staircase": 6,
    "The Hall of Exceptions": 7,
    "The Vault of Definitions": 8,
    "Victory": 9
}

def render_room_static(room_key):
    if room_key == "Victory":
        print_to_terminal("\nCongratulations! You have successfully cast the final spell and escaped Syntax Castle!\n", Fore.GREEN)
        print_to_terminal("More challenges await in future updates...\n\nType 'quit' to exit.", Fore.CYAN)
        return

    if room_key not in rooms:
        print_to_terminal(f"Error: Room '{room_key}' does not exist.", Fore.RED)
        return

    room = rooms[room_key]
    
    print_to_terminal(f"\n--- {room.name} ---", Fore.WHITE)
    
    if room.art_name:
        art_str = get_ascii(room.art_name)
        if art_str:
            print_to_terminal(art_str, Fore.CYAN)
            
    if room.success_log:
        print_to_terminal(room.success_log, Fore.GREEN)
    else:
        print_to_terminal(room.description, Fore.WHITE)
        print_to_terminal("\n" + room.challenge_prompt, Fore.YELLOW)

def process_ui_input(user_input):
    user_input = user_input.strip()
    
    print_to_terminal(f"\n> {user_input}", Fore.WHITE)
    
    current_room_key = player.current_room
    
    if current_room_key == "Victory":
        if user_input.lower() in ['quit', 'exit']:
            print_to_terminal("Game Over.", Fore.RED)
        return

    if current_room_key in rooms:
        room = rooms[current_room_key]
        
        # Ignore input if animating
        if room.animating:
            return
            
        next_room = room.process_input(user_input, time.time() * 1000)
        
        if next_room == 'quit':
            print_to_terminal("Giving up so soon? The castle claims another soul...", Fore.RED)
            return
        elif next_room:
            player.current_room = next_room
            render_room_static(player.current_room)
            if hasattr(window, 'movePlayerToNode'):
                window.movePlayerToNode(ROOM_INDEX.get(next_room, 0))
        else:
            if room.animating:
                # Successfully solved, started animation
                print_to_terminal(room.success_message, Fore.GREEN)
                if hasattr(window, 'movePlayerToNode'):
                    window.movePlayerToNode(ROOM_INDEX.get(room.next_room, 0))
            elif room.error_msg:
                print_to_terminal(f"ERROR: {room.error_msg}", Fore.RED)
                if hasattr(window, 'shakePlayer'):
                    window.shakePlayer()

# Initial execution
print_to_terminal(get_ascii("title"), Fore.CYAN)
print_to_terminal("Welcome to ESCAPE FROM SYNTAX CASTLE", Fore.MAGENTA)
print_to_terminal("====================================\n", Fore.MAGENTA)
render_room_static(player.current_room)

# Expose Python function to JS window
window.process_ui_input = create_proxy(process_ui_input)

def game_loop():
    current_time = time.time() * 1000
    current_room_key = player.current_room
    
    if current_room_key in rooms:
        room = rooms[current_room_key]
        if room.animating:
            old_index = room.anim_index
            room.update(current_time)
            
            if room.anim_index > old_index:
                # A new step was added by update()
                if old_index < len(room.anim_steps):
                    print_to_terminal(room.anim_steps[old_index], Fore.GREEN)
            
            # Check if animation just ended this frame
            if not room.animating and old_index != room.anim_index:
                print_to_terminal("\n(Press Enter to continue...)", Fore.YELLOW)

# Call game_loop every 60ms
window.setInterval(create_proxy(game_loop), 60)