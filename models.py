import ast
import re

class Player:
    """Represents the player exploring the Syntax Castle."""
    def __init__(self):
        self.inventory = []
        self.current_room = "Entrance"

class Room:
    """Represents a single room or level in the game."""
    def __init__(self, name, description, challenge_prompt, expected_answer, success_message, fail_message, next_room=None, validation_type="eval", custom_success_action=None, art_name=None):
        self.name = name
        self.description = description
        self.challenge_prompt = challenge_prompt
        self.expected_answer = expected_answer
        self.success_message = success_message
        self.fail_message = fail_message
        self.next_room = next_room
        self.solved = False
        self.validation_type = validation_type
        self.custom_success_action = custom_success_action
        self.art_name = art_name
        self.error_msg = ""
        self.success_log = ""
        self.failed_attempts = 0
        
        # Animation State
        self.animating = False
        self.anim_steps = []
        self.anim_index = 0
        self.last_anim_time = 0
        self.anim_delay = 600  # ms delay between animation frames

    def update(self, current_time):
        """Updates animation frames if the room is currently animating a success sequence."""
        if self.animating:
            if current_time - self.last_anim_time > self.anim_delay:
                if self.anim_index < len(self.anim_steps):
                    self.success_log += "\n" + self.anim_steps[self.anim_index]
                    self.anim_index += 1
                    self.last_anim_time = current_time
                else:
                    self.success_log += "\n\n(Press Enter to continue...)"
                    self.animating = False

    def get_exact_answer(self):
        """Extracts the exact answer from the expected_answer payload to give to the player."""
        if self.validation_type == "eval":
            return str(self.expected_answer).replace("eval:", "", 1)
        else:
            # Map regex safely into a human-readable string cheat-sheet
            ans = self.expected_answer
            ans = ans.replace("^", "").replace("$", "")
            ans = ans.replace(r"\s+", " ").replace(r"\s*", "")
            ans = ans.replace(r"\[", "[").replace(r"\]", "]")
            ans = ans.replace(r"\(", "(").replace(r"\)", ")")
            ans = ans.replace(r"\*", "*")
            ans = ans.replace(r"['\"]", "'")
            # Convert generic variable regex blocks to a specific generic variable 'i' or 'x'
            ans = ans.replace(r"[a-zA-Z_][a-zA-Z0-9_]*", "i")
            return ans

    def handle_failure(self, specific_error=""):
        """Handles a failed submission, appends error hints, and triggers the 3-Strike rule."""
        self.failed_attempts += 1
        
        base_msg = specific_error + "\n" if specific_error else ""
        base_msg += self.fail_message
        
        if self.failed_attempts >= 3:
            base_msg += f"\n\n[STRIKE 3 HINT] The magic insists you type exactly this:\n> {self.get_exact_answer()}"
            
        self.error_msg = base_msg

    def process_input(self, user_input, current_time):
        """Processes submitted Pygame textbox input and returns the next room if successful."""
        clean_input = user_input.strip()
        if clean_input.lower() in ['quit', 'exit']:
            return 'quit'

        # If already solved, the next input advances to the next room (only if animation is done)
        if self.solved:
            if not self.animating:
                return self.next_room
            return None

        # Sanitize input: Normalize double quotes to single quotes for flexible regex matching
        normalized_input = clean_input.replace('"', "'")

        # Validate input
        if self.validation_type == "string_match":
            if re.match(self.expected_answer, normalized_input):
                self.solved = True
                self.error_msg = ""
            else:
                self.handle_failure()
        else:
            try:
                expected_val_str = str(self.expected_answer).replace("eval:", "", 1)
                expected_val = ast.literal_eval(expected_val_str)
                user_val = ast.literal_eval(clean_input)
                
                if user_val == expected_val:
                    self.solved = True
                    self.error_msg = ""
                else:
                    self.handle_failure()
            except SyntaxError:
                self.handle_failure("Syntax Error! Check your brackets, commas, and spelling.")
            except ValueError:
                self.handle_failure("Name Error! Did you use a variable that doesn't exist, or forget quotes around a string?")
            except Exception as e:
                self.handle_failure(f"Error! {str(e)}")
                
        # If successfully solved on this attempt, setup the animation sequence
        if self.solved:
            self.success_log = self.success_message
            if self.custom_success_action:
                self.anim_steps = self.custom_success_action()
                self.animating = True
                self.anim_index = 0
                self.last_anim_time = current_time
            else:
                self.success_log += "\n\n(Press Enter to continue...)"
                
        return None