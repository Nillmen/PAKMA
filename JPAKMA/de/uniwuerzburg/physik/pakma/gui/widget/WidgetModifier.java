package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;

/**
 *
 * @see WidgetDecorator
 * @version $Revision: 1.13 $
 **/

public abstract class WidgetModifier extends WidgetDecorator {
    public final static int SPOT_NONE = 0;
    public final static int SPOT_UPPER_LEFT = 1;
    public final static int SPOT_UPPER_RIGHT = 2;
    public final static int SPOT_LOWER_RIGHT = 3;
    public final static int SPOT_LOWER_LEFT = 4;
    public final static int SPOT_CENTER = 5;

    public WidgetModifier( Widget widget ) {
        this( widget, Color.black );
    }

    public WidgetModifier( Widget widget, Color c ) {
        super( widget, c );
        setOpaque( false );
        widget.setModifier( this );
    }

    public void detach() {
        if ( widget.getModifier()==this )
            widget.setModifier( null );
    }

    protected void finalize() throws Throwable {
        super.finalize();
        detach();
    }    

    public void moveToFront() {
        widget.moveToFront();
        super.moveToFront();
    }

    public void moveToBack() {
        super.moveToBack();
        widget.moveToBack();
    }

    public boolean stayOnTop() {
        return false;
    }

    public int getHotSpot( int x, int y ) {
        return SPOT_NONE;
    }

    public Rectangle getChildBounds( Rectangle rect ) {
        return rect;
    }

    public Rectangle getChildBounds() {
        return getChildBounds( getBounds() );
    }

    public ControlStrategy getControl() {
        return null;
    }
}
