package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.util.LocalizedStrings;


public class ActionStrategy implements ActionListener {
    public void actionPerformed( ActionEvent e ) {
    }

    protected final static String LT( String text ) {
        return LocalizedStrings.get( text );
    }
}
