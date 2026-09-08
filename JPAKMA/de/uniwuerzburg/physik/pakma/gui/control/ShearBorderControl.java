package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;


/**
 * ResizeWidgetStrategy
 *
 * @version $Revision: 1.3 $
 **/

public class ShearBorderControl extends WidgetDesignControl {
    private int hotSpot;

    public int getHotSpot() {
        return hotSpot;
    }

    public void mousePressed( MouseEvent e ) {
        super.mousePressed( e );
        if ( getOrigin()!=null && e.getSource() instanceof WidgetModifier ) {
            WidgetModifier wm = (WidgetModifier) e.getSource();
            Point abspos = new Point( e.getX() + wm.getX(), e.getY() + wm.getY() );
            hotSpot = wm.getHotSpot( (int) abspos.getX(), (int) abspos.getY() );
            if ( hotSpot == WidgetModifier.SPOT_NONE ) {
                Widget w = wm.getWidget();
                ( w.getPanel() ).dispatchEvent( EventUtil.reroute( e, wm, w.getPanel() ) );
            }
        } else
            hotSpot = WidgetModifier.SPOT_NONE;
    }

    public void mouseDragged( MouseEvent e ) {
        if ( e.getSource() instanceof ShearBorderModifier ) {
            ShearBorderModifier sbm = (ShearBorderModifier) e.getSource();
            Point abspos = new Point( e.getX() + sbm.getX(), e.getY() + sbm.getY() );
            Command cmd = null;
            if ( hotSpot == ShearBorderModifier.SPOT_LEFT )
                cmd = new ShearBorderCommand( sbm.getModel(), abspos, true );
            if ( hotSpot == ShearBorderModifier.SPOT_RIGHT )
                cmd = new ShearBorderCommand( sbm.getModel(), abspos, false );
            if ( cmd != null )
                cmd.execute( null );
        }
    }

    public void mouseReleased( MouseEvent e ) {
    }
}
