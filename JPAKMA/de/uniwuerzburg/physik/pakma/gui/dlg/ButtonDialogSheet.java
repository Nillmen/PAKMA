package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.event.*;
import java.net.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.model.*;

public class ButtonDialogSheet extends PropertyDialogSheet {
    // Label definieren
    private JLabel lText = new JLabel( LT( "Label:" ) );

    // Textfeld definieren
    private JTextField tText = new JTextField( 10 );

    // Button fuer Iconauswahl
    private JButton bFc = new JButton( LT( "Choose icon..." ) );
    private JFileChooser fc = new JFileChooser();
    private JTextField tFc = new JTextField( 10 );
    private URL uFc;

    public ButtonDialogSheet( PropertyDialog owner, String title ) {
        super( owner, LT( "Properties" ) );
        setLayout( new TableLayout( "f", 10 ) );
		
        // ActionListener hinzufuegen
        bFc.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent evt ) {
                fc.showOpenDialog( null );
                try {
                    uFc = fc.getSelectedFile().toURL();
                    tFc.setText( uFc.toString() );
                } catch( Exception e ) {
                }
            }});

        // Dialog zusammensetzen
        JPanel pButton = createSubPanel(title);
        pButton.setLayout( new TableLayout( "lf", 10 ) );
        pButton.add( lText );
        pButton.add( tText );
        pButton.add( bFc );
        pButton.add( tFc );
        add( pButton );
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        tText.setText( wm.getString( ButtonWidget.ATTR_TEXT ) );
        tFc.setText( wm.getString( ButtonWidget.ATTR_ICON ) );
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        Command cmd = new EditTextWidgetCommand( wm, tText.getText() );
        cmd.execute( null );
        if ( !tFc.getText().equals( "" ) ) {
            wm.setURL( ButtonWidget.ATTR_ICON, uFc );
        } else {
            wm.remove( ButtonWidget.ATTR_ICON );
        }
    }
}
