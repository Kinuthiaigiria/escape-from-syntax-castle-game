import sys
import types


def _make_stub(name):
    mod = types.ModuleType(name)
    mod.__path__ = []
    return mod


for _stub in ("pyscript", "pyodide", "pyodide.ffi", "js"):
    sys.modules.setdefault(_stub, _make_stub(_stub))

sys.modules["pyscript"].document = object()

import pytest
from models import Player, Room
from levels import setup_game


# ===========================================================================
# FIXTURES
# ===========================================================================

@pytest.fixture
def eval_room():
    return Room(
        name="Test Eval Room",
        description="desc",
        challenge_prompt="prompt",
        expected_answer="eval:[1, 2, 3]",
        success_message="Well done!",
        fail_message="Try again.",
        next_room="Next",
    )


@pytest.fixture
def string_room():
    return Room(
        name="Test String Room",
        description="desc",
        challenge_prompt="prompt",
        expected_answer=r"^for\s+[a-zA-Z_][a-zA-Z0-9_]*\s+in\s+range\s*\(\s*1\s*,\s*6\s*\)\s*:.*$",
        success_message="Loop accepted!",
        fail_message="Bad loop.",
        next_room="Next",
        validation_type="string_match",
    )


@pytest.fixture
def rooms():
    return setup_game()


# ===========================================================================
# 1. PLAYER INITIAL STATE
# ===========================================================================

class TestPlayer:
    def test_initial_room(self):
        player = Player()
        assert player.current_room == "Entrance"

    def test_initial_inventory_empty(self):
        player = Player()
        assert player.inventory == []

    def test_current_room_can_be_updated(self):
        player = Player()
        player.current_room = "Alchemy Lab"
        assert player.current_room == "Alchemy Lab"


# ===========================================================================
# 2. ROOM EVAL VALIDATION
# ===========================================================================

class TestEvalValidation:
    def test_correct_list_passes(self, eval_room):
        eval_room.process_input("[1, 2, 3]", 0)
        assert eval_room.solved is True
        assert eval_room.error_msg == ""

    def test_correct_list_returns_none_on_solve_call(self, eval_room):
        result = eval_room.process_input("[1, 2, 3]", 0)
        assert result is None

    def test_correct_list_returns_next_room_after_solve(self, eval_room):
        eval_room.process_input("[1, 2, 3]", 0)
        result = eval_room.process_input("", 0)
        assert result == "Next"

    def test_wrong_list_fails(self, eval_room):
        eval_room.process_input("[1, 2, 4]", 0)
        assert eval_room.solved is False
        assert eval_room.failed_attempts == 1

    def test_empty_input_fails(self, eval_room):
        eval_room.process_input("", 0)
        assert eval_room.solved is False

    def test_syntax_error_caught(self, eval_room):
        eval_room.process_input("[1, 2,", 0)
        assert eval_room.solved is False
        assert "Syntax Error" in eval_room.error_msg

    def test_name_error_caught(self, eval_room):
        eval_room.process_input("some_variable", 0)
        assert eval_room.solved is False
        assert "Name Error" in eval_room.error_msg

    def test_dict_room_correct(self):
        room = Room(
            name="Dict Room", description="", challenge_prompt="",
            expected_answer="eval:{'dragon_scales': 5, 'moon_tears': 3.14, 'spell_word': 'Open'}",
            success_message="OK", fail_message="Fail", next_room="Next",
        )
        room.process_input("{'dragon_scales': 5, 'moon_tears': 3.14, 'spell_word': 'Open'}", 0)
        assert room.solved is True

    def test_dict_room_wrong_value_fails(self):
        room = Room(
            name="Dict Room", description="", challenge_prompt="",
            expected_answer="eval:{'dragon_scales': 5, 'moon_tears': 3.14, 'spell_word': 'Open'}",
            success_message="OK", fail_message="Fail", next_room="Next",
        )
        room.process_input("{'dragon_scales': 99, 'moon_tears': 3.14, 'spell_word': 'Open'}", 0)
        assert room.solved is False

    def test_set_room_correct(self):
        room = Room(
            name="Set Room", description="", challenge_prompt="",
            expected_answer="eval:{1, 2, 3}",
            success_message="OK", fail_message="Fail", next_room="Next",
        )
        room.process_input("{1, 2, 3}", 0)
        assert room.solved is True

    def test_set_room_with_duplicates_passes(self):
        room = Room(
            name="Set Room", description="", challenge_prompt="",
            expected_answer="eval:{1, 2, 3}",
            success_message="OK", fail_message="Fail", next_room="Next",
        )
        room.process_input("{1, 2, 2, 3}", 0)
        assert room.solved is True


# ===========================================================================
# 3. ROOM STRING_MATCH VALIDATION
# ===========================================================================

class TestStringMatchValidation:
    def test_valid_for_loop_plank_var(self, string_room):
        string_room.process_input("for plank in range(1, 6):", 0)
        assert string_room.solved is True

    def test_valid_for_loop_i_var(self, string_room):
        string_room.process_input("for i in range(1, 6):", 0)
        assert string_room.solved is True

    def test_for_loop_wrong_range_fails(self, string_room):
        string_room.process_input("for i in range(0, 6):", 0)
        assert string_room.solved is False

    def test_for_loop_missing_colon_fails(self, string_room):
        string_room.process_input("for i in range(1, 6)", 0)
        assert string_room.solved is False

    def test_for_loop_spaces_in_range_passes(self, string_room):
        string_room.process_input("for x in range( 1 , 6 ):", 0)
        assert string_room.solved is True

    def test_for_loop_space_before_parens_passes(self, string_room):
        string_room.process_input("for number in range (1,6):", 0)
        assert string_room.solved is True

    def test_for_loop_trailing_characters_passes(self, string_room):
        string_room.process_input("for number in range(1, 6): print(number)", 0)
        assert string_room.solved is True

    def test_for_loop_complex_spacing_and_trailing_passes(self, string_room):
        string_room.process_input("for   val  in  range   ( 1 , 6 ) : pass", 0)
        assert string_room.solved is True

    def test_sphinx_correct(self):
        room = Room(
            name="Sphinx", description="", challenge_prompt="",
            expected_answer=r"^if\s+True\s*:$",
            success_message="OK", fail_message="Fail", next_room="Next",
            validation_type="string_match",
        )
        room.process_input("if True:", 0)
        assert room.solved is True

    def test_sphinx_lowercase_true_fails(self):
        room = Room(
            name="Sphinx", description="", challenge_prompt="",
            expected_answer=r"^if\s+True\s*:$",
            success_message="OK", fail_message="Fail", next_room="Next",
            validation_type="string_match",
        )
        room.process_input("if true:", 0)
        assert room.solved is False

    def test_sphinx_extra_spaces_passes(self):
        room = Room(
            name="Sphinx", description="", challenge_prompt="",
            expected_answer=r"^if\s+True\s*:$",
            success_message="OK", fail_message="Fail", next_room="Next",
            validation_type="string_match",
        )
        room.process_input("if  True:", 0)
        assert room.solved is True

    def test_golem_double_quotes_normalised(self):
        room = Room(
            name="Golem", description="", challenge_prompt="",
            expected_answer=r"^golem\s*=\s*Guardian\(['\"]Stone['\"]\)$",
            success_message="OK", fail_message="Fail", next_room="Next",
            validation_type="string_match",
        )
        room.process_input('golem = Guardian("Stone")', 0)
        assert room.solved is True

    def test_golem_single_quotes_passes(self):
        room = Room(
            name="Golem", description="", challenge_prompt="",
            expected_answer=r"^golem\s*=\s*Guardian\(['\"]Stone['\"]\)$",
            success_message="OK", fail_message="Fail", next_room="Next",
            validation_type="string_match",
        )
        room.process_input("golem = Guardian('Stone')", 0)
        assert room.solved is True

    def test_dragon_correct(self):
        room = Room(
            name="Dragon", description="", challenge_prompt="",
            expected_answer=r"^def\s+cast_fireball\(power\):\s*return\s+power\s*\*\s*10$",
            success_message="OK", fail_message="Fail", next_room="Victory",
            validation_type="string_match",
        )
        room.process_input("def cast_fireball(power): return power * 10", 0)
        assert room.solved is True

    def test_dragon_wrong_name_fails(self):
        room = Room(
            name="Dragon", description="", challenge_prompt="",
            expected_answer=r"^def\s+cast_fireball\(power\):\s*return\s+power\s*\*\s*10$",
            success_message="OK", fail_message="Fail", next_room="Victory",
            validation_type="string_match",
        )
        room.process_input("def cast_fire(power): return power * 10", 0)
        assert room.solved is False

    def test_staircase_correct(self):
        room = Room(
            name="Staircase", description="", challenge_prompt="",
            expected_answer=r"^while\s+steps\s*<\s*100\s*:$",
            success_message="OK", fail_message="Fail", next_room="Next",
            validation_type="string_match",
        )
        room.process_input("while steps < 100:", 0)
        assert room.solved is True

    def test_staircase_wrong_number_fails(self):
        room = Room(
            name="Staircase", description="", challenge_prompt="",
            expected_answer=r"^while\s+steps\s*<\s*100\s*:$",
            success_message="OK", fail_message="Fail", next_room="Next",
            validation_type="string_match",
        )
        room.process_input("while steps < 99:", 0)
        assert room.solved is False

    def test_traps_correct(self):
        room = Room(
            name="Traps", description="", challenge_prompt="",
            expected_answer=r"^try\s*:$",
            success_message="OK", fail_message="Fail", next_room="Next",
            validation_type="string_match",
        )
        room.process_input("try:", 0)
        assert room.solved is True

    def test_traps_extra_space_passes(self):
        room = Room(
            name="Traps", description="", challenge_prompt="",
            expected_answer=r"^try\s*:$",
            success_message="OK", fail_message="Fail", next_room="Next",
            validation_type="string_match",
        )
        room.process_input("try  :", 0)
        assert room.solved is True

    def test_gallery_slice_correct(self):
        room = Room(
            name="Gallery", description="", challenge_prompt="",
            expected_answer=r"^incantation\[\s*4\s*:\s*7\s*\]$",
            success_message="OK", fail_message="Fail", next_room="Next",
            validation_type="string_match",
        )
        room.process_input("incantation[4:7]", 0)
        assert room.solved is True

    def test_gallery_wrong_indices_fails(self):
        room = Room(
            name="Gallery", description="", challenge_prompt="",
            expected_answer=r"^incantation\[\s*4\s*:\s*7\s*\]$",
            success_message="OK", fail_message="Fail", next_room="Next",
            validation_type="string_match",
        )
        room.process_input("incantation[3:6]", 0)
        assert room.solved is False


# ===========================================================================
# 4. INPUT SANITISATION
# ===========================================================================

class TestInputSanitisation:
    def test_leading_whitespace_stripped(self, eval_room):
        eval_room.process_input("   [1, 2, 3]", 0)
        assert eval_room.solved is True

    def test_trailing_whitespace_stripped(self, eval_room):
        eval_room.process_input("[1, 2, 3]   ", 0)
        assert eval_room.solved is True

    def test_both_ends_whitespace_stripped(self, eval_room):
        eval_room.process_input("  [1, 2, 3]  ", 0)
        assert eval_room.solved is True

    def test_tabs_stripped(self, eval_room):
        eval_room.process_input("\t[1, 2, 3]\t", 0)
        assert eval_room.solved is True

    def test_double_quotes_normalised_for_string_match(self):
        room = Room(
            name="Golem", description="", challenge_prompt="",
            expected_answer=r"^golem\s*=\s*Guardian\(['\"]Stone['\"]\)$",
            success_message="OK", fail_message="Fail", next_room="Next",
            validation_type="string_match",
        )
        room.process_input('golem = Guardian("Stone")', 0)
        assert room.solved is True


# ===========================================================================
# 5. PLAYER STATE TRANSITIONS
# ===========================================================================

class TestPlayerStateTransition:
    def test_solve_room_enables_next_room(self):
        room = Room(
            name="Room A", description="", challenge_prompt="",
            expected_answer="eval:42",
            success_message="OK", fail_message="Fail", next_room="Room B",
        )
        room.process_input("42", 0)
        assert room.solved is True
        result = room.process_input("", 0)
        assert result == "Room B"

    def test_solved_room_keeps_returning_next_room(self):
        room = Room(
            name="Room A", description="", challenge_prompt="",
            expected_answer="eval:42",
            success_message="OK", fail_message="Fail", next_room="Room B",
        )
        room.process_input("42", 0)
        assert room.process_input("", 1000) == "Room B"
        assert room.process_input("", 2000) == "Room B"

    def test_player_current_room_update_pattern(self):
        player = Player()
        all_rooms = setup_game()
        room = all_rooms["Entrance"]
        result = room.process_input("[1, 2, 3]", 0)
        assert result is None
        next_room = room.process_input("", 0)
        assert next_room == "Alchemy Lab"
        player.current_room = next_room
        assert player.current_room == "Alchemy Lab"


# ===========================================================================
# 6. THREE-STRIKE FAILURE HANDLING
# ===========================================================================

class TestThreeStrikeHandling:
    def _fail_n_times(self, room, n):
        for _ in range(n):
            room.process_input("WRONG_XYZ_987", 0)

    def test_first_fail_no_hint(self, eval_room):
        self._fail_n_times(eval_room, 1)
        assert "STRIKE 3 HINT" not in eval_room.error_msg
        assert eval_room.failed_attempts == 1

    def test_second_fail_no_hint(self, eval_room):
        self._fail_n_times(eval_room, 2)
        assert "STRIKE 3 HINT" not in eval_room.error_msg
        assert eval_room.failed_attempts == 2

    def test_third_fail_shows_hint(self, eval_room):
        self._fail_n_times(eval_room, 3)
        assert "STRIKE 3 HINT" in eval_room.error_msg
        assert eval_room.failed_attempts == 3

    def test_fourth_fail_still_shows_hint(self, eval_room):
        self._fail_n_times(eval_room, 4)
        assert "STRIKE 3 HINT" in eval_room.error_msg
        assert eval_room.failed_attempts == 4

    def test_hint_contains_exact_answer(self, eval_room):
        self._fail_n_times(eval_room, 3)
        assert "[1, 2, 3]" in eval_room.error_msg

    def test_fail_message_included_in_error(self, eval_room):
        self._fail_n_times(eval_room, 1)
        assert eval_room.fail_message in eval_room.error_msg

    def test_string_match_three_strikes(self, string_room):
        for _ in range(3):
            string_room.process_input("bad input", 0)
        assert "STRIKE 3 HINT" in string_room.error_msg
        assert string_room.failed_attempts == 3

    def test_solve_after_two_fails(self, eval_room):
        self._fail_n_times(eval_room, 2)
        eval_room.process_input("[1, 2, 3]", 0)
        assert eval_room.solved is True
        assert eval_room.error_msg == ""


# ===========================================================================
# 7. QUIT / EXIT HANDLING
# ===========================================================================

class TestQuitHandling:
    def test_quit_returns_quit(self, eval_room):
        assert eval_room.process_input("quit", 0) == "quit"

    def test_exit_returns_quit(self, eval_room):
        assert eval_room.process_input("exit", 0) == "quit"

    def test_quit_uppercase_returns_quit(self, eval_room):
        assert eval_room.process_input("QUIT", 0) == "quit"

    def test_quit_with_whitespace_returns_quit(self, eval_room):
        assert eval_room.process_input("  quit  ", 0) == "quit"

    def test_quit_does_not_solve_room(self, eval_room):
        eval_room.process_input("quit", 0)
        assert eval_room.solved is False


# ===========================================================================
# 8. ANIMATION STATE
# ===========================================================================

class TestAnimationState:
    def test_room_without_custom_action_not_animating(self, eval_room):
        eval_room.process_input("[1, 2, 3]", 0)
        assert eval_room.animating is False

    def test_room_with_custom_action_starts_animating(self):
        room = Room(
            name="Anim Room", description="", challenge_prompt="",
            expected_answer="eval:1",
            success_message="OK", fail_message="Fail", next_room="Next",
            custom_success_action=lambda: ["Step 1", "Step 2"],
        )
        room.process_input("1", 0)
        assert room.animating is True
        assert room.anim_steps == ["Step 1", "Step 2"]
        assert room.anim_index == 0

    def test_animating_room_blocks_advance(self):
        room = Room(
            name="Anim Room", description="", challenge_prompt="",
            expected_answer="eval:1",
            success_message="OK", fail_message="Fail", next_room="Next",
            custom_success_action=lambda: ["Step 1", "Step 2"],
        )
        room.process_input("1", 0)
        result = room.process_input("", 0)
        assert result is None

    def test_update_advances_animation_after_delay(self):
        room = Room(
            name="Anim Room", description="", challenge_prompt="",
            expected_answer="eval:1",
            success_message="OK", fail_message="Fail", next_room="Next",
            custom_success_action=lambda: ["Step A", "Step B"],
        )
        room.anim_delay = 100
        room.process_input("1", 0)
        room.update(200)
        assert room.anim_index == 1

    def test_update_completes_animation(self):
        room = Room(
            name="Anim Room", description="", challenge_prompt="",
            expected_answer="eval:1",
            success_message="OK", fail_message="Fail", next_room="Next",
            custom_success_action=lambda: ["Only step"],
        )
        room.anim_delay = 100
        room.process_input("1", 0)
        room.update(200)
        room.update(400)
        assert room.animating is False
        assert "(Press Enter to continue...)" in room.success_log


# ===========================================================================
# 9. LEVEL ROUTING INTEGRITY
# ===========================================================================

class TestLevelRouting:
    VALID_TERMINAL = {"Victory"}

    def test_all_ten_rooms_loaded(self, rooms):
        expected = {
            "Entrance", "Alchemy Lab", "The Sphinx\'s Gate", "The Sorting Chamber",
            "The Whispering Gallery", "Bridge of Iteration", "The Endless Staircase",
            "The Hall of Traps", "The Golem Forge", "The Syntax Dragon",
        }
        assert expected == set(rooms.keys())

    def test_every_next_room_is_valid(self, rooms):
        valid = set(rooms.keys()) | self.VALID_TERMINAL
        broken = [f"{k!r} -> {r.next_room!r}" for k, r in rooms.items() if r.next_room not in valid]
        assert broken == [], f"Broken next_room refs: {broken}"

    def test_entrance_leads_to_alchemy_lab(self, rooms):
        assert rooms["Entrance"].next_room == "Alchemy Lab"

    def test_syntax_dragon_leads_to_victory(self, rooms):
        assert rooms["The Syntax Dragon"].next_room == "Victory"

    def test_full_chain_reachable_from_entrance(self, rooms):
        visited, seen, current = [], set(), "Entrance"
        while current and current not in self.VALID_TERMINAL:
            assert current not in seen, f"Cycle at {current!r}"
            assert current in rooms, f"Dead-end: {current!r} missing"
            seen.add(current); visited.append(current)
            current = rooms[current].next_room
        assert len(visited) == len(rooms), f"Only {len(visited)} reachable: {visited}"


# ===========================================================================
# 10. EDGE CASES & BOUNDARY CONDITIONS
# ===========================================================================

class TestEdgeCases:
    def test_room_starts_unsolved(self, eval_room):
        assert eval_room.solved is False

    def test_failed_attempts_starts_at_zero(self, eval_room):
        assert eval_room.failed_attempts == 0

    def test_error_msg_starts_empty(self, eval_room):
        assert eval_room.error_msg == ""

    def test_success_log_starts_empty(self, eval_room):
        assert eval_room.success_log == ""

    def test_success_log_set_after_solve(self, eval_room):
        eval_room.process_input("[1, 2, 3]", 0)
        assert eval_room.success_message in eval_room.success_log

    def test_error_cleared_after_correct_answer(self, eval_room):
        eval_room.process_input("wrong", 0)
        assert eval_room.error_msg != ""
        eval_room.process_input("[1, 2, 3]", 0)
        assert eval_room.error_msg == ""

    def test_get_exact_answer_strips_eval_prefix(self, eval_room):
        assert eval_room.get_exact_answer() == "[1, 2, 3]"

    def test_get_exact_answer_strips_anchors(self, string_room):
        exact = string_room.get_exact_answer()
        assert "^" not in exact
        assert "$" not in exact

    def test_wrong_answer_returns_none(self, eval_room):
        result = eval_room.process_input("[9, 9, 9]", 0)
        assert result is None

    def test_none_next_room_propagates(self):
        room = Room(
            name="Last", description="", challenge_prompt="",
            expected_answer="eval:1",
            success_message="OK", fail_message="Fail", next_room=None,
        )
        room.process_input("1", 0)
        result = room.process_input("", 0)
        assert result is None

    def test_very_long_whitespace_stripped(self, eval_room):
        eval_room.process_input(" " * 100 + "[1, 2, 3]" + " " * 100, 0)
        assert eval_room.solved is True

    def test_correct_answer_no_failed_attempts(self, eval_room):
        eval_room.process_input("[1, 2, 3]", 0)
        assert eval_room.failed_attempts == 0
