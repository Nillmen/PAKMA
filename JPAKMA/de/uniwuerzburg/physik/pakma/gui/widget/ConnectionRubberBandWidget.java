package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


/**
 *
 * @see Widget
 * @version $Revision: 1.4 $
 **/

public class ConnectionRubberBandWidget extends ConnectionLineWidget {
    private Point2D fromPos;
    private Point2D toPos;
    private int xFrom, yFrom, xTo, yTo;
    private int xArrow[];
    private int yArrow[];
    private final static int ARROW_HEIGHT = 10;
    private final static int ARROW_WIDTH = 5;

    public ConnectionRubberBandWidget( Widget fromWidget, String fromKey ) {
        super( fromWidget.getModel(), fromKey );
        fromPos = getTerminalPosition( fromWidget.getModel(), fromKey );
    }

    public void setPosition( Point2D pos ) {
        toPos = pos;
        updateBounds( fromPos, toPos );
    }

    protected void update( Observable o ) {
        if ( o==fromModel ) {
            fromPos = getTerminalPosition( fromModel, fromKey );
            updateBounds( fromPos, toPos );
        }
    }

    public void setColor( Color c ) {
        super.setColor( c );
    }

    public ControlStrategy getControl() {
        return null;
    }
}
