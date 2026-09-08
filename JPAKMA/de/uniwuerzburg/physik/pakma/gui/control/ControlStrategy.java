package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;


/**
 *
 * @version $Revision: 1.3 $
 **/

public abstract class ControlStrategy
    extends MouseAdapter 
    implements MouseMotionListener {
    	
    public void mousePressed( MouseEvent e ) {}

    public void mouseReleased( MouseEvent e ) {}

    public void mouseDragged( MouseEvent e ) {}

    public void mouseMoved( MouseEvent e ) {}

    protected void forwardMouseEvent( MouseEvent e, Component source,
                                      Component dest ) {
        dest.dispatchEvent( EventUtil.reroute( e, source, dest ) );
    }
}
