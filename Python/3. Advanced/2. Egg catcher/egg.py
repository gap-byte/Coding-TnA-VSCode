from itertools import cycle  # Imports cycle, which repeats through a list of items indefinitely.
from random import randrange  # Imports randrange, which chooses a random integer within a range.
from tkinter import Canvas, Tk, messagebox, font  # Imports the Tkinter tools used to create and control the game window.

canvas_width = 800  # Sets the game area's width in pixels.
canvas_height = 400  # Sets the game area's height in pixels.

root = Tk()  # Creates the main game window.
root.title("Egg Catcher")  # Sets the text shown in the window title bar.

c = Canvas(root, width=canvas_width, height=canvas_height, background="deep sky blue")  # Creates the drawing area.
# The Canvas uses canvas_width and canvas_height for its size and has a sky-blue background.

c.create_rectangle(-5, canvas_height-100, canvas_width+5, canvas_height+5, fill="sea green", width=0)
# Draws a green ground rectangle that extends slightly beyond both sides and the bottom of the canvas.
c.create_oval(-80, -80, 120, 120, fill='orange', width=0)
# Draws a partly visible orange sun circle near the top-left corner.
c.pack()  # Adds the Canvas to the window and makes it visible.

color_cycle = cycle(["light blue", "light green", "light pink", "light yellow", "light cyan"])
# Creates a repeating sequence of colors to use for newly created eggs.

egg_width = 45  # Sets the egg's width in pixels.
egg_height = 55  # Sets the egg's height in pixels.

egg_score = 10  # Sets how many points a caught egg gives.

egg_speed = 500  # Sets the delay, in milliseconds, for repeating egg movement updates.

egg_interval = 4000  # Sets the delay, in milliseconds, between creating new eggs.

difficulty = 0.95  # Sets how much smaller egg timing values become after each caught egg.

catcher_color = "blue"  # Sets the catcher arc's outline color.
catcher_width = 100  # Sets the catcher area/size used to calculate its position.
catcher_height = 100  # Sets the catcher area/size used vertically.
catcher_startx = canvas_width / 2 - catcher_width / 2  # Calculates the catcher area's left position.
catcher_starty = canvas_height - catcher_height - 20  # Calculates the catcher area's top position.
catcher_startx2 = catcher_startx + catcher_width  # Calculates the catcher area's right position.
catcher_starty2 = catcher_starty + catcher_height  # Calculates the catcher area's bottom position.

catcher = c.create_arc(catcher_startx, catcher_starty, catcher_startx2, catcher_starty2, start=200, extent=140, style="arc", outline=catcher_color, width=3)
# Draws the catcher as an arc using the calculated position and style settings.

game_font = font.nametofont("TkFixedFont")  # Gets Tkinter's fixed-font object for the game text.
game_font.config(size=18)  # Changes that font to 18 pixels tall.


score = 0  # Starts the player's score at zero.
score_text = c.create_text(10, 10, anchor="nw", font=game_font, fill="darkblue", text="Score: "+ str(score))
# Creates the score label near the top-left, using the current score value.

lives_remaining = 3  # Starts the player with three lives.
lives_text = c.create_text(canvas_width-10, 10, anchor="ne", font=game_font, fill="darkblue", text="Lives: "+ str(lives_remaining))
# Creates the lives label near the top-right, using the current lives value.

eggs = []  # Creates an empty list that will hold the Canvas IDs of active eggs.

def create_egg():
    # Defines the function that creates a new egg and schedules another egg creation.
    x = randrange(10, 740)  # Chooses a random horizontal starting position.
    y = 40  # Sets the egg's starting vertical position near the top.
    new_egg = c.create_oval(x, y, x+egg_width, y+egg_height, fill=next(color_cycle), width=0)
    # Creates an egg oval and takes the next color from the repeating color sequence.
    eggs.append(new_egg)  # Adds the new egg's Canvas ID to the active-eggs list.
    root.after(egg_interval, create_egg)  # Schedules this function to run again after egg_interval milliseconds.

def move_eggs():
    # Defines the function that moves every active egg downward.
    for egg in eggs:
        # Repeats the following block once for each egg in the active-eggs list.
        (eggx, eggy, eggx2, eggy2) = c.coords(egg)  # Reads the egg's left, top, right, and bottom coordinates.
        c.move(egg, 0, 10)  # Moves the egg 10 pixels downward and not sideways.
        if eggy2 > canvas_height:
            # Checks whether the egg's bottom has passed the bottom edge of the canvas.
            egg_dropped(egg)  # Runs the dropped-egg handling function for this egg.
    root.after(egg_speed, move_eggs)  # Schedules egg movement to run again after egg_speed milliseconds.

def egg_dropped(egg):
    # Defines the function that handles an egg missed by the catcher.
    eggs.remove(egg)  # Removes the egg's ID from the active-eggs list.
    c.delete(egg)  # Deletes the egg drawing from the Canvas.
    lose_a_life()  # Reduces the player's remaining lives and updates the lives label.
    if lives_remaining == 0:
        # Checks whether the player has no lives left.
        messagebox.showinfo("Game Over!", "Final Score: "+ str(score))  # Opens a game-over message showing the final score.
        root.destroy()  # Closes and destroys the main game window.

def lose_a_life():
    # Defines the function that removes one life.
    global lives_remaining  # Allows this function to change the lives_remaining variable outside the function.
    lives_remaining -= 1  # Subtracts one from the remaining lives.
    c.itemconfigure(lives_text, text="Lives: "+ str(lives_remaining))  # Updates the lives label on the Canvas.

def check_catch():
    # Defines the function that checks for eggs touching or passing through the catcher area.
    (catcherx, catchery, catcherx2, catchery2) = c.coords(catcher)  # Reads the catcher arc's bounding coordinates.
    for egg in eggs:
        # Repeats the catch check once for each active egg.
        (eggx, eggy, eggx2, eggy2) = c.coords(egg)  # Reads the egg's bounding coordinates.
        if catcherx < eggx and eggx2 < catcherx2 and catchery2 - eggy2 < 40:
            # Checks that the egg is horizontally inside the catcher and close enough vertically.
            eggs.remove(egg)  # Removes the caught egg from the active-eggs list.
            c.delete(egg)  # Deletes the caught egg drawing from the Canvas.
            increase_score(egg_score)  # Adds egg_score points and applies difficulty changes.
    root.after(100, check_catch)  # Schedules another catch check after 100 milliseconds.

def increase_score(points):
    # Defines the function that awards points and makes later egg timing faster.
    global score, egg_speed, egg_interval  # Allows this function to change score and both timing variables.
    score += points  # Adds the supplied point value to the score.
    egg_speed = int(egg_speed * difficulty)  # Reduces the egg-movement update delay.
    egg_interval = int(egg_interval * difficulty)  # Reduces the delay between newly created eggs.
    c.itemconfigure(score_text, text="Score: "+ str(score))  # Updates the score label on the Canvas.

def move_left(event):
    # Defines the function that moves the catcher left when the left-arrow key is pressed.
    (x1, y1, x2, y2) = c.coords(catcher)  # Reads the catcher arc's current bounding coordinates.
    if x1 > 0:
        # Checks that the catcher is not already beyond the canvas's left edge.
        c.move(catcher, -20, 0)  # Moves the catcher 20 pixels to the left.

def move_right(event):
    # Defines the function that moves the catcher right when the right-arrow key is pressed.
    (x1, y1, x2, y2) = c.coords(catcher)  # Reads the catcher arc's current bounding coordinates.
    if x2 < canvas_width:
        # Checks that the catcher is not already beyond the canvas's right edge.
        c.move(catcher, 20, 0)  # Moves the catcher 20 pixels to the right.

c.bind("<Left>", move_left)  # Calls move_left when the left-arrow key is pressed.
c.bind("<Right>", move_right)  # Calls move_right when the right-arrow key is pressed.
c.focus_set()  # Gives the Canvas keyboard focus so arrow-key presses are received.
root.after(1000, create_egg)  # Starts egg creation for the first time after 1000 milliseconds.
root.after(1000, move_eggs)  # Starts egg movement updates for the first time after 1000 milliseconds.
root.after(1000, check_catch)  # Starts catch checking for the first time after 1000 milliseconds.
root.mainloop()  # Starts Tkinter's event loop and keeps the game window running.
