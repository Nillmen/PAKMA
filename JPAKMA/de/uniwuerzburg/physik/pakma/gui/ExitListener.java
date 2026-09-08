package de.uniwuerzburg.physik.pakma.gui;

import java.awt.event.ActionEvent;
import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;

import de.uniwuerzburg.physik.pakma.gui.action.ExitAction;

public class ExitListener extends WindowAdapter {
    public void windowClosing( WindowEvent e ) {
        ExitAction ea = new ExitAction();
        ea.actionPerformed( new ActionEvent( e.getSource(), 0, "" ) );
    }
}
