package de.uniwuerzburg.physik.pakma.gui.util;

import java.awt.*;
import java.awt.event.*;


/**
 * Sammlung von Hilfsroutinen f�r MouseEvents
 *
 * @version $Revision: 1.3 $
 **/
public class EventUtil {
    public static MouseEvent setSource( MouseEvent e, Component source ) {
        return new MouseEvent( source, 
                               e.getID(), e.getWhen(), 
                               e.getModifiers(),
                               e.getX(), e.getY(),
                               e.getClickCount(), 
                               e.isPopupTrigger() );
    }
    public static ActionEvent setSource( ActionEvent e, Component source ) {
        return new ActionEvent( source, e.getID(), 
                                e.getActionCommand(),
                                e.getModifiers());
    }
    public static MouseEvent reroute( MouseEvent e, Component source,
                                      Component dest ) {
        return new MouseEvent( dest, 
                               e.getID(), e.getWhen(), 
                               e.getModifiers(),
                               (int)(e.getX()+source.getX()-dest.getX()),
                               (int)(e.getY()+source.getY()-dest.getY()),
                               e.getClickCount(), 
                               e.isPopupTrigger() );
    }
}

