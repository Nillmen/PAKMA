package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


/**
 *
 * @see Widget
 * @version $Revision: 1.13 $
 **/

public class ResizeModifier extends WidgetModifier {
    protected final static int HANDLE_HEIGHT = 12;
    protected final static int HANDLE_WIDTH = 12;
    protected final static int X_OFFSET = HANDLE_WIDTH/2;
    protected final static int Y_OFFSET = HANDLE_HEIGHT/2;
    
    public ResizeModifier( Widget widget ) {
        this( widget, Color.black );
    }

    public ResizeModifier( Widget widget, Color c ) {
        super( widget, c );
        setBounds( getX()-X_OFFSET, getY()-Y_OFFSET,
                   getWidth()+HANDLE_WIDTH, getHeight()+HANDLE_HEIGHT );
    }

    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
        g.setColor( color );
        g.fillRect( 0, 0, HANDLE_WIDTH, HANDLE_HEIGHT );
        g.fillRect( getWidth()-HANDLE_WIDTH, 0, 
                    HANDLE_WIDTH, HANDLE_HEIGHT );
        g.fillRect( 0, getHeight()-HANDLE_HEIGHT, 
                    HANDLE_WIDTH, HANDLE_HEIGHT );
        g.fillRect( getWidth()-HANDLE_WIDTH, getHeight()-HANDLE_HEIGHT, 
                    HANDLE_WIDTH, HANDLE_HEIGHT );
    }

    public int getHotSpot( int x, int y ) {
        if ( !widget.isResizeable() )
            return SPOT_NONE;

        /*
        if ( x>=0 && x<HANDLE_WIDTH ) {
            if ( y>=0 && y<HANDLE_HEIGHT )
                return SPOT_UPPER_LEFT;
            else {
                y = getHeight()-y;
                if ( y>=0 && y<HANDLE_HEIGHT )
                    return SPOT_LOWER_LEFT;
            }
        } else {
            x = getWidth()-x;
            if ( x>=0 && x<HANDLE_WIDTH ) {
                if ( y>=0 && y<HANDLE_HEIGHT )
                    return SPOT_UPPER_RIGHT;
                else {
                    y = getHeight()-y;
                    if ( y>=0 && y<HANDLE_HEIGHT )
                        return SPOT_LOWER_RIGHT;
                }
            }
        }
        */

        // keine Ahnung, warum der oben stehende Code durch den untenstehenden
        // ersetzt wurde. Der nachfolgende Code hat den Nachteil, da� er
        // ineffektiver ist und noch dazu den Heap zum�llt (da diese Methode
        // recht h�ufig aufgerufen wird).
        // SFS 27.11.02
        Rectangle rect = new Rectangle( x-HANDLE_WIDTH/2, y-HANDLE_HEIGHT/2,
                                        HANDLE_WIDTH, HANDLE_HEIGHT );
        if ( rect.contains( X_OFFSET, Y_OFFSET ) )
            return SPOT_UPPER_LEFT;
        if ( rect.contains( getWidth() - X_OFFSET, Y_OFFSET ) )
            return SPOT_UPPER_RIGHT;
        if ( rect.contains( X_OFFSET, getHeight() - Y_OFFSET ) )
            return SPOT_LOWER_LEFT;
        if ( rect.contains( getWidth() - X_OFFSET, getHeight() - Y_OFFSET ) )
            return SPOT_LOWER_RIGHT;
        return SPOT_NONE;
    }

    public Rectangle getChildBounds( Rectangle rect ) {
        Rectangle r = new Rectangle( rect );
        r.grow( -X_OFFSET, -Y_OFFSET );
        return r;
    }

    public ControlStrategy getControl() {
        return new ResizeWidgetControl();
    }

    protected void update( Observable o ) {
        WidgetModel model = widget.getModel();
        setBounds( model.getInt( WidgetModel.ATTR_X )-X_OFFSET,
                   model.getInt( WidgetModel.ATTR_Y )-Y_OFFSET,
                   model.getInt( WidgetModel.ATTR_WIDTH )+HANDLE_WIDTH, 
                   model.getInt( WidgetModel.ATTR_HEIGHT )+HANDLE_HEIGHT );
    }
}
