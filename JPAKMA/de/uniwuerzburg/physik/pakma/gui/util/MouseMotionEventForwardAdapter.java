package de.uniwuerzburg.physik.pakma.gui.util;

import java.awt.*;
import java.awt.event.*;


/**
 * Ein spezieller MouseMotionListener, der eingehende Ereignisse an
 * einen anderen MouseMotionListener weiterreicht und zuvor den
 * Absender austauscht
 *
 * @version $Revision: 1.1 $
 **/
public class MouseMotionEventForwardAdapter implements MouseMotionListener {
    private MouseMotionListener l;
    private Component sender;

    public MouseMotionEventForwardAdapter( Component sender, 
                                           MouseMotionListener l ) {
        this.sender = sender;
        this.l = l;
    }
    public void mouseDragged( MouseEvent e ) {
        l.mouseDragged( EventUtil.setSource( e, sender ) );
    }
    public void mouseMoved( MouseEvent e ) {
        l.mouseMoved( EventUtil.setSource( e, sender ) );
    }
}
