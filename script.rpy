# The script of the game goes in this file.

# Declare characters used by this game. The color argument colorizes the
# name of the character.

define e = Character("Eileen", color="#c8ffc8")

init python:
    import random
    import time
    
    
    # Sound effects
    flip_sound = "audio/flip.mp3"
    match_sound = "audio/match.wav"
    no_match_sound = "audio/no_match.wav"
    win_sound = "audio/win.mp3"
    
    # Difficulty levels
    difficulty_levels = {
        "easy": {"pairs": 6, "grid": (3, 4)},    # 12 cards
        "medium": {"pairs": 8, "grid": (4, 4)},  # 16 cards
        "hard": {"pairs": 12, "grid": (4, 6)}    # 24 cards
    }
    
    current_difficulty = "easy"
    game_start_time = 0
    total_time = 0
    moves = 0
    matches_found = 0
    flipped_cards = []
    card_states = []
    card_pairs = []
    can_flip = True

    def init_game(difficulty="easy"):
        global card_states, card_pairs, flipped_cards, moves, matches_found, game_start_time, current_difficulty, can_flip
        
        current_difficulty = difficulty
        pairs_count = difficulty_levels[difficulty]["pairs"]
        
        # Create pairs of cards (using available images, duplicate if needed)
        available_images = [
            "images/Animals/card1.jpg",
            "images/Animals/card2.jpg", 
            "images/Animals/card3.png",
            "images/Animals/card4.jpg",
            "images/Animals/card5.png",
            "images/Animals/card6.png"
        ]
        
        # If we need more images than available, duplicate the list
        while len(available_images) < pairs_count:
            available_images.extend(available_images)
        
        # Take only the required number of images
        card_images = available_images[:pairs_count]
        
        # Duplicate to create pairs and shuffle
        card_pairs = card_images * 2
        random.shuffle(card_pairs)
        
        # Calculate card size based on difficulty
        grid_cols, grid_rows = difficulty_levels[difficulty]["grid"]
        card_width = 1800 // grid_cols - 20
        card_height = 900 // grid_rows - 10
        
        card_states = []
        for img in card_pairs:
            card_states.append({
                "front": im.Scale(img, card_width, card_height),
                "back": im.Scale("images/card_back.png", card_width, card_height),
                "flipped": False,
                "matched": False
            })
        
        flipped_cards = []
        moves = 0
        matches_found = 0
        can_flip = True
        game_start_time = time.time()

    def flip_card(index):
        global flipped_cards, moves, can_flip
        
        # Don't flip if already flipped, matched, or two cards already flipped, or flipping disabled
        if (not can_flip or 
            card_states[index]["flipped"] or 
            card_states[index]["matched"] or 
            len(flipped_cards) >= 2):
            return
        
        # Play flip sound
        renpy.play(flip_sound, channel="sound")
        
        # Flip the card
        card_states[index]["flipped"] = True
        flipped_cards.append(index)
        moves += 1
        
        # Check for match if two cards are flipped
        if len(flipped_cards) == 2:
            can_flip = False
            renpy.call_in_new_context("check_match")
    
    def reset_flipped_cards():
        global flipped_cards, can_flip
        for index in flipped_cards:
            card_states[index]["flipped"] = False
        flipped_cards = []
        can_flip = True
    
    def calculate_score():
        global total_time, moves
        total_time = time.time() - game_start_time
        
        # Score formula: higher score for fewer moves and less time
        time_bonus = max(0, 5000 - (total_time * 10))
        moves_bonus = max(0, 3000 - (moves * 20))
        difficulty_multiplier = {"easy": 1, "medium": 1.5, "hard": 2}[current_difficulty]
        
        return int((time_bonus + moves_bonus) * difficulty_multiplier)

screen memorygrid():
    $ grid_cols, grid_rows = difficulty_levels[current_difficulty]["grid"]
    
    # Game info panel
    frame:
        xalign 0.5
        yalign 0.02
        xpadding 20
        ypadding 10
        background Solid("#00000099")
        
        hbox:
            spacing 40
            text "Time: [int(total_time)]s" size 24 color "#fff"
            text "Moves: [moves]" size 24 color "#fff"
            text "Matches: [matches_found]/[difficulty_levels[current_difficulty]['pairs']]" size 24 color "#fff"
            text "Difficulty: [current_difficulty.title()]" size 24 color "#fff"
    
    # Cards grid
    grid grid_cols grid_rows spacing 10:
        xalign 0.5
        yalign 0.55
        
        for i, card in enumerate(card_states):
            if card["matched"]:
                # Show matched card
                add card["front"]
            elif card["flipped"]:
                # Flipped card - show front
                imagebutton:
                    idle card["front"]
                    hover im.MatrixColor(card["front"], im.matrix.brightness(0.1))
                    action Function(flip_card, i)
                    sensitive can_flip
            else:
                # Card back - show back with glow on hover
                imagebutton:
                    idle card["back"]
                    hover im.MatrixColor(card["back"], im.matrix.brightness(0.2))
                    action Function(flip_card, i)
                    sensitive can_flip

    # Difficulty selector (only show at start)
    if matches_found == 0 and moves == 0:
        frame:
            xalign 0.5
            yalign 0.9
            xpadding 20
            ypadding 10
            background Solid("#00000099")
            
            vbox:
                spacing 5
                text "Select Difficulty:" size 28 color "#fff" xalign 0.5
                hbox:
                    spacing 20
                    xalign 0.5
                    for diff in ["easy", "medium", "hard"]:
                        textbutton diff.title():
                            action Function(init_game, diff)
                            text_size 24
                            background "#666"
                            hover_background "#888"

# The game starts here.
label start:
    play music "bg_sound.mp3" loop
    image scene_1 = im.Scale("images/scene_1.jpg", 1920, 1080)
    scene scene_1
    
    # Initialize game with default difficulty
    $ init_game("easy")
    
    # Show Eileen only at the beginning, then hide her
    show eileen happy at center
    e "Welcome to the Memory Match Game!"
    e "Test your memory skills and see how far you can go!"
    e "Are you ready?"
    
    menu:
        "Yes":
            e "Great! Let's get started. Select your difficulty level below!"
            hide eileen  # Hide Eileen when game starts
            jump play_game
        "No":
            e "Take your time. Let me know when you're ready."
            return

label play_game:
    show screen memorygrid
    
    # Update timer continuously
    python:
        while matches_found < difficulty_levels[current_difficulty]["pairs"]:
            total_time = time.time() - game_start_time
            renpy.pause(0.1, hard=True)
    
    # Game completed
    $ final_score = calculate_score()
    $ renpy.play(win_sound, channel="sound")
    
    hide screen memorygrid
    
    # Show results
    show eileen happy at center
    e "Congratulations! You completed the game!"
    e "Final Score: [final_score]"
    e "Time: [int(total_time)] seconds"
    e "Moves: [moves]"
    e "Difficulty: [current_difficulty.title()]"
    
    menu:
        "Play Again":
            hide eileen
            $ init_game(current_difficulty)
            jump play_game
        "Change Difficulty":
            hide eileen
            $ init_game("easy")  # Reset to easy, player can change
            jump play_game
        "Quit":
            e "Thanks for playing! Goodbye!"
            return

label check_match:
    $ idx1, idx2 = flipped_cards
    
    # Get the original image paths for comparison
    $ img1 = card_pairs[idx1]
    $ img2 = card_pairs[idx2]
    
    if img1 == img2:
        # Match found!
        $ renpy.play(match_sound, channel="sound")
        $ card_states[idx1]["matched"] = True
        $ card_states[idx2]["matched"] = True
        $ matches_found += 1
        $ flipped_cards = []
        $ can_flip = True
        
        if matches_found == difficulty_levels[current_difficulty]["pairs"]:
            jump play_game  # This will trigger the win message
    else:
        # No match - show both cards for a moment before flipping back
        $ renpy.play(no_match_sound, channel="sound")
        
        # Wait to show the second card
        $ renpy.pause(4)
        
        # Flip both cards back
        $ reset_flipped_cards()
    
    return