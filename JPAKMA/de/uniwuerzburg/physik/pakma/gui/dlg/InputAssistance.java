package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.*;
import java.util.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.Application;


public class InputAssistance extends JFrame
{
    private InputAssistancePanel panel;

    public InputAssistance( InputAssistanceUser o, Vector EingangsListe ) {
        super( Application.LT( "Input assistance" ) );
        panel = new InputAssistancePanel( o, EingangsListe );
        getContentPane().setLayout( new TableLayout( "f" ) );
        getContentPane().add( panel );
        pack();
        setResizable( false );
    }
}
