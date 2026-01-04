"""
Subcontroller module for Froggit

This module contains the subcontroller to manage a single level in the Froggit
game. Instances of Level represent a single game, read from a JSON. Whenever
you load a new level, you are expected to make a new instance of this class.

The subcontroller Level manages the frog and all of the obstacles. However,
those classes are all defined in models.py. The only thing in this class is
the level class, which manages the game objects.

This module should not contain any classes other than Level. If you need a new
class, it should go in the the models.py module.

# Friana Engineer fe63
# 12/8/2025
"""
from game2d import *
from consts import *
from models import *

# PRIMARY RULE: Level can only access attributes in models.py using getters
# and setters. Level is NOT allowed to access anything in app.py (Subcontrollers
# are not permitted to access anything in their parent. To see why, take CS 3152)

#getter is only if it needs to be accesed somewhere else
class Level(object):
    """
    This class controls a single level of Froggit.

    This subcontroller has a reference to the frog and the game terrain. The
    terrain is broken up into individual lanes. Each lane is a list of objects
    from classes defined in models.py. Hence the terrain is essentially a 2d
    list of game objects representing how to display objects to the screen.

    If you want to pause the game, tell this controller to draw, but do not
    update. See subcontrollers.py from lecture for an example. This class will
    be similar to that one in many ways.

    All attributes of this class are to be hidden. No attribute should be
    accessed  without going through a getter/setter first. However, just
    because you have an attribute does not mean that you have to have a getter
    for it. For example, the Froggit app probably never needs to access the
    attribute for the Frog object, so there is no need for a getter.

    The one thing you DO need a getter for is the width and height. The width
    and height of a level is different than the default width and height and
    the window needs to resize to match. That resizing is done in the Froggit
    app, and so it needs to access these values in the level. The height value
    should include one extra grid square to support the number of lives meter.
    """

    # LIST ALL HIDDEN ATTRIBUTES HERE
    # Attribute _w: the width of the level in pixels
    # Invariant: _w is a positive number (int or float)

    # Attribute _h: the height of the level in pixels (excluding the extra lives row)
    # Invariant: _h is a positive number (int or float)

    # Attribute _live: the list of life icons remaining
    # Invariant: _live is a list of GImage objects

    # Attribute _livesLabel: the label displaying the word 'Lives'
    # Invariant: _livesLabel is a GLabel

    # Attribute _lanes: the terrain lanes of this level
    # Invariant: _lanes is a 2D list of Pad, Hedge, or Exit objects

    # Attribute _water: the background water tile for the level
    # Invariant: _water is a GTile

    # Attribute _frog: the frog currently in the level
    # Invariant: _frog is a Frog object or None if the frog is removed

    # GETTERS AND SETTERS (ONLY ADD IF YOU NEED THEM)
    def getFrog(self):
        """
        Returning the frog.
        """
        return self._frog

    def setFrog(self,f):
        """
        Setting the frog.
        Precondition: f is a frog
        """
        self._frog=f

    def getLive(self):
        """
        Returns the number of remaining lives of the frog.

        Precondition: self._live is a list of GImage objects.
        """
        return len(self._live)

    def getWidth(self):
        """
        Returns the width of the level in pixels
        """
        return self._w

    def getHeight(self):
        """
        Returns the height of the level in pixels.
        """
        return self._h+GRID_SIZE


    # INITIALIZER (standard form) TO CREATE THE FROG AND LANES
    def __init__(self,d):
        """
        Creates the water background,frog, terrain lanes (Pad/Hedge/Exit),
        currents list, and life display.
        The window size in pixels is computed.

        Precondition: d is a valid level dictionary loaded from a JSON file
        """

        self._w= d['size'][0]*GRID_SIZE
        self._h= d['size'][1]*GRID_SIZE
        self._live = []

        self._currents=d['currents']
        for i in range(0,FROG_LIVES):
            self._live.append(GImage(source=FROG_HEAD,width=GRID_SIZE,
            height = GRID_SIZE,x= GRID_SIZE/2+
            self._w-(FROG_LIVES-i)*GRID_SIZE,y=self._h+GRID_SIZE/2))

        self._livesLabel = GLabel(y=self._h+GRID_SIZE/2,text = 'Lives:',
        font_name = ALLOY_FONT,font_size= ALLOY_SMALL,linecolor='green')
        m=self._livesLabel.width/2
        self._livesLabel.x = self._w//2

        self._livesLabel.right = self._w - FROG_LIVES * GRID_SIZE

        self._lanes=[]
        temp = d['lanes']
        for i in range(len(d['lanes'])):
            tempSub = []
            for j in range(len(temp[i])):
                if(temp[i][j]['type']=='hedge'):
                    tempSub.append(Hedge(i,temp[i][j]['column'],temp[i][j]['image']))
                if(temp[i][j]['type']=='pad'):
                    tempSub.append(Pad(i, temp[i][j]['column'], temp[i][j]['image']))
                if(temp[i][j]['type']=='exit'):
                    tempSub.append(Exit(i, temp[i][j]['column'], temp[i][j]['image']))
            self._lanes.append(tempSub)

        self._water = GTile(left=0,bottom=0,width = self._w,height = self._h,
        source = WATER_IMAGE)
        self._frog =Frog(d['start'][0],d['start'][1])


    # UPDATE METHOD TO MOVE THE FROG AND UPDATE ALL OF THE LANES
    def update(self,input,dt):
        """
        Updates the level state for one animation frame.

        This method processes the frog movement,collision events, win conditions,
        dragging the terrain, and death states

        Returns True if the frog died or player reached all exits.returns False
        otherwise.

        input is the current input state (used to check pressed keys)
        dt is the time in seconds

        Precondition: dt is a float >= 0
        Precondition: input is an instance of GInput
        """
        g=self._frog
        leftX  = g.x - FROG_RADIUS
        rightX = g.x + FROG_RADIUS

        if(self.winCheck()==True):
            return True

        if(g.isGrounded()):
            if(self._checkExitCollision(leftX,rightX,g)):
                return True

            if(input.is_key_down('up')):
                self._moveUp(g)

            elif(input.is_key_down('down')):
                self._moveDown(g)

            elif(input.is_key_down('right')):
                self._moveRight(g)

            elif(input.is_key_down('left')):
                self._moveLeft(g)

        else:
            g.moveFrog(dt)

        if(self._frogMoveWithL(dt)):
            if(len(self._live) > 0):
                self._live[-1].visible = False
                self._live = self._live[:-1]
            self._frog = None
            return True

        if(self._checkWaterDeath()):
            return True



    # DRAW METHOD TO DRAW THE FROG AND THE INDVIDUAL LANES
    def draw(self,view):
        """
        Draws the lanes, water, and lives label.
        Precondition: view is a GView object
        """

        self._water.draw(view)

        for i in range(len(self._lanes)):
            for y in range(len(self._lanes[i])):
                self._lanes[i][y].draw(view)
        for i in range(len(self._live)):
            self._live[i].draw(view)
        self._livesLabel.draw(view)

        if(self._frog is not None):
            self._frog.draw(view)
    # ANY NECESSARY HELPERS (SHOULD BE HIDDEN)

    def _moveUp(self,g):
        """
        Moves the frog up when up arrow key is pressed
        Precondition: g is a frog
        """
        goY = GRID_SIZE
        hedgeBlock = False
        g.setAngle(FROG_NORTH)
        theX= self._frog.x
        theY= self._frog.y + goY
        leftX  = theX - FROG_RADIUS
        rightX = theX + FROG_RADIUS

        if(theY>= GRID_SIZE/2 and theY<= self._h - GRID_SIZE/2):
            checkI = int(theY/GRID_SIZE)
            for o in self._lanes[checkI]:
                if(isinstance(o,Hedge)or(isinstance(o,Exit) and o.isOcc())):
                    if(o.contains((theX,theY)) or o.contains((rightX,theY))
                        or o.contains((leftX,theY))):
                        hedgeBlock = True

            if(hedgeBlock == False):
                g.startJump(self._frog.x,self._frog.y+goY)

    def _moveDown(self,g):
        """
        Moves the frog down when down arrow key is pressed
        Precondition: g is a frog
        """
        goY = -1*GRID_SIZE
        g.setAngle(FROG_SOUTH)
        theX = self._frog.x
        hedgeBlock = False
        theY = self._frog.y + goY
        leftX  = theX - FROG_RADIUS
        rightX = theX + FROG_RADIUS

        if(theY>= GRID_SIZE/2 and theY<= self._h - GRID_SIZE/2):
            checkI = int(theY/GRID_SIZE)
            for o in self._lanes[checkI]:
                if(isinstance(o,Hedge)or(isinstance(o,Exit) and o.isOcc())):
                    if(o.contains((theX,theY))or o.contains((leftX,theY)) or
                         o.contains((rightX,theY))):
                        hedgeBlock = True

            if(hedgeBlock == False):
                g.startJump(self._frog.x,self._frog.y+goY)


    def _moveRight(self,g):
        """
        Moves the frog right when right arrow key is pressed
        Precondition: g is a frog
        """
        goX = GRID_SIZE
        g.setAngle(FROG_EAST)
        hedgeBlock = False
        theX = self._frog.x + goX
        theY = self._frog.y
        leftX  = theX - FROG_RADIUS
        rightX = theX + FROG_RADIUS
        if(theX >= 0 and theX <= self._w):
            checkI = int(theY/GRID_SIZE)
            for o in self._lanes[checkI]:
                if(isinstance(o,Hedge)or(isinstance(o,Exit) and o.isOcc())):
                    if(o.contains((theX,theY)) or o.contains((leftX,theY))
                        or o.contains((rightX,theY))):
                        hedgeBlock = True

            if(hedgeBlock == False):
                g.startJump(self._frog.x+goX,self._frog.y)

    def _moveLeft(self,g):
        """
        Moves the frog left when left arrow key is pressed
        Precondition: g is a frog
        """
        goX = -1*GRID_SIZE
        hedgeBlock = False
        g.setAngle(FROG_WEST)
        theX = self._frog.x + goX
        theY = self._frog.y
        leftX  = theX - FROG_RADIUS
        rightX = theX + FROG_RADIUS
        if(theX>= 0 and theX<= self._w):
            checkI = int(theY/GRID_SIZE)
            for o in self._lanes[checkI]:
                if(isinstance(o,Hedge)or(isinstance(o,Exit) and o.isOcc())):
                    if(o.contains((theX,theY)) or
                        o.contains((leftX,theY)) or o.contains((rightX,theY))):

                        hedgeBlock= True

            if(hedgeBlock==False):
                g.startJump(self._frog.x+goX,self._frog.y)


    def _isFrogKill(self):
        """
        Checks if a grounded frog is standing in the water with no safety.
        Uses left/right hitbox edges rather than the center. The frog survives
        only if at least one edge is inside a Pad or an unoccupied Exit.

        Returns True when the frog is grounded and both edges are unsupported.
        Returns False otherwise.
        """

        laneI = int(self._frog.y//GRID_SIZE)
        leftX  = self._frog.x - FROG_RADIUS
        rightX = self._frog.x + FROG_RADIUS
        lSafe = False
        rSafe = False
        for o in self._lanes[laneI]:
            if(isinstance(o, Pad) or isinstance(o, Exit)):
                if(o.contains((leftX,self._frog.y))):
                    lSafe = True
                if(o.contains((rightX,self._frog.y))):
                    rSafe = True

        if((lSafe==False and rSafe ==True) or (lSafe==True and rSafe==False)or
             (lSafe==False and rSafe ==False)):
            return True
        else:
            return False

    def winCheck(self):
        """
        Iterates through all the lanes and only returns True after all 3 exits
        have been occupied.
        """
        for l in self._lanes:
            for o in l:
                if(isinstance(o,Exit) and not o.isOcc()):
                    return False
        return True

    def _frogMoveWithL(self,dt):
        """
        Moves all lane objects according to the current speeds and wraps objects
        when they move off of the screen boundary.

        If the frog is grounded and standing on a Pad or free Exit then the frog
        is dragged by the current.

        Returns True if dragged frog exits screen and dies.
        Returns False otherwise.

        Precondition: dt is a float and dt>=0
        """
        for lanei in range(0,len(self._lanes)):
            speed = self._currents[lanei]

            for o in self._lanes[lanei]:
                o.x += dt*speed
                if(o.x - GRID_SIZE/2 > self._w):
                    o.x =o.x- (self._w + GRID_SIZE)

                if(o.x+ GRID_SIZE/2 < 0):
                    o.x += (self._w + GRID_SIZE)


        if(self._frog is not None and self._frog.isGrounded()):
            frogL = int(self._frog.y//GRID_SIZE)

            lefX = self._frog.x - FROG_RADIUS
            riX = self._frog.x + FROG_RADIUS

            onLand = False
            for o in self._lanes[frogL]:
                if(isinstance(o,Pad) or (isinstance(o,Exit) and not o.isOcc())):
                    if(o.contains((lefX,self._frog.y)) or
                        o.contains((riX,self._frog.y))):
                        onLand = True

                        if(onLand==True):
                            self._frog.x += self._currents[frogL]*dt
                            if((self._frog.x-FROG_RADIUS<0) or
                                (self._frog.x+FROG_RADIUS>self._w)):
                                return True

    def _checkExitCollision(self,leftX,rightX,g):
        """Returns True if the frog touches an unoccupied Exit and also marks it
        as occupied.

        leftX and rightX give the X positions of the hitbox edge of the frog (g).

        Precondition: leftX is a float
        Precondition: rightX is a float
        Precondition: g is a frog
        """
        laneInd = int(g.y//GRID_SIZE)

        for o in self._lanes[laneInd]:
            if(isinstance(o,Exit) and o.contains((leftX,g.y))
                and o.contains((rightX,g.y))):
                if(o.isOcc()==False):
                    o.setOcc(True)
                    self._frog = None
                    return True

        return False

    def _checkWaterDeath(self):
        """Returns True if the frog is in the water and removes a life & the frog."""
        g = self._frog
        if(g is not None and g.isGrounded() and self._isFrogKill()):

            if(len(self._live)>0):
                self._live[-1].visible = False
                self._live= self._live[0:-1]

            self._frog = None
            return True

        return False
