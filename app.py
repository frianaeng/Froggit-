"""
Primary module for Froggit

This module contains the main controller class for the Froggit application.
There is no need for any additional classes in this module. If you need more
classes, 99% of the time they belong in either the level module or the models
module. If you are unsure about where a new class should go, post a question on
Ed Discussions.

# Friana Engineer fe63
# 12/06/2025
"""
from consts import *
from game2d import *
from level  import *
import introcs

from kivy.logger import Logger


# PRIMARY RULE: Froggit can only access attributes in level.py via getters/setters
# Froggit is NOT allowed to access anything in models.py.


class Froggit(GameApp):
    """
    The primary controller class for the Froggit application

    This class extends GameApp and implements the various methods necessary for
    processing the player inputs and starting/running a game.

        Method start begins the application.

        Method update either changes the state or updates the Level object

        Method draw displays the Level object and any other elements on screen

    Because of some of the weird ways that Kivy works, you SHOULD NOT create an
    initializer __init__ for this class. Any initialization should be done in
    the start method instead. This is only for this class. All other classes
    behave normally.

    Most of the work handling the game is actually provided in the class Level.
    Level should be modeled after subcontrollers.py from lecture, and will have
    its own update and draw method.

    The primary purpose of this class is managing the game state: when is the
    game started, paused, completed, etc. It keeps track of that in a hidden
    attribute

    Attribute view: The game view, used in drawing (see examples from class)
    Invariant: view is an instance of GView and is inherited from GameApp

    Attribute input: The user input, used to control the ship and change state
    Invariant: input is an instance of GInput and is inherited from GameApp
    """
    # HIDDEN ATTRIBUTES
    # Attribute _state: The current state of the game (taken from const.py)
    # Invariant: _state is one of STATE_INACTIVE, STATE_NEWWAVE, STATE_PAUSED,
    #            STATE_ACTIVE, STATE_CONTINUE
    #
    # Attribute _level: The subcontroller for a level, managing the game
    # Invariant: _level is a Level object or None if there is no level is
    #            currently active
    #
    # Attribute _title: The title of the game
    # Invariant: _title is a GLabel, or None if there is no title to display
    #
    # Attribute _text: A message to display to the player
    # Invariant: _text is a GLabel, or None if there is no message to display

    # LIST MORE ATTRIBUTES (AND THEIR INVARIANTS) HERE IF NECESSARY



    # DO NOT MAKE A NEW INITIALIZER!

    # THREE MAIN GAMEAPP METHODS
    def start(self):
        """
        Initializes the application.

        This method is distinct from the built-in initializer __init__ (which
        you should not override or change). This method is called once the
        game is running. You should use it to initialize any game specific
        attributes.

        This method should make sure that all of the attributes satisfy the
        given invariants. When done, it sets the state to STATE_INACTIVE and
        creates both the title and a message saying that the user should press
        a key to play a game.
        """
        self._title = GLabel(text="FROGGIT",font_size=ALLOY_LARGE,
        linecolor='green',x=GAME_WIDTH/2,
        y=(GAME_HEIGHT/2)+150,font_name=ALLOY_FONT)

        self._text = GLabel(text="Press s to start",font_size=ALLOY_MEDIUM,
        linecolor='black',x=GAME_WIDTH/2,y=GAME_HEIGHT/2 - 50,
        font_name=ALLOY_FONT)

        self._state = STATE_INACTIVE
        self._level=None

        # IMPLEMENT ME


    def update(self,dt):
        """
        It is the method that does most of the work. It is NOT in charge of
        playing the game. That is the purpose of the class Level. The primary
        purpose of this game is to determine the current state, and -- if the
        game is active -- pass the input to the Level object to play the game.

        As part of the assignment, you are allowed to add your own states.
        However, at a minimum you must support the following states:
        STATE_INACTIVE, STATE_LOADING, STATE_ACTIVE, STATE_PAUSED,
        STATE_CONTINUE, and STATE_COMPLETE. Each one of these does its own
        thing and might even needs its own helper. We describe these below.

        STATE_INACTIVE: This is the state when the application first opens.
        It is a paused state, waiting for the player to start the game. It
        displays the title and a simple message on the screen. The application
        remains in this state so long as the player never presses a key.

        STATE_LOADING: This is the state that creates a new level and shows it
        on the screen. The application switches to this state if the state was
        STATE_INACTIVE in the previous frame, and the player pressed a key.
        This state only lasts one animation frame (the amount of time to load
        the data from the file) before switching to STATE_ACTIVE. One of the
        key things about this level is that it resizes the window to match the
        level file.

        STATE_ACTIVE: This is a session of normal gameplay. The player can
        move the frog towards the exit, and the game will move all terrain
        (lilypads, logs, hedges, etc...) relative to the current. All of this
        should be handled inside of class Level (NOT in this class). Hence the
        Level class should have  an update() method, just like the subcontroller
        example in lecture.

        STATE_PAUSED: Like STATE_INACTIVE, this is a paused state. However,
        the game is still visible on the screen.

        STATE_CONTINUE: This state restores the frog after it was either killed
        or reached safety. The application switches to this state if the state
        was STATE_PAUSED in the previous frame, and the player pressed a key.
        This state only lasts one animation frame before switching to
        STATE_ACTIVE.

        STATE_COMPLETE: The level is over (all lives are lost or all frogs are
        safe), and is either won or lost.

        You are allowed to add more states if you wish. Should you do so, you
        should describe them here.

        dt is the time in seconds since last update
        Precondition: dt is a number (int or float)
        """
        if(self._state==STATE_INACTIVE):
            if(self.input.is_key_pressed('s')):

                self._state= STATE_LOADING
                self._text=None
                self._title=None

        elif(self._state == STATE_LOADING):

            d=self._diffLoad(DEFAULT_LEVEL)

        elif(self._state==STATE_ACTIVE):
            self._levelProcess(dt)

        elif(self._state==STATE_PAUSED):

            if(self.input.is_key_pressed('c')):
                self._state=STATE_CONTINUE
        elif(self._state==STATE_CONTINUE):
            self._text = None
            d = self.load_json(DEFAULT_LEVEL)
            self._level.setFrog(Frog(d['start'][0],d['start'][1]))

            self._state = STATE_ACTIVE


    def draw(self):
        """
        Draws the game objects to the view.

        Every single thing you want to draw in this game is a GObject. To draw
        a GObject g, simply use the method g.draw(self.view). It is that easy!

        While this class will draw the welcome message, most of the game
        terrain (e.g. logs and lilypads) are attributes of Level. In order to
        draw them, you either need to add getters for these attributes or you
        need to add a draw method to the class Level. We suggest the latter.
        See the example subcontroller.py from lecture.
        """

        if(self._title is not None):
            self._title.draw(self.view)

        if(self._level is not None):
            self._level.draw(self.view)

    #    if(self._text and self._state == STATE_COMPLETE):
    #        self._text.draw(self.view)

        if(self._text is not None):
            self._text.draw(self.view)

    #    if(self._state == STATE_PAUSED and self._text):
    #        self._text.draw(self.view)
        # IMPLEMENT ME


    # HELPER METHODS FOR THE STATES GO HERE
    def _levelProcess(self,dt):
        """
        Is in control of the winning message, loosing, and continuing after death
        Precondition: dt is a number (int or float)
        """
        if(self._state==STATE_ACTIVE):

            if(self._level.update(self.input,dt)):

                self._level._frog = None
                if(self._level.getLive() == 0):

                    self._text = GLabel(text= "YOU LOSE",font_size=ALLOY_LARGE,
                    font_name=ALLOY_FONT,x = self.width/2, y=self.height/2,
                    fillcolor='green', linecolor='white')
                    self._state = STATE_COMPLETE


                elif(self._level.winCheck()):
                    self._text = GLabel(text="YOU WIN",font_size=ALLOY_LARGE,
                    font_name=ALLOY_FONT,x=self.width/2, y=self.height/2,
                    fillcolor='green',linecolor='white')
                    self._state = STATE_COMPLETE

                else:
                    self._text = GLabel(text= "PRESS 'C' TO CONTINUE",
                    font_size=ALLOY_SMALL,font_name=ALLOY_FONT,x = self.width/2,
                    y=self.height/2,fillcolor='green',linecolor = 'white')
                    self._state = STATE_PAUSED

    def _diffLoad(self, filename):
        """
        loads JSON. If it is malformed, it shows a message instead of crashing.
        Returns JSON if successful.

        Precondition: filename is a JSON
        """
        try:
            dj = self.load_json(filename)
            self._level = Level(dj)
            self.width = self._level.getWidth()
            self.height = self._level.getHeight()
            self._state = STATE_ACTIVE

        except Exception as e:
            Logger.info(type(e).__name__ + ': ' + str(e))
            self._text = GLabel(text="Error Loading"+"\n"+filename,
            font_size=ALLOY_MEDIUM,font_name=ALLOY_FONT,x=self.width/2,
            y=self.height/2,linecolor='black')
            self._state = STATE_INACTIVE
