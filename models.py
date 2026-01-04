"""
Models module for Froggit

This module contains the model classes for the Frogger game. Anything that you
interact with on the screen is model: the frog, the hedges, the lilypads, and
so on.

The classes provided in this module are sufficient for the core game. You only
need to add classes to this module if you are adding extensions to the game.
And even then, it is not clear that you need new classes. Note how the Pad class
supports both logs and lilypads (because while they look different, they behave
the same). But if you want to add turtles that can submerge underneath the frog
would probably need a custom model to track when the turtles are above water.

You are free to make any changes to these classes if you want. For example, if
you want to animate the frog movement, you might want to change the Frog class
so that it is a subclass of GSprite (which supports animation), instead of the
current class GImage.

If you are unsure about  whether to make a new class or not, please ask on
Ed Discussions. We will answer.

# Friana Engineer fe63
# 12/8/2025
"""
from consts import *
from game2d import *

# PRIMARY RULE: Models are not allowed to access anything in any module other
# than consts.py.  If you need extra information from the game level, then it
# should be a parameter in your method.


class Frog(GImage): # You are permitted to change the parent class if you wish
    """
    A class representing the frog

    The frog contains the image (or sprite if you are doing animation)
    representing the frog. For a large part of the assignment, you do not need
    to write any code here. You can just rely on the parent class GImage to
    do all the work.

    However, we do need Frog to be its own class. This class will include
    several new attributes, most notably for the code that you will use to
    smoothly move the frog about the screen. For that reason, you will need a
    new initializer to set up the frog attributes.

    Other methods in this class are up to you.  One notable method you might
    want to add is whether the frog is safe. As explained in the instructions,
    a frog is only safe if (1) the frog is at the exit or (2) both the left and
    right side of the frog are both safe on a Pad object (e.g. they collide
    with a Pad).

    If you do any animation, you may want to override the draw method, but that
    is not required.

    NOTE: The attributes x and y in GImage are NOT hidden (they are properties
    and do not need getters/setters). You do not need getters and setters for
    attributes you inherit from GImage. You only need them for new attributes
    that you create.
    """

    # LIST ALL HIDDEN ATTRIBUTES HERE
    #Attribute _isGrounded: to tell if the frog is grounded or in the air
    # Invariant: _isGrounded is a bool

    #Attribute _startJump: telling us where the frog began its jump
    #Invariant: _startJump is a tuple of two numbers (x,y), or None if the frog is not in a jump

    #Attribute _jumpTo: telling us where the frog is jumping to
    #Invariant: _jumpTo is a tuple of two numbers (x,y), or None if the frog is not in a jump

    #Attribute _airTime: how long the frog has been in the air
    #Invariant: _airTime is a float or int between (and including) 0 and FROG_SPEED

    #Attribute _reached: True if the frog has reached an exit
    #Invariant: _reached is a bool

    # GETTERS AND SETTERS (ONLY ADD IF YOU NEED THEM)

    # INITIALIZER TO SET THE FROG ATTRIBUTES
    def __init__(self, col, row):
        """
        Initializes a new Frog at the grid location (col,row).

        The frog is positioned at the center by using col and row,
        the frog faces north and begins the game grounded. The jump attributes are
        initialized so that the frog has no active jump movement.

        Precondition: col is an int >= 0
        Precondition: row is an int >= 0
        """
        super().__init__(x=(col*GRID_SIZE+(GRID_SIZE/2)),
        y=(row*GRID_SIZE+(GRID_SIZE/2)), source=FROG_IMAGE)

        self.angle = FROG_NORTH
        self._isGrounded = True
        self._airTime = 0
        self._jumpTo =(self.x,self.y)
        self._startJump =(self.x,self.y)

    # ADDITIONAL METHODS (DRAWING, COLLISIONS, MOVEMENT, ETC)
    def isGrounded(self):
        """
        Returns True if the frog is currently grounded, and False otherwise.

        A frog is grounded when it is not in the middle of a jump. The frog
        should only begin a new jump when grounded.

        Returns True if grounded,False if in the air
        """
        return self._isGrounded

    def setAngle(self,s):
        """
        Sets the angle the frog is at depending on the direction constant.

        The direction must be one of the provided constants:
        FROG_NORTH, FROG_SOUTH, FROG_EAST, or FROG_WEST. These represent the
        four orientations that the frog may face before starting a jump.

        Precondition: s is either FROG_NORTH,FROG_SOUTH,FROG_EAST,or FROG_WEST
        """
        if(s==FROG_NORTH):
            self.angle = FROG_NORTH
        if(s==FROG_SOUTH):
            self.angle = FROG_SOUTH
        if(s==FROG_EAST):
            self.angle = FROG_EAST
        if(s==FROG_WEST):
            self.angle=FROG_WEST

    def startJump(self,x,y):
        """
        Begins a new jump toward the given pixel coordinates.

        This method places the frog into the air, resets the air-time
        counter, and records both the starting position and the landing
        position. The frog will move from its starting point to the target
        point over exactly FROG_SPEED seconds.

        Precondition: x is a number(int or float)
        Precondition: y is a number(int or float)
        """
        self._isGrounded = False
        self._airTime = 0
        self._jumpTo =(x,y)
        self._startJump = (self.x,self.y)

    def moveFrog(self,dt):
        """
        Updates the frogs position while it is in the air.

        Frog moves from its starting point to the landing
        point over FROG_SPEED seconds. This method increases the airtime
        counter by dt (time in seconds), then ensures it never exceeds FROG_SPEED,
        and uses linear interpolation to compute the frogs new x and
        y positions.

        Precondition: dt is a number >= 0
        """
        self._airTime = dt+self._airTime
        if(self._airTime>FROG_SPEED):
            self._airTime = FROG_SPEED

        self.x = self._jumpTo[0]
        self.y = self._jumpTo[1]
        s=1-(self._airTime/FROG_SPEED)
        self.x = s*self._startJump[0]+(self._airTime/FROG_SPEED)*self._jumpTo[0]
        self.y = s*self._startJump[1]+(self._airTime/FROG_SPEED)*self._jumpTo[1]
        if(self._airTime == FROG_SPEED):
            self._isGrounded=True
            self._jumpTo = None
            self._startJump=None


class Pad(GImage):  # You are permitted to change the parent class if you wish
    """
    A class representing something the frog can step on.

    While this class is called Pad, to keep the game simple, we are using this
    class to represent both lilypads and logs. The only difference between the
    two is the image used to display the pad -- and this is defined in the
    level data file.

    For the most part, lilypads and logs are just drawn to the screen. There is
    no need for a lot of custom methods in this class. Indeed, the primary
    reason the class exists is so that we can use isinstance to tell the
    difference between a Pad and Hedge. With that said, you are unlikely to
    need any methods here other than the initializer.

    NOTE: The attributes x and y in GImage are NOT hidden (they are properties
    and do not need getters/setters). You do not need getters and setters for
    attributes you inherit from GImage. You only need them for new attributes
    that you create.
    """
    pass
    # LIST ALL HIDDEN ATTRIBUTES HERE

    # GETTERS AND SETTERS (ONLY ADD IF YOU NEED THEM)

    # INITIALIZER TO SET THE ATTRIBUTES
    def __init__(self, lane, col, s):
        """
        Creates a Pad at the location (lane,col).

        Pads are safe for the frog to stand on. The image source s
        determines whether this is visually a lilypad or log.

        Precondition: lane is an int >= 0
        Precondition: col is an int >= 0
        Precondition: s is a string for a valid GImage source
        """
        super().__init__(x=((col*GRID_SIZE)+(GRID_SIZE/2)),
        y=(lane*GRID_SIZE+ (GRID_SIZE/2)),source=s)
    # ADDITIONAL METHODS AS NEEDED


class Hedge(GImage):  # You are permitted to change the parent class if you wish
    """
    A class representing terrain that blocks the frog.

    A hedge blocks frog movement. It does not kill the frog, like drowning does.
    But it does prevent the frog from moving in a certain direction. When
    combined with strong currents, this can create some interesting challenges.

    While it is not required, you may want to write code in this class to
    determine whether a hedge blocks the frog. Note that, to block a frog, we
    only require that one side (not both) of the frog overlap with this hedge.

    NOTE: The attributes x and y in GImage are NOT hidden (they are properties
    and do not need getters/setters). You do not need getters and setters for
    attributes you inherit from GImage. You only need them for new attributes
    that you create.
    """

    # LIST ALL HIDDEN ATTRIBUTES HERE

    # GETTERS AND SETTERS (ONLY ADD IF YOU NEED THEM)

    # INITIALIZER TO SET THE ATTRIBUTES
    def __init__(self, lane, col, s):
        """
        Creates a Hedge at the location (lane,col).

        Hedges block the frog from going on them/moving. It does not kill the frog.

        Precondition: lane is an int >= 0
        Precondition: col is an int >= 0
        Precondition: s is a string for a valid GImage source
        """
        super().__init__(x=((col*GRID_SIZE)+(GRID_SIZE/2)),
        y=(lane*GRID_SIZE+ (GRID_SIZE/2)),source=s)
    # ADDITIONAL METHODS (e.g. COLLISIONS) AS NEEDED


class Exit(GImage):  # You are permitted to change the parent class if you wish
    """
    A class representing one of the required exits.

    An exit is similar to a Pad object in that a frog can safely step on it.
    However, when a frog steps on an exit, it stops there. And the game moves
    to the next frog. An exit can only have one frog on it, and the game is won
    when all exits have a frog.

    If an exit already contains a frog, then it acts as a hedge, blocking any
    other frog from moving through it. Because the behavior of the exit depends
    on whether or not it has a frog, you are definitely going to want to add a
    new attribute to track that. You also want to override the draw method to
    show a frog at the exit if it is occupied.

    NOTE: The attributes x and y in GImage are NOT hidden (they are properties
    and do not need getters/setters). You do not need getters and setters for
    attributes you inherit from GImage. You only need them for new attributes
    that you create.
    """

    # LIST ALL HIDDEN ATTRIBUTES HERE
    # Attribute _reached: to tell if an exit is occupied or not
    # Invariant: _reached is a bool
    # GETTERS AND SETTERS (ONLY ADD IF YOU NEED THEM)
    def isOcc(self):
        """Returns True if this exit already has a frog."""
        return self._reached

    def setOcc(self,v):
        """
        Sets whether the exit is occupied or not.
        Precondition: v is a bool
        """
        self._reached = v
    # INITIALIZER TO SET THE ATTRIBUTES
    def __init__(self, lane, col, s):
        """
        Initializes the Exit at (lane,col).
        Uses super to obtain properties of the parent class, GImage.

        Precondition: lane is an int>=0
        Precondition: col is an int>=0
        Precondition: s is a string a string for a valid GImage
        """
        super().__init__(x=((col*GRID_SIZE)+(GRID_SIZE/2)),
        y=(lane*GRID_SIZE+ (GRID_SIZE/2)),source=s)
        self._reached = False
    # ADDITIONAL METHODS (DRAWING, COLLISIONS, ETC)
    def draw(self, view):
        """
        override the draw method to show a frog at the exit if it is occupied.

        Precondition: view is a GView object
        """
        super().draw(view)

        if(self._reached==True):
            bluimg = GImage(x=self.x, y=self.y,width=GRID_SIZE, height=GRID_SIZE,
            source=FROG_SAFE)
            bluimg.draw(view)

# IF YOU NEED ADDITIONAL MODEL CLASSES, THEY GO HERE
