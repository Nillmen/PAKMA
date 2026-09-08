package de.uniwuerzburg.physik.pakma.gui.util;

import java.awt.*;
import java.awt.event.*;


/**
 * Ein spezieller ActionListener, der eingehende Ereignisse an einen
 * anderen ActionListener weiterreicht und zuvor den Absender
 * austauscht
 *
 * @version $Revision: 1.2 $
 **/
public class ActionEventForwardAdapter implements ActionListener {
    private ActionListener l;
    private Component sender;

    public ActionEventForwardAdapter( Component sender, ActionListener l ) {
        this.sender = sender;
        this.l = l;
    }
    public void actionPerformed( ActionEvent e ) {
        l.actionPerformed( EventUtil.setSource( e, sender ) );
    }
}
