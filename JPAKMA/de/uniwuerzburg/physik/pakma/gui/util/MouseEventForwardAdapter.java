package de.uniwuerzburg.physik.pakma.gui.util;

import java.awt.*;
import java.awt.event.*;


/**
 * Ein spezieller MouseListener, der eingehende Ereignisse an einen
 * anderen MouseListener weiterreicht und zuvor den Absender austauscht
 *
 * @version $Revision: 1.1 $
 **/
public class MouseEventForwardAdapter implements MouseListener {
    private MouseListener l;
    private Component sender;

    public MouseEventForwardAdapter( Component sender, MouseListener l ) {
        this.sender = sender;
        this.l = l;
    }
    public void mouseClicked( MouseEvent e ) {
        l.mouseClicked( EventUtil.setSource( e, sender ) );
    }
    public void mouseEntered( MouseEvent e ) {
        l.mouseEntered( EventUtil.setSource( e, sender ) );
    }
    public void mouseExited( MouseEvent e ) {
        l.mouseExited( EventUtil.setSource( e, sender ) );
    }
    public void mousePressed( MouseEvent e ) {
        l.mousePressed( EventUtil.setSource( e, sender ) );
    }
    public void mouseReleased( MouseEvent e ) {
        l.mouseReleased( EventUtil.setSource( e, sender ) );
    }
}
