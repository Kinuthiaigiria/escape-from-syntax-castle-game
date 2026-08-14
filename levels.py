from models import Room

def setup_game():
    rooms = {}
    
    # Entrance Room Setup
    entrance_description = (
        "You awaken in the cold, damp Entrance of Syntax Castle.\n"
        "You are a great wizard, but tragedy has struck: your trusty wand is broken!\n"
        "To escape this fortress, you must cast spells using 'Pythonic syntax'."
    )
    
    challenge_prompt = (
        "A heavy iron door blocks your path. It has a magical lock that requires a list of three numbers.\n"
        "Challenge: Cast a spell that creates a Python list containing the numbers 1, 2, and 3.\n"
        "Type your Python code below (or type 'quit' to exit):"
    )
    
    rooms["Entrance"] = Room(
        name="The Castle Entrance",
        description=entrance_description,
        challenge_prompt=challenge_prompt,
        expected_answer="eval:[1, 2, 3]",
        success_message="The iron door groans and swings open! Your Pythonic magic works!",
        fail_message="The door remains firmly shut. Make sure you use the correct list syntax: [a, b, c]",
        next_room="Alchemy Lab",
        art_name="title"
    )

    # Level 1: Alchemy Lab Setup
    alchemy_description = (
        "You step into the Alchemy Lab. Dusty vials and bubbling cauldrons line the walls.\n"
        "To unlock the next door, you must brew a specific potion by mixing the right ingredients."
    )
    
    alchemy_prompt = (
        "Challenge: Create a single Python dictionary representing the potion ingredients.\n"
        "It must contain the string keys 'dragon_scales' (value of 5), 'moon_tears' (value of 3.14), and 'spell_word' (value of 'Open').\n"
        "Type your Python code below (or type 'quit' to exit):"
    )
    
    rooms["Alchemy Lab"] = Room(
        name="Level 1: The Alchemy Lab",
        description=alchemy_description,
        challenge_prompt=alchemy_prompt,
        expected_answer="eval:{'dragon_scales': 5, 'moon_tears': 3.14, 'spell_word': 'Open'}",
        success_message="✨ The cauldron bubbles brightly and the door unlocks! You have brewed the potion successfully! ✨",
        fail_message="The mixture fizzes out. Hint: A Python dictionary uses curly braces {} and colons : to map keys to values (e.g., {'key': value}).",
        next_room="The Sphinx's Gate",
        art_name="cauldron"
    )
    
    # ---------------------------------------------------------
    # Level 3: The Sphinx's Gate
    # ---------------------------------------------------------
    sphinx_description = (
        "A giant stone Sphinx blocks your path, its eyes glowing with ancient logic.\n"
        "It demands you speak a fundamental truth to pass."
    )
    
    sphinx_prompt = (
        "Challenge: Write a Python if statement that evaluates to True.\n"
        "Type exactly: if True:\n"
        "(or type 'quit' to exit):"
    )
    
    rooms["The Sphinx's Gate"] = Room(
        name="Level 3: The Sphinx's Gate",
        description=sphinx_description,
        challenge_prompt=sphinx_prompt,
        expected_answer=r"^if\s+True\s*:$",
        success_message="The Sphinx nods and steps aside, allowing you to proceed.",
        fail_message="The Sphinx stares blankly. Hint: Ensure you capitalize 'True' and end with a colon ':'.",
        next_room="The Sorting Chamber",
        validation_type="string_match",
        art_name=None
    )

    # ---------------------------------------------------------
    # Level 4: The Sorting Chamber
    # ---------------------------------------------------------
    sorting_description = (
        "You enter a chamber filled with chaotic, duplicating magic stones.\n"
        "To restore order and open the exit, you must eliminate the duplicates."
    )
    
    sorting_prompt = (
        "Challenge: Create a Python set from the stones [1, 2, 2, 3] to remove duplicates.\n"
        "Type your Python code below (e.g., {1, 2, 3}):"
    )
    
    rooms["The Sorting Chamber"] = Room(
        name="Level 4: The Sorting Chamber",
        description=sorting_description,
        challenge_prompt=sorting_prompt,
        expected_answer="eval:{1, 2, 3}",
        success_message="The stones glow and merge into a perfect set! The door opens.",
        fail_message="The stones remain chaotic. Hint: A set uses curly braces {} or set() and contains no duplicates.",
        next_room="The Whispering Gallery",
        validation_type="eval",
        art_name=None
    )

    # ---------------------------------------------------------
    # Level 5: The Whispering Gallery
    # ---------------------------------------------------------
    whispering_description = (
        "You step into a long, echoing gallery. The word 'abracadabra' bounces around the room.\n"
        "You must extract the core of the incantation to proceed."
    )
    
    whispering_prompt = (
        "Challenge: Assuming incantation = 'abracadabra', write a slice that extracts 'cad'.\n"
        "Type exactly: incantation[4:7]"
    )
    
    rooms["The Whispering Gallery"] = Room(
        name="Level 5: The Whispering Gallery",
        description=whispering_description,
        challenge_prompt=whispering_prompt,
        expected_answer=r"^incantation\[\s*4\s*:\s*7\s*\]$",
        success_message="The echoes align perfectly into the word 'cad'. A secret passage opens!",
        fail_message="The echoes become garbled. Hint: Use bracket notation [start:end] to slice characters at index 4, 5, and 6.",
        next_room="Bridge of Iteration",
        validation_type="string_match",
        art_name=None
    )

    # ---------------------------------------------------------
    # Level 6: Bridge of Iteration
    # ---------------------------------------------------------
    def build_bridge():
        return [f"[{'='*i} Plank {i} laid {'='*i}]" for i in range(1, 6)]
            
    bridge_description = (
        "You enter a massive cavern. A bottomless chasm blocks your way.\n"
        "Floating in the air are wooden planks numbered 1 through 5.\n"
        "The Guardian of the Chasm speaks: 'To cross, you must command the planks to lay themselves down sequentially.'"
    )
    
    bridge_prompt = (
        "Challenge: Write a Python for-loop signature that iterates over numbers 1 through 5.\n"
        "Hint: Use a variable like 'plank' and the 'range' function.\n"
        "Type ONLY the loop signature, ending with the colon:"
    )
    
    rooms["Bridge of Iteration"] = Room(
        name="Level 6: The Bridge of Iteration",
        description=bridge_description,
        challenge_prompt=bridge_prompt,
        expected_answer=r"^for\s+[a-zA-Z_][a-zA-Z0-9_]*\s+in\s+range\s*\(\s*1\s*,\s*6\s*\)\s*:.*$",
        success_message="The Guardian nods. 'Well done. Witness the power of iteration.'",
        fail_message="The Guardian shakes his head. 'No. A loop requires 'for', a variable, 'in', 'range(start, end)', and a colon ':' at the end.'",
        next_room="The Endless Staircase",
        validation_type="string_match",
        custom_success_action=build_bridge,
        art_name=None
    )

    # ---------------------------------------------------------
    # Level 7: The Endless Staircase
    # ---------------------------------------------------------
    staircase_description = (
        "You face a spiraling staircase that seems to go on forever.\n"
        "You must define a condition to stop climbing before you exhaust your magic."
    )
    
    staircase_prompt = (
        "Challenge: Write a while loop signature that continues as long as 'steps' is less than 100.\n"
        "Type exactly: while steps < 100:"
    )
    
    rooms["The Endless Staircase"] = Room(
        name="Level 7: The Endless Staircase",
        description=staircase_description,
        challenge_prompt=staircase_prompt,
        expected_answer=r"^while\s+steps\s*<\s*100\s*:$",
        success_message="The staircase suddenly flattens into a hallway. You've reached the top!",
        fail_message="You keep climbing endlessly. Hint: Use 'while', the condition 'steps < 100', and a colon ':'.",
        next_room="The Hall of Traps",
        validation_type="string_match",
        art_name=None
    )

    # ---------------------------------------------------------
    # Level 8: The Hall of Traps
    # ---------------------------------------------------------
    traps_description = (
        "You enter a dark hallway filled with unpredictable magical traps.\n"
        "Casting spells here is dangerous; you must protect yourself from potential errors."
    )
    
    traps_prompt = (
        "Challenge: Start a block to catch errors from a dangerous spell.\n"
        "Type exactly: try:"
    )
    
    rooms["The Hall of Traps"] = Room(
        name="Level 8: The Hall of Traps",
        description=traps_description,
        challenge_prompt=traps_prompt,
        expected_answer=r"^try\s*:$",
        success_message="A protective magical shield surrounds you, safely catching a trap's blast!",
        fail_message="A trap explodes! Hint: Wrap dangerous code in a 'try:' block.",
        next_room="The Golem Forge",
        validation_type="string_match",
        art_name=None
    )

    # ---------------------------------------------------------
    # Level 9: The Golem Forge
    # ---------------------------------------------------------
    forge_description = (
        "You find yourself in a grand forge, surrounded by dormant automatons.\n"
        "You must awaken a Guardian golem to aid you against the final boss."
    )
    
    forge_prompt = (
        "Challenge: Instantiate an object of the Guardian class with the argument 'Stone' and assign it to 'golem'.\n"
        "Type exactly: golem = Guardian('Stone')"
    )
    
    rooms["The Golem Forge"] = Room(
        name="Level 9: The Golem Forge",
        description=forge_description,
        challenge_prompt=forge_prompt,
        expected_answer=r"^golem\s*=\s*Guardian\(['\"]Stone['\"]\)$",
        success_message="The Stone Guardian awakens with a heavy thud, ready to fight by your side!",
        fail_message="The forge remains silent. Hint: Use standard class instantiation: instance = ClassName('Argument').",
        next_room="The Syntax Dragon",
        validation_type="string_match",
        art_name=None
    )

    # ---------------------------------------------------------
    # Level 10: The Syntax Dragon
    # ---------------------------------------------------------
    def boss_battle():
        return [
            "...",
            "Charging fireball...",
            "Power level 5 -> 50 damage!",
            "🔥 BOOM 🔥",
            "The dragon roars in pain... and staggers!",
            "The beast collapses in a spectacular blaze of glory!",
            "You have defeated the Syntax Dragon!"
        ]

    dragon_description = (
        "You step into a scorched courtyard. The air is thick with smoke and heat.\n"
        "A massive, scale-covered Syntax Dragon blocks the final exit!\n"
        "The dragon roars, demanding you prove your ultimate mastery to pass."
    )
    
    dragon_prompt = (
        "Challenge: Define a one-line function to cast your ultimate spell.\n"
        "Write exactly: def cast_fireball(power): return power * 10\n"
        "Type your Python code below (or type 'quit' to exit):"
    )
    
    rooms["The Syntax Dragon"] = Room(
        name="Level 10: The Syntax Dragon",
        description=dragon_description,
        challenge_prompt=dragon_prompt,
        expected_answer=r"^def\s+cast_fireball\(power\):\s*return\s+power\s*\*\s*10$",
        success_message="Your function compiles flawlessly! Magic surges through your wand!",
        fail_message="The dragon laughs at your syntax error. Hint: Start with 'def', name the function 'cast_fireball(power):', and use the 'return' keyword to return 'power * 10'.",
        next_room="Victory",
        validation_type="string_match",
        custom_success_action=boss_battle,
        art_name="dragon"
    )
    
    return rooms