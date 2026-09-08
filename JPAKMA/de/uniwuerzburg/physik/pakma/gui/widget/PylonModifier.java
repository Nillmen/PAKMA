package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


/**
 * Einfacher Modifier f�r PylonWidgets, die nur verschoben werden
 * k�nnen.
 *
 * @see Widget
 * @version $Revision: 1.5 $
 **/

public class PylonModifier extends WidgetModifier {
    public PylonModifier( PylonWidget widget ) {
        super( widget, Color.blue );
        setBounds( widget.getBounds() );
    }

    public int getHotSpot( int x, int y ) {
        return SPOT_CENTER;
    }

    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
        g.setColor( color );
        g.fillRect( 0, 0, getWidth(), getHeight() );
    }

    public ControlStrategy getControl() {
        return new PylonWidgetControl();
    }

    protected void update( Observable o ) {
        Object obj = model.get( ((PylonWidget)getWidget()).getKey() );
        if ( obj instanceof Point2D ) {
            Point2D p = (Point2D)obj;
            setBounds( (int)p.getX()-widget.getWidth()/2,
                       (int)p.getY()-widget.getHeight()/2,
                       widget.getWidth(), widget.getHeight() );
        }
    }
}
