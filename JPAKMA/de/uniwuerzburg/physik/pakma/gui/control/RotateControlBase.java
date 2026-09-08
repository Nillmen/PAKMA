package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.event.MouseEvent;

import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;


/**
 * RotatePolygonControl
 *
 * @version $Revision: 1.3 $
 **/

public abstract class RotateControlBase extends WidgetDesignControl {
    private int hotSpot;

    public int getHotSpot() {
        return hotSpot;
    }

    public void mousePressed( MouseEvent e ) {
        super.mousePressed( e );
        if ( e.getSource() instanceof WidgetModifier ) {
            WidgetModifier wm = (WidgetModifier) e.getSource();
            Widget w = wm.getWidget();
            if ( getOrigin()!=null )
                hotSpot = wm.getHotSpot( e.getX(), e.getY() );
            else
                hotSpot = WidgetModifier.SPOT_NONE;
            if ( hotSpot == WidgetModifier.SPOT_NONE )
                ( w.getPanel() ).dispatchEvent( EventUtil.reroute( e, wm, w.getPanel() ) );
        }
    }

    public void mouseMoved( MouseEvent e ) {
        if ( e.getSource() instanceof RotateModifier ) {
            RotateModifier rm = (RotateModifier) e.getSource();
            rm.getHotSpot( e.getX(), e.getY() );
            rm.repaint();
        }
    }

    public void mouseDragged( MouseEvent e ) {
    }

    public void mouseReleased( MouseEvent e ) {
    }

    public void mouseClicked( MouseEvent e ) {
    }
}
