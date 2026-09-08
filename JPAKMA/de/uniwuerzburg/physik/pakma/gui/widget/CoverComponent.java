package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;

import de.uniwuerzburg.physik.pakma.gui.util.*;

/**
 * Diese Komponente wird von InteractiveWidgetBase verwendet, um im
 * Designmodus die Mausereignisse von dem Swing-Element fernzuhalten
 * und an das darunterliegende Widget weiterzuleiten.
 *
 * @version $Revision: 1.4 $
 * @see InteractiveWidgetBase
 **/
class CoverComponent extends JComponent {
    private Component comp = null;

    public CoverComponent( Component comp ) {
        this.comp = comp;
        setOpaque( false );
        if ( comp!=null )
            enableEvents( AWTEvent.MOUSE_EVENT_MASK |
                          AWTEvent.MOUSE_MOTION_EVENT_MASK );
    }

//      public void paintComponent( Graphics g ) {
//          g.setColor( Color.blue );
//          g.drawLine( 0, 0, getWidth(), getHeight() );
//          g.drawLine( getWidth(), 0, 0, getHeight() );
//          super.paintComponent( g );
//      }

    protected void processMouseEvent( MouseEvent e ) {
        comp.dispatchEvent( EventUtil.reroute( e, comp, comp ) );
    }

    protected void processMouseMotionEvent( MouseEvent e ) {
        comp.dispatchEvent( EventUtil.reroute( e, comp, comp ) );
    }
}
