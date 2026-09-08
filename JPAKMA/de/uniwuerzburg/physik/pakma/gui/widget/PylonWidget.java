package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.awt.geom.*;
import java.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;

/**
 * Das PylonWidget ist ein Tr�gerelement f�r das
 * VectorWidget. VectorWidget ben�tigen zwei Widgets als Auflage:
 * entweder ein PylonWidget oder ein allgemeines Widget. Im
 * Unterschied zu normalen Widgets haben PylonWidgets die Eigenschaft,
 * nur im Design-Modus sichtbar zu sein und sie besitzen einen
 * speziellen Modifier.
 *
 * @version $Revision: 1.5 $
 * @see VectorWidget
 **/
public class PylonWidget extends ConnectionWidgetBase {
    protected static final int size = 6;
    protected String key;

    public PylonWidget( WidgetModel model, String key ) {
        this.key = key;
        attachModel( model );
    }

    public String getKey() {
        return key;
    }

    public boolean isResizeable() {
        return false;
    }

    public WidgetModifier getMoveModifier() {
        return new PylonModifier( this );
    }

    public WidgetModifier getResizeModifier() {
        return getMoveModifier();
    }

    public Point2D getPosition() {
        return new Point( getX()+getWidth()/2,
                          getY()+getHeight()/2 );
    }

    public void setPosition( Point2D pos ) {
        setBounds( (int)pos.getX()-size/2,
                   (int)pos.getY()-size/2,
                   size, size );
    }

    public void paintComponent( Graphics g ) {
        if ( isDesignMode() ) {
            super.paintComponent( g );
            g.setColor( Color.black );
            g.fillRect( 0, 0, getWidth()-1, getHeight()-1 );
            g.setColor( Color.gray );
            g.drawRect( 0, 0, getWidth()-1, getHeight()-1 );
        }
    }

    protected void update( Observable o ) {
        Object obj = model.get( getKey() );
        if ( obj instanceof Point2D )
            setPosition( (Point2D)obj );
    }

    public ContextMenu getContextMenu() {
        ContextMenu m =  super.getContextMenu();
        m.add( LT( "Remove pylon" ), new RemovePylonAction() );
        return m;
    }
}

